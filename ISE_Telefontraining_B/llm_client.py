"""Modellzugang für alle Agenten: Chat-Client, Anbieterwahl und Fehlertypen.

Aus `training.py` herausgelöst, damit Kunden-Agent (A) und Bewertungs-Agent (B) den
Modellzugang nutzen, ohne vom Altkern abzuhängen. `training.py` exportiert alle Namen
weiter, ältere Importe bleiben gültig. API-Keys werden nur hier im Backend verwendet.
"""

import json
import os
from http.client import HTTPException as HTTPProtokollfehler
from typing import Protocol
from urllib.error import HTTPError
from urllib.request import Request, urlopen

BLABLADOR_URL = "https://api.blablador.fz-juelich.de/v1/chat/completions"
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"


class Modellfehler(Exception):
    """Eine Modellantwort fehlt oder verletzt das erwartete Ausgabeformat."""


class Modellausgabefehler(Modellfehler):
    """Der Modellserver antwortete, aber ohne nutzbare Ausgabe."""


class Modell(Protocol):
    """Gemeinsame Schnittstelle aller Modelle (Blablador, lokale Beispiel- und Testmodelle)."""

    def antwort(self, rolle: str, auftrag: str, daten: dict) -> str: ...


class OpenAIChat:
    """Gemeinsamer Transport für OpenAI-kompatible Chat-Anbieter."""

    def __init__(self, api_key: str, *, timeout: float = 25):
        self.api_key = api_key
        self.modellname = os.environ.get(self.model_env, "").strip() or self.default_model
        self.timeout = timeout

    @classmethod
    def key_from_environment(cls) -> str:
        return os.environ.get(cls.key_env, "").strip()

    def antwort(self, rolle: str, auftrag: str, daten: dict) -> str:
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
            raise Modellfehler(f"{self.provider_name} meldet HTTP {exc.code} beim Agenten {rolle}.") from exc
        except (ValueError, KeyError, IndexError, TypeError) as exc:
            raise Modellausgabefehler(f"Die Modellantwort für {rolle} hat ein ungültiges Format.") from exc
        except (OSError, HTTPProtokollfehler) as exc:
            raise Modellfehler(f"Die Modellantwort für {rolle} konnte nicht verarbeitet werden.") from exc
        if not isinstance(ergebnis, str) or not ergebnis.strip():
            raise Modellausgabefehler(f"{self.provider_name} hat für {rolle} keine Textantwort geliefert.")
        return ergebnis


class Blablador(OpenAIChat):
    provider_name = "Blablador"
    url = BLABLADOR_URL
    key_env = "BLABLADOR_API_KEY"
    model_env = "BLABLADOR_MODEL"
    default_model = "alias-fast"
    token_limit_field = "max_tokens"


class Groq(OpenAIChat):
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


def model_from_environment(*, timeout: float) -> OpenAIChat:
    """Baut einen Client für Konsolenaufrufe und meldet fehlende Zugangsdaten lokal."""
    provider = selected_provider()
    key = provider.key_from_environment()
    if not key:
        raise Modellfehler(f"{provider.key_env} ist nicht eingerichtet.")
    return provider(key, timeout=timeout)
