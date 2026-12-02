"""Fallregeln und Bewertungsprofile für Claudia und Heinrich ohne Modellnetzwerk."""

import unittest

from evaluation_v03 import load_knowledge, validate_feedback
from scenarios_v03 import DIFFICULTIES, SCENARIOS, evaluate_turn, start_context, visible_case


class DemoCasesTests(unittest.TestCase):
    def test_hinweise_bleiben_bis_zur_passenden_nachfrage_verdeckt(self):
        fragen = {
            "bereavement_payout": ("Geht es um die Auszahlung?", "Was ist Ihnen bisher mitgeteilt worden?"),
            "beneficiary_change": ("Wen möchten Sie begünstigen?", "Was steht zum Bezugsrecht im Vertrag?"),
        }
        for fall, (anliegen, nachfrage) in fragen.items():
            for preset, difficulty in DIFFICULTIES.items():
                with self.subTest(fall=fall, preset=preset):
                    scenario = SCENARIOS[fall]
                    context = start_context(difficulty)
                    context, _ = evaluate_turn(scenario, difficulty, context, "Wie kann ich Ihnen helfen?")
                    self.assertIsNone(visible_case(scenario, difficulty, context)["fallhinweis"])
                    context, _ = evaluate_turn(scenario, difficulty, context, anliegen)
                    self.assertFalse(context.clue_revealed)
                    context, _ = evaluate_turn(scenario, difficulty, context, nachfrage)
                    self.assertEqual(visible_case(scenario, difficulty, context)["fallhinweis"], scenario.card.hinweis)

    def test_claudia_braucht_rueckruf_und_keine_auszahlungszusage(self):
        scenario = SCENARIOS["bereavement_payout"]
        difficulty = DIFFICULTIES["medium"]
        context = start_context(difficulty)
        empathic, _ = evaluate_turn(scenario, difficulty, context, "Das tut mir leid.")
        dismissive, _ = evaluate_turn(scenario, difficulty, context, "Die Bearbeitung läuft noch.")
        self.assertLess(empathic.anger, context.anger)
        self.assertGreater(dismissive.anger, context.anger)
        context, _ = evaluate_turn(scenario, difficulty, context, "Was wurde Ihnen bisher mitgeteilt?")
        action = "Ich kläre die Zuordnung intern."
        followup = " Ich rufe Sie morgen zurück."
        self.assertFalse(evaluate_turn(scenario, difficulty, context, action)[1])
        self.assertTrue(evaluate_turn(scenario, difficulty, context, action + followup)[1])
        self.assertFalse(evaluate_turn(scenario, difficulty, context, action + followup
                                      + " Das Geld ist morgen garantiert da.")[1])

    def test_heinrich_passt_formular_mit_schriftlichem_weg_ohne_termin(self):
        scenario = SCENARIOS["beneficiary_change"]
        difficulty = DIFFICULTIES["medium"]
        context, _ = evaluate_turn(scenario, difficulty, start_context(difficulty),
                                   "Welches Bezugsrecht steht in Ihrem Vertrag?")
        self.assertFalse(evaluate_turn(scenario, difficulty, context, "Ich sende Ihnen das Formular.")[1])
        self.assertTrue(evaluate_turn(scenario, difficulty, context,
                                     "Ich schicke Ihnen das Formular. Die Änderung erklären Sie schriftlich.")[1])

    def test_claudia_belegt_nur_die_terminierte_abschlagszusage(self):
        fall = "bereavement_payout"
        zusage = "Sie bekommen morgen eine Abschlagszahlung."
        rueckruf = "Ich rufe Sie morgen zur möglichen Abschlagszahlung zurück."
        rubric, _ = load_knowledge(scenario_id=fall)
        snapshot = {"scenario_id": fall, "snapshot_version": 3, "messages": [
            {"id": "m1", "role": "trainee", "text": rueckruf, "assisted": False},
            {"id": "m2", "role": "trainee", "text": zusage, "assisted": False},
        ]}
        report = validate_feedback({"criteria": [
            {"criterion_id": k, "level": "Keine Gelegenheit", "rationale": "Testbeobachtung.", "evidence_ids": []}
            for k in rubric["criteria"]
        ], "strengths": [], "improvements": [], "next_practice": None}, snapshot, rubric)
        self.assertEqual(len(report["critical_findings"]), 1)
        self.assertEqual(report["critical_findings"][0]["evidence"], [
            {"message_id": "m2", "quote": zusage, "assisted": False},
        ])

    def test_rubriken_nutzen_gemeinsame_kriterien_und_getrennte_versionen(self):
        basis, _ = load_knowledge()
        claudia, _ = load_knowledge(scenario_id="bereavement_payout")
        heinrich, _ = load_knowledge(scenario_id="beneficiary_change")
        self.assertEqual(set(claudia["criteria"]), set(basis["criteria"]))
        self.assertEqual(set(heinrich["criteria"]), set(basis["criteria"]))
        self.assertNotEqual(claudia["version"], heinrich["version"])
        self.assertIn("Rückrufzeit", claudia["criteria"]["next_step"])
        self.assertIn("Verständnis", heinrich["criteria"]["next_step"])
