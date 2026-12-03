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
- Keys und Stimmen kommen ausschließlich aus Umgebungsvariablen.
"""

import json
import logging
import os
from pathlib import Path
import re
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from uuid import uuid4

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

_log = logging.getLogger(__name__)


class VoiceError(Exception):
    """Spracherkennung fehlgeschlagen; die Meldung ist für die Oberfläche formuliert."""


def _key() -> str:
    """ElevenLabs-Key aus der Umgebung (nur im Backend, nie im Frontend)."""
    return os.environ.get("ELEVENLABS_API_KEY", "").strip()


def voice_available() -> bool:
    """Sprachmodus ist nur mit eigenem ElevenLabs-Key nutzbar."""
    return bool(_key())


def voice_for(scenario_id: str) -> str | None:
    """Stimme je Fall: ELEVENLABS_VOICE_<FALL>, sonst ELEVENLABS_VOICE_DEFAULT, sonst None."""
    specific = os.environ.get(f"ELEVENLABS_VOICE_{scenario_id.upper()}", "").strip()
    return specific or os.environ.get("ELEVENLABS_VOICE_DEFAULT", "").strip() or None


def to_audio_tags(text: str) -> str:
    """Ersetzt bekannte Markierungen durch Audio-Anweisungen; `…` und `—` bleiben im Text."""
    return _MARKER.sub(lambda match: TAGS.get(match[1], ""), text).strip()


def speak(text: str, scenario_id: str) -> bytes | None:
    """Kundentext als MP3; `None`, wenn der Sprachmodus fehlt oder ElevenLabs nicht antwortet."""
    voice_id = voice_for(scenario_id)
    if not voice_available() or voice_id is None:
        return None
    model = os.environ.get("ELEVENLABS_TTS_MODEL", "eleven_v3")
    spoken = to_audio_tags(text)
    # Kein Plattencache mehr: Die API-Schicht hält das Audio je Sitzung im Arbeitsspeicher und
    # verwirft es mit der Sitzung; Streamlit hält es im Sitzungszustand.
    request = Request(
        f"{BASE_URL}/v1/text-to-speech/{voice_id}",
        data=json.dumps({"text": spoken, "model_id": model}, ensure_ascii=False).encode("utf-8"),
        headers={"xi-api-key": _key(), "Content-Type": "application/json", "Accept": "audio/mpeg"},
        method="POST",
    )
    try:
        with urlopen(request, timeout=TIMEOUT_S) as response:
            audio = response.read()
    except Exception as exc:  # Netz, HTTP 4xx/5xx, Kontingent: Text-Chat läuft weiter.
        if isinstance(exc, HTTPError):
            exc.close()  # offene Fehlerantwort freigeben (sonst ResourceWarning)
        _log.warning("Stimme nicht verfügbar: %s", exc)
        return None
    return audio or None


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
