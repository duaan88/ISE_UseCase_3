"""Tests der Sprachschicht ohne Netz und ohne ElevenLabs-Credits.

Jeder HTTP-Aufruf läuft über ein gepatchtes `voice.urlopen`; der Zwischenspeicher liegt in
einem temporären Ordner. Umgebungsvariablen werden je Test isoliert.
"""

import io
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

import voice


class VoiceTestCase(unittest.TestCase):
    """Gemeinsame Basis: gepatchter HTTP-Aufruf, temporärer Ordner und isolierte Umgebungsvariablen."""

    def setUp(self):
        # Umgebung isolieren: alle ELEVENLABS_*-Variablen entfernen, nach dem Test zurücksetzen.
        env = patch.dict("os.environ", {})
        env.start()
        self.addCleanup(env.stop)
        for name in [n for n in os.environ if n.startswith("ELEVENLABS_")]:
            del os.environ[name]
        cache = TemporaryDirectory()
        self.addCleanup(cache.cleanup)
        self.cache = Path(cache.name)
        cache_patch = patch("voice.CACHE_DIR", self.cache)
        cache_patch.start()
        self.addCleanup(cache_patch.stop)
        # Vom Tarif abgelehnte Stimmen gelten je Prozess; jeder Test beginnt mit leerer Liste.
        voice._UNAVAILABLE_VOICES.clear()
        self.addCleanup(voice._UNAVAILABLE_VOICES.clear)

    def configure(self, **variables):
        os.environ.update({"ELEVENLABS_API_KEY": "test", **variables})


class SpeakTests(VoiceTestCase):
    """Sichert die Sprachausgabe ab: Audio-Anweisungen, Stimme je Fall, keine Speicherung auf der Platte."""

    def test_markierungen_werden_zu_audio_anweisungen(self):
        self.assertEqual(voice.to_audio_tags("*schluchzt* Ich … weiß nicht."), "[crying] Ich … weiß nicht.")

    def test_ohne_key_nicht_verfuegbar(self):
        with patch("voice.urlopen") as http:
            self.assertFalse(voice.voice_available())
            self.assertIsNone(voice.speak("Hallo", "payout_missing"))
        http.assert_not_called()

    def test_ohne_stimme_kein_aufruf(self):
        self.configure()
        with patch("voice.urlopen") as http:
            self.assertIsNone(voice.speak("Hallo", "payout_missing"))
        http.assert_not_called()

    def test_speak_ruft_elevenlabs_richtig_auf(self):
        self.configure(ELEVENLABS_VOICE_PAYOUT_MISSING="v1")
        with patch("voice.urlopen", return_value=io.BytesIO(b"ID3audio")) as http:
            self.assertEqual(voice.speak("*seufzt* Hallo", "payout_missing"), b"ID3audio")
        request = http.call_args.args[0]
        self.assertTrue(request.full_url.endswith("/v1/text-to-speech/v1"))
        self.assertEqual(request.get_header("Xi-api-key"), "test")
        self.assertEqual(json.loads(request.data), {"text": "[sighs] Hallo", "model_id": "eleven_v3"})
        self.assertEqual(http.call_args.kwargs["timeout"], 20)

    def test_standardstimme_gilt_ohne_fallbezogene_variable(self):
        self.configure(ELEVENLABS_VOICE_DEFAULT="standard")
        self.assertEqual(voice.voice_for("bereavement"), "standard")

    def test_audio_wird_nicht_auf_der_platte_gespeichert(self):
        # Datenschutz: Zwischenspeichern übernimmt nur die API-Schicht, je Sitzung im Arbeitsspeicher.
        self.configure(ELEVENLABS_VOICE_DEFAULT="v1")
        with patch("voice.urlopen", side_effect=lambda *a, **k: io.BytesIO(b"ID3audio")) as http:
            first = voice.speak("Hallo", "payout_missing")
            second = voice.speak("Hallo", "payout_missing")
        self.assertEqual(first, second)
        self.assertEqual(http.call_count, 2)
        self.assertEqual(list(self.cache.iterdir()), [])

    def test_alter_plattencache_wird_bereinigt(self):
        (self.cache / "alt.mp3").write_bytes(b"ID3alt")
        self.assertEqual(voice.purge_legacy_cache(), 1)
        self.assertFalse(self.cache.exists())
        self.assertEqual(voice.purge_legacy_cache(), 0)  # ohne Ordner nichts zu tun

    def test_nur_markierung_stuerzt_nicht_ab(self):
        self.configure(ELEVENLABS_VOICE_DEFAULT="v1")
        with patch("voice.urlopen", return_value=io.BytesIO(b"ID3audio")):
            result = voice.speak("*schluchzt*", "payout_missing")
        self.assertIn(result, (b"ID3audio", None))

    def test_http_fehler_gibt_none(self):
        self.configure(ELEVENLABS_VOICE_DEFAULT="v1")
        error = HTTPError("https://api.elevenlabs.io", 429, "Too Many Requests", {}, None)
        with patch("voice.urlopen", side_effect=error):
            self.assertIsNone(voice.speak("Hallo", "payout_missing"))

    def test_netzfehler_gibt_none(self):
        self.configure(ELEVENLABS_VOICE_DEFAULT="v1")
        with patch("voice.urlopen", side_effect=TimeoutError()):
            self.assertIsNone(voice.speak("Hallo", "payout_missing"))


