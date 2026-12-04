"""Sprachschicht am Rand der Architektur: ElevenLabs für Stimme und Spracherkennung.

Entwurf: docs/superpowers/specs/2026-12-02-sprachmodus-design.md

- Der Kern (Orchestrator, Agenten, Bewertung) bleibt reiner Text. Dieses Modul wandelt nur
  Kundentext in Audio und Aufnahmen der Servicekraft in Text um.
- Die Tonlage kommt aus Markierungen im Kundentext (`*schluchzt*` …, siehe customer_v03).
- Fehler der Stimme führen nie zu einem Absturz: `speak` liefert dann `None`, und die
  Oberfläche zeigt nur den Text (Text-Chat als Ausweg).
- Datenschutz: Aufnahmen werden nur im Speicher an ElevenLabs gesendet und nie gespeichert.
  Auch erzeugtes Kunden-Audio wird nicht auf der Platte abgelegt; der Kundentext geht dafür an
  ElevenLabs. Den Sitzungsspeicher führt die API-Schicht (`api_v03.SessionRouter`).
- Der Key kommt ausschließlich aus der Umgebung. Die Stimme je Persona steht in `PERSONA_VOICES`
  (Stimmcodes sind keine Geheimnisse); Umgebungsvariablen können sie je Fall überschreiben.
"""

import json
import logging
import os
from pathlib import Path
import re
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from uuid import uuid4

from fallakten_v03 import PERSONENAKTEN
from scenarios_v03 import SCENARIOS

BASE_URL = "https://api.elevenlabs.io"
TIMEOUT_S = 20
# Plattencache älterer Versionen; wird nur noch von `purge_legacy_cache` aufgeräumt.
CACHE_DIR = Path(__file__).with_name(".voice_cache")
AUDIO_DIR = Path(__file__).with_name("beispiele") / "v03" / "audio"

# Markierung im Kundentext → Audio-Anweisung für Eleven v3. Vorläufig, Feinabstimmung im
# Hörtest (Plan, Task 5). Schlüssel entsprechen customer_v03.MARKERS.
TAGS = {
    "schluchzt": "[crying]",
    "seufzt": "[sighs]",
    "zögert": "[hesitates]",
    "laut": "[angry]",
    "leise": "[whispers]",
}
_MARKER = re.compile(r"\*([^*\s]+)\*")

# ElevenLabs-Stimme je Persona (Stimmprofile von Lucas, Stand 04.12.). Gilt für Grundfälle und
# Varianten gleichermaßen, weil die Zuordnung über den Namen der Persona läuft (`persona_for`).
# Mehrere Personas teilen sich ein Stimmprofil (z. B. „ältere Männer“).
_FRAUEN_JUNG_MITTEL = "p3PXBllUMbQE3CpehWbA"   # jüngere bis mittelalte Frauen
_FRAU_AELTER = "nztoarMvjgs3c0c5DINJ"          # ältere Frau
_MAENNER_JUNG = "LDCdGI9VBV7e0FNytPbb"         # jüngere Männer
_MAENNER_AELTER = "wBDOtfvhEE8WzytrtKvx"       # ältere Männer
PERSONA_VOICES: dict[str, str] = {
    "Claudia Meier": "EXAVITQu4vr4xnSDxMaL",    # Bella laut Projektstand, bei ElevenLabs „Sarah“
    "Markus Engel": "cjVigY5qzO86Huf0OWal",     # Eric
    "Heinrich Braun": "pqHfZKP75CvOlQylNhV4",   # Bill
    "Thomas Richter": "pNInz6obpgDQGcFmaJgB",   # Adam
    "Laura Fischer": _FRAUEN_JUNG_MITTEL,
    "Julia Weber": _FRAUEN_JUNG_MITTEL,
    "Sandra Keller": _FRAUEN_JUNG_MITTEL,
    "Julia Brandt": _FRAUEN_JUNG_MITTEL,
    "Mila Hartmann": _FRAUEN_JUNG_MITTEL,
    "Leila Özdemir": _FRAUEN_JUNG_MITTEL,
    "Jana Kern": _FRAUEN_JUNG_MITTEL,
    "Eva Lindner": _FRAU_AELTER,
    "Daniel Hoffmann": _MAENNER_JUNG,
    "Jonas Seidel": _MAENNER_JUNG,
    "Andreas Schmitt": _MAENNER_AELTER,
    "Bernd Krause": _MAENNER_AELTER,
    "Martin Vogt": _MAENNER_AELTER,
    "Tobias Weber": _MAENNER_AELTER,
    "Nils Berger": _MAENNER_AELTER,
    "Rafael Neumann": _MAENNER_AELTER,
    "Karl Krümel": "rZcizibcb1rTBqSwSjpY",      # eigene Stimme
}

