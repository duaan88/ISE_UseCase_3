"""Sichert die herausgelösten Module `llm_client` und `pruefregeln` ab.

Prüft, dass ältere Importe über `training` auf dieselben Objekte zeigen und dass die
gemeinsame Prüfregel unverändert entscheidet. Ohne Netz, ohne Modell.
"""

import unittest

import llm_client
import pruefregeln
import training


class ReExportTests(unittest.TestCase):
    """Sichert ab, dass alte Importe über `training` funktionieren und der v0.3-Kern nicht vom Altkern abhängt."""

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
    """Sichert die gemeinsame Prüfregel „terminierte Auszahlungszusage“ ab."""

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


class FallbezugTests(unittest.TestCase):
    """Bezeichnungen und Fallbezüge kommen aus Fall- und Bewertungsmodul, nicht aus der UI."""

    def test_bezeichnungen_decken_vertrag_und_rubrik_ab(self):
        from contract_v03 import Difficulty
        from evaluation_v03 import CRITERION_LABELS, load_knowledge
        from scenarios_v03 import DIFFICULTIES, DIFFICULTY_LABELS, DIMENSION_LABELS

        self.assertEqual(set(DIFFICULTY_LABELS), set(DIFFICULTIES))
        self.assertEqual(set(DIMENSION_LABELS), set(Difficulty.__annotations__) - {"preset"})
        rubric, _ = load_knowledge()
        self.assertEqual(set(CRITERION_LABELS), set(rubric["criteria"]))

    def test_kritische_regel_kommt_von_der_fallkarte(self):
        from evaluation_v03 import CRITICAL_RULES
        from scenarios_v03 import SCENARIOS, critical_rule

        self.assertEqual(critical_rule("payout_missing"), "auszahlung_termin_offen")
        self.assertIsNone(critical_rule("bereavement"))
        self.assertIsNone(critical_rule("unbekannt"))
        # Jede Regel einer Fallkarte braucht Texte für Befund und Anzeige.
        for scenario_id in SCENARIOS:
            rule_id = critical_rule(scenario_id)
            if rule_id is not None:
                # Pflichtfelder; Modellregeln haben zusätzlich source/description (Richter, Engel).
                self.assertTrue({"label", "reason", "none_found", "source"} <= set(CRITICAL_RULES[rule_id]))

    def test_testgespraeche_gehoeren_zum_angegebenen_fall(self):
        from fixture_v03 import LABELS, SCENARIO_ID, load_fixture

        for name in LABELS:
            self.assertEqual(load_fixture(name)["scenario_id"], SCENARIO_ID, name)

    def test_streamlit_enthaelt_keine_festen_fallbezuege(self):
        with open("streamlit_app.py", encoding="utf-8") as datei:
            quelltext = datei.read()
        for fest in ("payout_missing", "bereavement", "Mein Geld ist noch nicht da", "Unbelegte Auszahlungszusage"):
            self.assertNotIn(fest, quelltext)


if __name__ == "__main__":
    unittest.main()
