"""Tests für Modellzugang und Ausweichmodell ohne Netz."""

import io
import json
import os
import unittest
from unittest.mock import patch

import llm_client
from llm_client import Blablador, FallbackModel, Modellausgabefehler, Modellfehler, blablador_model


class StubModel:
    """Testmodell: liefert eine feste Antwort oder wirft einen Fehler und zählt Aufrufe."""

    def __init__(self, result=None, error=None):
        self.result, self.error, self.calls = result, error, []

    def antwort(self, rolle, auftrag, daten):
        self.calls.append((rolle, auftrag, daten))
        if self.error is not None:
            raise self.error
        return self.result


class LlmClientTestCase(unittest.TestCase):
    """Gemeinsame Basis: isoliert die Umgebungsvariablen des Modellzugangs je Test."""

    def setUp(self):
        # Modell-Variablen je Test isolieren.
        env = patch.dict("os.environ", {})
        env.start()
        self.addCleanup(env.stop)
        for name in ("BLABLADOR_MODEL", "BLABLADOR_FALLBACK_MODEL"):
            os.environ.pop(name, None)


class BlabladorModelTests(LlmClientTestCase):
    """Sichert die Modellwahl für Blablador ab (Argument vor Umgebungsvariable)."""

    def test_blablador_modell_aus_argument(self):
        client = Blablador("k", model="x")
        self.assertEqual(client.modellname, "x")
        body = io.BytesIO(json.dumps({"choices": [{"message": {"content": "ok"}}]}).encode())
        with patch("llm_client.urlopen", return_value=body) as http:
            client.antwort("Kunde", "a", {})
        self.assertEqual(json.loads(http.call_args.args[0].data)["model"], "x")

    def test_blablador_modell_aus_umgebung(self):
        self.assertEqual(Blablador("k").modellname, "alias-fast")
        os.environ["BLABLADOR_MODEL"] = "y"
        self.assertEqual(Blablador("k").modellname, "y")


class FallbackModelTests(LlmClientTestCase):
    """Sichert das Ausweichmodell ab: genau ein Ausweichversuch, keine Gesprächsdaten im Protokoll."""

    def test_hauptmodell_antwortet_ohne_ausweich(self):
        primary, fallback = StubModel("A"), StubModel("B")
        self.assertEqual(FallbackModel(primary, fallback).antwort("Kunde", "a", {"x": 1}), "A")
        self.assertEqual(fallback.calls, [])

    def test_zeitueberschreitung_weicht_aus(self):
        primary, fallback = StubModel(error=Modellfehler("Zeit")), StubModel("B")
        self.assertEqual(FallbackModel(primary, fallback).antwort("Kunde", "a", {"x": 1}), "B")
        self.assertEqual(fallback.calls, [("Kunde", "a", {"x": 1})])

    def test_unbrauchbare_ausgabe_weicht_aus(self):
        primary, fallback = StubModel(error=Modellausgabefehler("Format")), StubModel("B")
        self.assertEqual(FallbackModel(primary, fallback).antwort("Kunde", "a", {}), "B")

    def test_beide_scheitern_fehler_des_ausweichs(self):
        error = Modellfehler("Ausweich auch weg")
        model = FallbackModel(StubModel(error=Modellfehler("Haupt weg")), StubModel(error=error))
        with self.assertRaises(Modellfehler) as raised:
            model.antwort("Kunde", "a", {})
        self.assertIs(raised.exception, error)

    def test_anderer_fehler_wird_nicht_verschluckt(self):
        fallback = StubModel("B")
        with self.assertRaises(KeyError):
            FallbackModel(StubModel(error=KeyError("bug")), fallback).antwort("Kunde", "a", {})
        self.assertEqual(fallback.calls, [])

    def test_protokoll_ohne_gespraechsdaten(self):
        model = FallbackModel(StubModel(error=Modellfehler("Zeit")), StubModel("B"))
        with self.assertLogs("llm_client", "WARNING") as logs:
            model.antwort("Kunde", "geheimer Auftrag", {"servicebeitrag": "geheimer Servicebeitrag"})
        output = "\n".join(logs.output)
        self.assertIn("Kunde", output)
        self.assertNotIn("geheimer", output)


class FactoryTests(LlmClientTestCase):
    """Sichert ab, wann `blablador_model` ein Ausweichmodell einbaut und wann nicht."""

    def test_fabrik_standard(self):
        model = blablador_model("k", primary_timeout=8, fallback_timeout=30)
        self.assertIsInstance(model, FallbackModel)
        self.assertEqual((model.primary.modellname, model.primary.timeout), ("alias-fast", 8))
        self.assertEqual((model.fallback.modellname, model.fallback.timeout), ("alias-qwen38-quick", 30))
        self.assertEqual(llm_client.FALLBACK_MODEL_DEFAULT, "alias-qwen38-quick")

    def test_fabrik_ohne_ausweich(self):
        os.environ["BLABLADOR_FALLBACK_MODEL"] = "  "
        model = blablador_model("k", primary_timeout=8, fallback_timeout=30)
        self.assertIsInstance(model, Blablador)
        self.assertEqual(model.timeout, 8)

    def test_fabrik_trimmt_variable(self):
        os.environ["BLABLADOR_FALLBACK_MODEL"] = " alias-large "
        model = blablador_model("k", primary_timeout=8, fallback_timeout=30)
        self.assertEqual(model.fallback.modellname, "alias-large")

    def test_fabrik_gleiches_modell_kein_ausweich(self):
        os.environ.update(BLABLADOR_MODEL="alias-fast", BLABLADOR_FALLBACK_MODEL="alias-fast")
        self.assertIsInstance(blablador_model("k", primary_timeout=8, fallback_timeout=30), Blablador)


if __name__ == "__main__":
    unittest.main()