def _refusal(code: int, status: str) -> HTTPError:
    """Nachgebildete Ablehnung von ElevenLabs mit JSON-Fehlerantwort wie im Live-Test vom 04.12."""
    body = io.BytesIO(json.dumps({"detail": {"status": status, "code": status}}).encode())
    return HTTPError("https://api.elevenlabs.io", code, "Fehler", {}, body)


class PersonaVoiceTests(VoiceTestCase):
    """Sichert die Stimme je Persona ab: Zuordnung über den Namen, Reihenfolge und Tarif-Rückfall."""

    def test_persona_aus_akte_und_variante(self):
        self.assertEqual(voice.persona_for("bereavement_payout"), "Claudia Meier")
        self.assertEqual(voice.persona_for("bereavement_payout_variant_empathy_a"), "Eva Lindner")
        self.assertEqual(voice.persona_for("suspected_fraud_variant_next_step_b"), "Rafael Neumann")
        self.assertEqual(voice.persona_for("household_cookie_jar"), "Karl Krümel")
        self.assertIsNone(voice.persona_for("unbekannt"))

    def test_jede_persona_der_faelle_hat_eine_stimme(self):
        # Neue Fälle oder Varianten ohne Eintrag fielen sonst still auf die Standardstimme zurück.
        personas = {voice.persona_for(scenario_id) for scenario_id in voice.SCENARIOS} - {None}
        self.assertEqual(personas - set(voice.PERSONA_VOICES), set())
        self.assertEqual(len(voice.PERSONA_VOICES), 21)

    def test_stimme_aus_der_tabelle(self):
        self.configure(ELEVENLABS_VOICE_DEFAULT="standard")
        self.assertEqual(voice.voice_for("bereavement_payout"), "EXAVITQu4vr4xnSDxMaL")
        self.assertEqual(voice.voice_for("beneficiary_change_variant_clarification_b"), "wBDOtfvhEE8WzytrtKvx")
        self.assertEqual(voice.voice_for("household_cookie_jar"), "rZcizibcb1rTBqSwSjpY")

    def test_fallvariable_ueberschreibt_die_tabelle(self):
        self.configure(ELEVENLABS_VOICE_BEREAVEMENT_PAYOUT="eigene", ELEVENLABS_VOICE_DEFAULT="standard")
        self.assertEqual(voice.voice_for("bereavement_payout"), "eigene")

    def test_tarif_ablehnung_nutzt_standardstimme_und_merkt_sich_das(self):
        self.configure(ELEVENLABS_VOICE_DEFAULT="standard")
        replies = [_refusal(402, "paid_plan_required"), io.BytesIO(b"ID3standard"), io.BytesIO(b"ID3standard")]
        with patch("voice.urlopen", side_effect=replies) as http:
            self.assertEqual(voice.speak("Hallo", "household_cookie_jar"), b"ID3standard")
            # Zweiter Aufruf geht direkt an die Standardstimme, ohne erneute Ablehnung.
            self.assertEqual(voice.speak("Hallo", "household_cookie_jar"), b"ID3standard")
        urls = [call.args[0].full_url for call in http.call_args_list]
        self.assertTrue(urls[0].endswith("/rZcizibcb1rTBqSwSjpY"))
        self.assertTrue(urls[1].endswith("/standard") and urls[2].endswith("/standard"))

    def test_creator_tarif_ablehnung_mit_400(self):
        self.configure(ELEVENLABS_VOICE_DEFAULT="standard")
        replies = [_refusal(400, "free_users_not_allowed"), io.BytesIO(b"ID3standard")]
        with patch("voice.urlopen", side_effect=replies):
            self.assertEqual(voice.speak("Hallo", "bereavement_payout_variant_empathy_a"), b"ID3standard")
        self.assertIn("nztoarMvjgs3c0c5DINJ", voice._UNAVAILABLE_VOICES)

    def test_andere_fehler_ohne_rueckfall(self):
        self.configure(ELEVENLABS_VOICE_DEFAULT="standard")
        error = HTTPError("https://api.elevenlabs.io", 429, "Too Many Requests", {}, None)
        with patch("voice.urlopen", side_effect=error) as http:
            self.assertIsNone(voice.speak("Hallo", "household_cookie_jar"))
        self.assertEqual(http.call_count, 1)
        self.assertEqual(voice._UNAVAILABLE_VOICES, set())


