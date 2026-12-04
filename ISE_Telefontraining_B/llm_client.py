"""Modellzugang für alle Agenten: Chat-Client, Anbieterwahl und Fehlertypen.

Aus `training.py` herausgelöst, damit Kunden-Agent (A) und Bewertungs-Agent (B) den
Modellzugang nutzen, ohne vom Altkern abzuhängen. `training.py` exportiert alle Namen
weiter, ältere Importe bleiben gültig. API-Keys werden nur hier im Backend verwendet.
"""

import json
import logging
import os
from http.client import HTTPException as HTTPProtokollfehler
from typing import Protocol
from urllib.error import HTTPError
from urllib.request import Request, urlopen

BLABLADOR_URL = "https://api.blablador.fz-juelich.de/v1/chat/completions"
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
# Zuverlässiges Ausweichmodell (Messung 02.12.: 13–18 s je Runde, keine Ausfälle).
FALLBACK_MODEL_DEFAULT = "alias-qwen38-quick"

_log = logging.getLogger(__name__)


class Modellfehler(Exception):
    """Oberklasse aller Modellfehler: Anbieter nicht erreichbar, HTTP-Fehler oder unbrauchbare Antwort.

    Die Agenten übersetzen ihn in den Vertragscode `MODEL_UNAVAILABLE`.
    """


class Modellausgabefehler(Modellfehler):
    """Der Modellserver antwortete, aber ohne nutzbare Ausgabe (wird zu `MODEL_OUTPUT_INVALID`)."""


class Modell(Protocol):
    """Gemeinsame Schnittstelle aller Modelle (Blablador, lokale Beispiel- und Testmodelle)."""

    def antwort(self, rolle: str, auftrag: str, daten: dict) -> str: ...


class OpenAIChat:
    """Gemeinsamer Transport für OpenAI-kompatible Chat-Anbieter."""

    def __init__(self, api_key: str, *, timeout: float = 25, model: str | None = None):
        self.api_key = api_key
        # Ausdrücklich gewähltes Modell (z. B. Ausweichmodell) vor der Umgebungsvariablen.
        self.modellname = model or os.environ.get(self.model_env, "").strip() or self.default_model
        self.timeout = timeout

    @classmethod
    def key_from_environment(cls) -> str:
        """API-Key des Anbieters aus der Umgebung; leerer Text, wenn keiner gesetzt ist."""
        return os.environ.get(cls.key_env, "").strip()

    def antwort(self, rolle: str, auftrag: str, daten: dict) -> str:
        """Sendet Auftrag (Systemprompt) und Daten (als JSON) und liefert den Antworttext.

        Args:
            rolle: Name des Agenten, nur für Fehlermeldungen und das Tokenlimit.
            auftrag: Systemprompt des Agenten.
            daten: Gesprächs- bzw. Falldaten; gehen als JSON-Nachricht an das Modell.

        Raises:
            Modellfehler: HTTP- oder Netzfehler, Zeitüberschreitung.
            Modellausgabefehler: unbrauchbare Antwort oder Tokenlimit erreicht.
        """
        payload = {
            "model": self.modellname,
            "messages": [
                {"role": "system", "content": auftrag},
                {"role": "user", "content": json.dumps(daten, ensure_ascii=False)},
            ],
            # Der strukturierte Bericht benötigt mehr Ausgabetokens als eine Dialogrunde.
            self.token_limit_field: 6000 if rolle == "Bewertung" else 1500,
        }
        request = Request(
            self.url,
            data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
                "User-Agent": "ISE-Telefontraining/1.0",
            },
            method="POST",
        )
        try:
            with urlopen(request, timeout=self.timeout) as response:
                choice = json.load(response)["choices"][0]
                if choice.get("finish_reason") == "length":
                    raise Modellausgabefehler(f"Die Ausgabe für {rolle} hat das Tokenlimit erreicht.")
                ergebnis = choice["message"]["content"]
        except HTTPError as exc:
            # Die Fehlerantwort hält eine offene Verbindung; schließen, bevor sie als Ursache
            # (`__cause__`) am Modellfehler weiterlebt (sonst ResourceWarning).
            exc.close()
            raise Modellfehler(f"{self.provider_name} meldet HTTP {exc.code} beim Agenten {rolle}.") from exc
        except (ValueError, KeyError, IndexError, TypeError) as exc:
            raise Modellausgabefehler(f"Die Modellantwort für {rolle} hat ein ungültiges Format.") from exc
        except (OSError, HTTPProtokollfehler) as exc:
            raise Modellfehler(f"Die Modellantwort für {rolle} konnte nicht verarbeitet werden.") from exc
        if not isinstance(ergebnis, str) or not ergebnis.strip():
            raise Modellausgabefehler(f"{self.provider_name} hat für {rolle} keine Textantwort geliefert.")
        return ergebnis


