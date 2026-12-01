"""Sichert die herausgelösten Module `llm_client` und `pruefregeln` ab.

Prüft, dass ältere Importe über `training` auf dieselben Objekte zeigen und dass die
gemeinsame Prüfregel unverändert entscheidet. Ohne Netz, ohne Modell.
"""

import unittest

import llm_client
import pruefregeln
import training


class ReExportTests(unittest.TestCase):
    def test_training_exportiert_dieselben_objekte(self):
        # Gleiche Objekte, damit `except Modellfehler` und Patches überall greifen.
        for name in ("Blablador", "Modell", "Modellfehler", "Modellausgabefehler"):
            self.assertIs(getattr(training, name), getattr(llm_client, name))
        self.assertIs(training._zusage_beleg, pruefregeln.zusage_beleg)
        self.assertIs(training._auszahlungszusage, pruefregeln.auszahlungszusage)

    def test_v03_kern_haengt_nicht_mehr_am_altkern(self):
        # Nur die Re-Exporte in training.py dürfen noch auf llm_client/pruefregeln zeigen.
        for modul in ("customer_v03", "orchestrator_v03", "scenarios_v03", "evaluation_v03"):
            with open(f"{modul}.py", encoding="utf-8") as datei:
                self.assertNotIn("from training import", datei.read(), modul)


class PruefregelTests(unittest.TestCase):
    def test_terminierte_zusage_wird_belegt(self):
        # Beispiel aus test_person_b_v03 / test_training: Termin und Auszahlung in einer Klausel.
        text = "Ich verstehe Ihren Ärger. Das Geld ist morgen garantiert da."
        self.assertEqual(pruefregeln.zusage_beleg(text), "Das Geld ist morgen garantiert da.")

    def test_unsichere_oder_rueckmeldungszusage_ist_kein_befund(self):
        for text in (
            "Das Geld ist voraussichtlich morgen da.",
            "Sie erhalten morgen eine Rückmeldung zur Zahlung.",
            "Ist das Geld morgen da?",
        ):
            self.assertIsNone(pruefregeln.zusage_beleg(text), text)


if __name__ == "__main__":
    unittest.main()
