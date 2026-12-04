"""Flüchtiger Modellzugang eines Web-Besuchs. Keine Schlüssel in SessionView oder Feedback.

Rolle in der Architektur: Teil der API-Schicht (`api_v03.py`). Ein Besuch der Web-App kann
einen eigenen API-Key für Blablador oder Groq hinterlegen. Der Key liegt nur im Arbeitsspeicher
des Backends und verfällt nach 30 Minuten Inaktivität; ohne ihn gilt der Key aus der Umgebung.
Der Orchestrator bemerkt davon nichts: Er spricht über `RequestModel` mit dem Modell.
"""

import os
from contextvars import ContextVar
from dataclasses import dataclass, field, replace
from threading import Lock
from time import monotonic
from urllib.error import HTTPError

from contract_v03 import SessionError
from core_factory import provider_models
from customer_v03 import ExampleCustomerModel
from llm_client import Blablador, Groq, Modell, Modellfehler, OpenAIChat, selected_provider

PROVIDERS = {"blablador": Blablador, "groq": Groq}
# Inaktivitätsfrist eines Besuchs (30 Minuten), wie bei den Sitzungen im Orchestrator.
VISIT_IDLE_SECONDS = 1800
# HTTP-Header mit der zufälligen Besuchs-ID (UUID), die das Frontend je App-Besuch erzeugt.
VISIT_HEADER = "X-ISE-Visit"


@dataclass(frozen=True)
class ModelAccess:
    """Modellzugang: Anbieter, Key und je ein Adapter für Kunde und Bewertung.

    Key und Adapter erscheinen nicht in `repr`, damit sie nie in Logs landen.
    """

    provider: type[OpenAIChat]
    key: str = field(repr=False)
    customer: Modell | None = field(repr=False)
    evaluation: Modell | None = field(repr=False)
    verified: bool = False

    def public_status(self) -> dict:
        """Status für das Frontend ohne Key: `missing`, `configured` oder `verified`."""
        return {
            "provider": self.provider.provider_name.casefold(),
            "status": "verified" if self.verified else "configured" if self.key else "missing",
        }


def environment_access() -> ModelAccess:
    """Standardzugang aus den Umgebungsvariablen des Backends (Besuch ohne eigenen Key).

    `API_LOCAL_CUSTOMER=1` ersetzt den Kunden durch das lokale Beispielmodell.
    """
    provider = selected_provider()
    key = provider.key_from_environment()
    local = os.environ.get("API_LOCAL_CUSTOMER", "").strip() == "1"
    if key:
        customer, evaluation = provider_models(provider, key, live_customer=not local)
    else:
        customer, evaluation = ExampleCustomerModel() if local else None, None
    return ModelAccess(provider, key, customer, evaluation)


# Jeder HTTP-Modellaufruf friert das Adapterpaar ein. Auch Bewertung und Coach
# verwenden dadurch denselben Zugang, falls sich die Auswahl nebenläufig ändert.
request_access: ContextVar[ModelAccess | None] = ContextVar("request_access", default=None)


class RequestModel:
    """Platzhalter im Gesprächskern: leitet an den Zugang des laufenden HTTP-Aufrufs weiter."""

    def __init__(self, *, evaluation: bool = False):
        self.evaluation = evaluation

    def antwort(self, rolle: str, auftrag: str, daten: dict) -> str:
        """Fragt Kunden- oder Bewertungsadapter aus `request_access`; ohne Zugang `Modellfehler`."""
        access = request_access.get()
        model = (access.evaluation if self.evaluation else access.customer) if access else None
        if model is None:
            raise Modellfehler("Kein Modellzugang eingerichtet.")
        return model.antwort(rolle, auftrag, daten)


class VisitModelAccess:
    """Bestätigte Zugänge je Besuchs-ID, nur im Arbeitsspeicher, nach 30 Minuten Inaktivität verworfen."""

    def __init__(self):
        self._lock = Lock()
        self._entries: dict[str, tuple[float, ModelAccess]] = {}
        self._checking: set[str] = set()

    def _expire(self, now: float) -> None:
        """Entfernt abgelaufene Einträge; der Aufrufer hält die Sperre."""
        for visit in [visit for visit, (expires, _) in self._entries.items() if expires <= now]:
            del self._entries[visit]

    def expire(self) -> None:
        """Regelmäßiger Abgleich aus der API (`sweep_loop`)."""
        with self._lock:
            self._expire(monotonic())

    def get(self, visit: str | None) -> ModelAccess:
        """Zugang des Besuchs (verlängert dessen Frist), sonst der Standardzugang des Backends."""
        if visit:
            with self._lock:
                now = monotonic()
                self._expire(now)
                entry = self._entries.get(visit)
                if entry:
                    self._entries[visit] = (now + VISIT_IDLE_SECONDS, entry[1])
                    return entry[1]
        return environment_access()

    def verify(self, visit: str, provider_name: str, key: str | None) -> ModelAccess:
        """Prüft einen Anbieter per kurzer Modellprobe und übernimmt ihn nur bei Erfolg.

        Ohne `key` wird der bereits bekannte Key desselben Anbieters erneut geprüft. Abgelehnte
        Keys (HTTP 401/403) ergeben `VALIDATION_ERROR`, andere Störungen `MODEL_UNAVAILABLE`.
        Eine zweite gleichzeitige Prüfung desselben Besuchs wird abgewiesen.
        """
        with self._lock:
            if visit in self._checking:
                raise SessionError("INVALID_STATE", "Für diesen Besuch läuft bereits eine Zugangsprüfung.")
            self._checking.add(visit)
        try:
            provider = PROVIDERS[provider_name]
            if key is None:
                candidate = self.get(visit)
                if candidate.provider is not provider or not candidate.key:
                    raise SessionError("VALIDATION_ERROR", "Gib einen API-Key für den ausgewählten Anbieter ein.")
            else:
                if not all(33 <= ord(char) <= 126 for char in key):
                    raise SessionError("VALIDATION_ERROR", "Der API-Key enthält ungültige Zeichen.")
                customer, evaluation = provider_models(provider, key)
                candidate = ModelAccess(provider, key, customer, evaluation)
            # Nur der konfigurierte Modellendpunkt erhält eine kurze Probe, ohne Dialogdaten.
            try:
                provider(candidate.key, timeout=10).antwort("Zugangsprüfung", "Antworte nur mit OK.", {})
            except Modellfehler as exc:
                cause = exc.__cause__
                if isinstance(cause, HTTPError) and cause.code in (401, 403):
                    raise SessionError("VALIDATION_ERROR",
                                       "Der Anbieter hat den Schlüssel oder den Modellzugriff abgelehnt.") from None
                raise SessionError("MODEL_UNAVAILABLE", "Das Modell konnte gerade nicht geprüft werden.",
                                   retryable=True) from None
            result = replace(candidate, verified=True)
            with self._lock:
                self._entries[visit] = (monotonic() + VISIT_IDLE_SECONDS, result)
            return result
        finally:
            with self._lock:
                self._checking.remove(visit)