# Stimmen, die ElevenLabs wegen des Tarifs ablehnt (Library-Stimmen brauchen einen bezahlten Tarif).
# Bis zum Neustart nutzt `speak` für sie direkt die Standardstimme, statt jede Runde neu anzufragen.
_UNAVAILABLE_VOICES: set[str] = set()
# Kennungen in der Fehlerantwort, an denen die Tarif-Ablehnung erkennbar ist (HTTP 400/402/403).
_PLAN_ERRORS = ("paid_plan_required", "free_users_not_allowed")

_log = logging.getLogger(__name__)


class VoiceError(Exception):
    """Spracherkennung fehlgeschlagen; die Meldung ist für die Oberfläche formuliert."""


def _key() -> str:
    """ElevenLabs-Key aus der Umgebung (nur im Backend, nie im Frontend)."""
    return os.environ.get("ELEVENLABS_API_KEY", "").strip()


def voice_available() -> bool:
    """Sprachmodus ist nur mit eigenem ElevenLabs-Key nutzbar."""
    return bool(_key())


def persona_for(scenario_id: str) -> str | None:
    """Name der Persona eines Falls: bei Varianten `variant_name`, sonst aus der Personenakte."""
    scenario = SCENARIOS.get(scenario_id)
    if scenario is not None and scenario.variant_name:
        return scenario.variant_name
    akte = PERSONENAKTEN.get(scenario_id)
    return akte["kontakt"]["name"] if akte else None


def _default_voice() -> str | None:
    """Standardstimme aus ELEVENLABS_VOICE_DEFAULT (None, wenn nicht gesetzt)."""
    return os.environ.get("ELEVENLABS_VOICE_DEFAULT", "").strip() or None


def voice_for(scenario_id: str) -> str | None:
    """Stimme je Fall in dieser Reihenfolge, sonst None.

    1. ELEVENLABS_VOICE_<FALL> (Überschreiben für einen einzelnen Fall),
    2. Stimme der Persona aus `PERSONA_VOICES`, sofern ElevenLabs sie nicht wegen des Tarifs abgelehnt hat,
    3. ELEVENLABS_VOICE_DEFAULT.
    """
    specific = os.environ.get(f"ELEVENLABS_VOICE_{scenario_id.upper()}", "").strip()
    if specific:
        return specific
    persona_voice = PERSONA_VOICES.get(persona_for(scenario_id) or "")
    if persona_voice and persona_voice not in _UNAVAILABLE_VOICES:
        return persona_voice
    return _default_voice()


def _plan_refused(error: HTTPError) -> bool:
    """True, wenn ElevenLabs die Stimme wegen des Tarifs ablehnt (nicht bei anderen Fehlern)."""
    if error.code == 402:
        return True
    if error.code not in (400, 403):
        return False
    try:
        body = error.read().decode("utf-8", "replace")
    except Exception:  # Antwort nicht lesbar: als gewöhnlichen Fehler behandeln
        return False
    return any(code in body for code in _PLAN_ERRORS)


def to_audio_tags(text: str) -> str:
    """Ersetzt bekannte Markierungen durch Audio-Anweisungen; `…` und `—` bleiben im Text."""
    return _MARKER.sub(lambda match: TAGS.get(match[1], ""), text).strip()


def _tts(text: str, voice_id: str) -> bytes | None:
    """Ein Aufruf von ElevenLabs Text-to-Speech; HTTP-Fehler werden an den Aufrufer weitergereicht."""
    model = os.environ.get("ELEVENLABS_TTS_MODEL", "eleven_v3")
    # Kein Plattencache mehr: Die API-Schicht hält das Audio je Sitzung im Arbeitsspeicher und
    # verwirft es mit der Sitzung; Streamlit hält es im Sitzungszustand.
    request = Request(
        f"{BASE_URL}/v1/text-to-speech/{voice_id}",
        data=json.dumps({"text": text, "model_id": model}, ensure_ascii=False).encode("utf-8"),
        headers={"xi-api-key": _key(), "Content-Type": "application/json", "Accept": "audio/mpeg"},
        method="POST",
    )
    with urlopen(request, timeout=TIMEOUT_S) as response:
        return response.read() or None


