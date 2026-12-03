"""Prüft Anbieterwahl und HTTP-Vertrag ohne Zugangsdaten oder Netzwerk."""

import io
import json
import os
import unittest
from urllib.error import HTTPError
from unittest.mock import patch

from llm_client import Blablador, Modellfehler, model_from_environment, selected_provider


class ModellanbieterTests(unittest.TestCase):
    """Sichert die ausdrückliche Anbieterwahl ab: kein automatischer Wechsel, eigener Endpunkt je Anbieter."""

    def test_blablador_bleibt_standard(self):
        with patch.dict(os.environ, {}, clear=True):
            self.assertIs(selected_provider(), Blablador)

    def test_unbekannter_anbieter_startet_keine_anfrage(self):
        with patch.dict(os.environ, {"ISE_LLM_PROVIDER": "unbekannt"}, clear=True), patch("llm_client.urlopen") as send:
            with self.assertRaisesRegex(Modellfehler, "ISE_LLM_PROVIDER"):
                model_from_environment(timeout=30)
            send.assert_not_called()

    def test_groq_verwendet_eigenen_endpunkt_key_und_modell(self):
        config = {"ISE_LLM_PROVIDER": "groq", "GROQ_API_KEY": "groq-test", "BLABLADOR_API_KEY": "anderer-key"}
        antwort = {"choices": [{"message": {"content": "{}"}}]}
        with patch.dict(os.environ, config, clear=True), patch("llm_client.urlopen", return_value=io.BytesIO(
            json.dumps(antwort).encode()
        )) as send:
            self.assertEqual(model_from_environment(timeout=90).antwort("Bewertung", "Anweisung", {}), "{}")
        request = send.call_args.args[0]
        payload = json.loads(request.data)
        self.assertEqual(request.full_url, "https://api.groq.com/openai/v1/chat/completions")
        self.assertEqual(request.get_header("Authorization"), "Bearer groq-test")
        self.assertEqual(request.get_header("User-agent"), "ISE-Telefontraining/1.0")
        self.assertEqual(payload["model"], "openai/gpt-oss-20b")
        self.assertEqual(payload["max_completion_tokens"], 6000)
        self.assertNotIn("max_tokens", payload)
        self.assertEqual(send.call_args.kwargs["timeout"], 90)

    def test_fehler_und_fehlender_key_wechseln_den_anbieter_nicht(self):
        config = {"ISE_LLM_PROVIDER": "groq", "BLABLADOR_API_KEY": "test"}
        with patch.dict(os.environ, config, clear=True), patch("llm_client.urlopen") as send:
            with self.assertRaisesRegex(Modellfehler, "GROQ_API_KEY"):
                model_from_environment(timeout=30)
            send.assert_not_called()
            os.environ["GROQ_API_KEY"] = "test"
            send.side_effect = HTTPError("https://api.groq.com", 429, "Limit", {}, None)
            with self.assertRaisesRegex(Modellfehler, "Groq meldet HTTP 429"):
                model_from_environment(timeout=30).antwort("Kunde", "Anweisung", {})
            send.assert_called_once()