class TranscribeTests(VoiceTestCase):
    """Sichert die Spracherkennung ab: deutsche Sprache, verständliche Fehler, keine Speicherung."""

    def test_transcribe_sendet_deutsch_und_liefert_text(self):
        self.configure()
        body = io.BytesIO(json.dumps({"text": "Guten Tag"}).encode())
        with patch("voice.urlopen", return_value=body) as http:
            self.assertEqual(voice.transcribe(b"RIFFaudio"), "Guten Tag")
        request = http.call_args.args[0]
        self.assertTrue(request.full_url.endswith("/v1/speech-to-text"))
        self.assertIn(b"scribe_v3", request.data)
        self.assertIn(b'name="language_code"', request.data)
        self.assertIn(b"\r\n\r\nde\r\n", request.data)
        self.assertIn(b"RIFFaudio", request.data)

    def test_transcribe_leer_wirft_voiceerror(self):
        self.configure()
        with patch("voice.urlopen", return_value=io.BytesIO(json.dumps({"text": "  "}).encode())):
            with self.assertRaises(voice.VoiceError) as raised:
                voice.transcribe(b"RIFFaudio")
        self.assertEqual(str(raised.exception), "Nichts verstanden – bitte erneut sprechen oder tippen.")

    def test_transcribe_fehler_wirft_voiceerror(self):
        self.configure()
        with patch("voice.urlopen", side_effect=TimeoutError()):
            with self.assertRaises(voice.VoiceError) as raised:
                voice.transcribe(b"RIFFaudio")
        self.assertEqual(str(raised.exception), "Spracherkennung gerade nicht verfügbar.")

    def test_aufnahme_wird_nicht_gespeichert(self):
        self.configure()
        with patch("voice.urlopen", return_value=io.BytesIO(json.dumps({"text": "Hallo"}).encode())):
            voice.transcribe(b"RIFFaudio")
        self.assertEqual(list(self.cache.iterdir()), [])


class FixtureAudioTests(VoiceTestCase):
    """Sichert das Laden der beigelegten Aufnahmen für das Testgespräch ab."""

    def test_fehlende_datei_gibt_none(self):
        with TemporaryDirectory() as folder, patch("voice.AUDIO_DIR", Path(folder)):
            self.assertIsNone(voice.fixture_audio("regular", "regular-m001"))

    def test_vorhandene_datei_wird_gelesen(self):
        with TemporaryDirectory() as folder, patch("voice.AUDIO_DIR", Path(folder)):
            (Path(folder) / "regular").mkdir()
            (Path(folder) / "regular" / "regular-m001.mp3").write_bytes(b"ID3fixture")
            self.assertEqual(voice.fixture_audio("regular", "regular-m001"), b"ID3fixture")


if __name__ == "__main__":
    unittest.main()