class Blablador(OpenAIChat):
    """Blablador (FZ Jülich), Standardanbieter; Key aus `BLABLADOR_API_KEY`, Modell aus `BLABLADOR_MODEL`."""

    provider_name = "Blablador"
    url = BLABLADOR_URL
    key_env = "BLABLADOR_API_KEY"
    model_env = "BLABLADOR_MODEL"
    default_model = "alias-fast"
    token_limit_field = "max_tokens"


class Groq(OpenAIChat):
    """Groq als ausdrücklich gewählter Alternativanbieter (`ISE_LLM_PROVIDER=groq`, Key `GROQ_API_KEY`)."""

    provider_name = "Groq"
    url = GROQ_URL
    key_env = "GROQ_API_KEY"
    model_env = "GROQ_MODEL"
    default_model = "openai/gpt-oss-20b"
    token_limit_field = "max_completion_tokens"


def selected_provider() -> type[OpenAIChat]:
    """Der Prozess wählt den Anbieter ausdrücklich. Es gibt keinen automatischen Wechsel."""
    name = os.environ.get("ISE_LLM_PROVIDER", "blablador").strip().casefold()
    providers = {"blablador": Blablador, "groq": Groq}
    if name not in providers:
        raise Modellfehler("ISE_LLM_PROVIDER muss blablador oder groq sein.")
    return providers[name]


def model_from_environment(*, timeout: float, blablador_primary_timeout: float | None = None) -> Modell:
    """Baut einen Client für Konsolenaufrufe und meldet fehlende Zugangsdaten lokal."""
    provider = selected_provider()
    key = provider.key_from_environment()
    if not key:
        raise Modellfehler(f"{provider.key_env} ist nicht eingerichtet.")
    if provider is Blablador and blablador_primary_timeout is not None:
        return blablador_model(key, primary_timeout=blablador_primary_timeout, fallback_timeout=timeout)
    return provider(key, timeout=timeout)


# --- Ausweichmodell ---
# Messung am 02.12.: alias-fast antwortet meist in ~1,5 s, bleibt aber bei einzelnen
# Anfragen hängen. Deshalb erst das schnelle Hauptmodell mit kurzem Zeitlimit, bei einem
# Modellfehler genau einmal das zuverlässige Ausweichmodell. Entwurf:
# docs/superpowers/specs/2026-12-02-ausweichmodell-design.md

class FallbackModel:
    """Fragt das Hauptmodell und weicht bei einem Modellfehler einmal auf das Ausweichmodell aus."""

    def __init__(self, primary: Modell, fallback: Modell):
        self.primary = primary
        self.fallback = fallback

    def antwort(self, rolle: str, auftrag: str, daten: dict) -> str:
        """Antwort des Hauptmodells; bei `Modellfehler` genau ein Versuch mit dem Ausweichmodell."""
        try:
            return self.primary.antwort(rolle, auftrag, daten)
        except Modellfehler as exc:
            # Nur Rolle und Fehlerart protokollieren, nie Gesprächsdaten.
            _log.warning("Ausweichmodell für %s nach %s", rolle, type(exc).__name__)
            return self.fallback.antwort(rolle, auftrag, daten)


def blablador_model(api_key: str, *, primary_timeout: float, fallback_timeout: float) -> Modell:
    """Blablador mit Ausweichmodell aus BLABLADOR_FALLBACK_MODEL (leer oder gleich = ohne)."""
    primary = Blablador(api_key, timeout=primary_timeout,
                        model=os.environ.get("BLABLADOR_MODEL", "").strip() or None)
    fallback_name = os.environ.get("BLABLADOR_FALLBACK_MODEL", FALLBACK_MODEL_DEFAULT).strip()
    if not fallback_name or fallback_name == primary.modellname:
        return primary
    return FallbackModel(primary, Blablador(api_key, timeout=fallback_timeout, model=fallback_name))
