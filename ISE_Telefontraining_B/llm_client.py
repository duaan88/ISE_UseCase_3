"""Modellzugang für alle Agenten: Blablador-Client, Modell-Schnittstelle und Fehlertypen.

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


class Modellfehler(Exception):
    """Eine Modellantwort fehlt oder verletzt das erwartete Ausgabeformat."""


class Modellausgabefehler(Modellfehler):
    """Der Modellserver antwortete, aber ohne nutzbare Ausgabe."""


class Modell(Protocol):
    """Gemeinsame Schnittstelle aller Modelle (Blablador, lokale Beispiel- und Testmodelle)."""

    def antwort(self, rolle: str, auftrag: str, daten: dict) -> str: ...


class Blablador:
    """Kleiner Client für den OpenAI-kompatiblen Chat-Completions-Endpunkt."""

    def __init__(self, api_key: str, *, timeout: float = 25):
        self.api_key = api_key
        self.modellname = os.environ.get("BLABLADOR_MODEL", "alias-fast")
        self.timeout = timeout

    def antwort(self, rolle: str, auftrag: str, daten: dict) -> str:
        payload = {
            "model": self.modellname,
            "messages": [
                {"role": "system", "content": auftrag},
                {"role": "user", "content": json.dumps(daten, ensure_ascii=False)},
            ],
            # Der strukturierte Bericht benötigt mehr Ausgabetokens als eine Dialogrunde.
            "max_tokens": 6000 if rolle == "Bewertung" else 1500,
        }
        request = Request(
            BLABLADOR_URL,
            data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
            headers={"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urlopen(request, timeout=self.timeout) as response:
                choice = json.load(response)["choices"][0]
                if choice.get("finish_reason") == "length":
                    raise Modellausgabefehler(f"Die Ausgabe für {rolle} hat das Tokenlimit erreicht.")
                ergebnis = choice["message"]["content"]
        except HTTPError as exc:
            raise Modellfehler(f"Blablador meldet HTTP {exc.code} beim Agenten {rolle}.") from exc
        except (ValueError, KeyError, IndexError, TypeError) as exc:
            raise Modellausgabefehler(f"Die Modellantwort für {rolle} hat ein ungültiges Format.") from exc
        except (OSError, HTTPProtokollfehler) as exc:
            raise Modellfehler(f"Die Modellantwort für {rolle} konnte nicht verarbeitet werden.") from exc
        if not isinstance(ergebnis, str) or not ergebnis.strip():
            raise Modellausgabefehler(f"Blablador hat für {rolle} keine Textantwort geliefert.")
        return ergebnis