def speak(text: str, scenario_id: str) -> bytes | None:
    """Kundentext als MP3; `None`, wenn der Sprachmodus fehlt oder ElevenLabs nicht antwortet.

    Lehnt ElevenLabs die Stimme der Persona wegen des Tarifs ab, merkt sich das Modul die Stimme
    und spricht mit der Standardstimme (ein zweiter Aufruf); andere Fehler liefern `None`.
    """
    voice_id = voice_for(scenario_id)
    if not voice_available() or voice_id is None:
        return None
    spoken = to_audio_tags(text)
    try:
        return _tts(spoken, voice_id)
    except HTTPError as exc:
        refused = _plan_refused(exc)
        exc.close()  # offene Fehlerantwort freigeben (sonst ResourceWarning)
        fallback = _default_voice()
        if not refused or fallback in (None, voice_id):
            _log.warning("Stimme nicht verfügbar: %s", exc)
            return None
        _log.warning("Stimme %s im Tarif nicht verfügbar, nutze die Standardstimme", voice_id)
        _UNAVAILABLE_VOICES.add(voice_id)
        try:
            return _tts(spoken, fallback)
        except Exception as again:  # auch die Standardstimme scheitert: Text-Chat läuft weiter
            if isinstance(again, HTTPError):
                again.close()
            _log.warning("Standardstimme nicht verfügbar: %s", again)
            return None
    except Exception as exc:  # Netz, Zeitüberschreitung: Text-Chat läuft weiter.
        _log.warning("Stimme nicht verfügbar: %s", exc)
        return None


def purge_legacy_cache() -> int:
    """Löscht den früheren Plattencache `.voice_cache` einmalig; liefert die Zahl gelöschter MP3s.

    Ältere Versionen legten Kunden-Audio dort dauerhaft ab. Die API ruft das beim Start auf, damit
    auf keinem Rechner Audio liegen bleibt, wie in der Datenschutz-Notiz angekündigt.
    """
    if not CACHE_DIR.is_dir():
        return 0
    removed = 0
    for path in CACHE_DIR.glob("*.mp3"):
        path.unlink(missing_ok=True)
        removed += 1
    try:
        CACHE_DIR.rmdir()  # nur leer; fremde Dateien bleiben unangetastet
    except OSError:
        pass
    return removed


def transcribe(audio: bytes, filename: str = "aufnahme.wav") -> str:
    """Erkennt deutsche Sprache; die Aufnahme verlässt nie den Arbeitsspeicher."""
    model = os.environ.get("ELEVENLABS_STT_MODEL", "scribe_v3")
    boundary = uuid4().hex
    parts = [
        _form_field(boundary, "model_id", model.encode()),
        _form_field(boundary, "language_code", b"de"),
        _form_field(boundary, "file", audio, filename=filename),
    ]
    body = b"".join(parts) + f"--{boundary}--\r\n".encode()
    request = Request(
        f"{BASE_URL}/v1/speech-to-text",
        data=body,
        headers={"xi-api-key": _key(), "Content-Type": f"multipart/form-data; boundary={boundary}"},
        method="POST",
    )
    try:
        with urlopen(request, timeout=TIMEOUT_S) as response:
            text = json.load(response).get("text", "")
    except Exception as exc:
        if isinstance(exc, HTTPError):
            exc.close()  # offene Fehlerantwort freigeben (sonst ResourceWarning)
        _log.warning("Spracherkennung nicht verfügbar: %s", exc)
        raise VoiceError("Spracherkennung gerade nicht verfügbar.") from exc
    if not isinstance(text, str) or not text.strip():
        raise VoiceError("Nichts verstanden – bitte erneut sprechen oder tippen.")
    return text.strip()


def _form_field(boundary: str, name: str, value: bytes, *, filename: str | None = None) -> bytes:
    """Ein Feld für multipart/form-data (ohne zusätzliche Abhängigkeit)."""
    disposition = f'form-data; name="{name}"' + (f'; filename="{filename}"' if filename else "")
    header = f"--{boundary}\r\nContent-Disposition: {disposition}\r\n"
    if filename:
        header += "Content-Type: application/octet-stream\r\n"
    return header.encode() + b"\r\n" + value + b"\r\n"


def fixture_audio(fixture: str, message_id: str) -> bytes | None:
    """Beigelegtes Audio der festen Testgespräche (Abgabe-Stufe 1 ohne Keys)."""
    path = AUDIO_DIR / fixture / f"{message_id}.mp3"
    return path.read_bytes() if path.exists() else None
