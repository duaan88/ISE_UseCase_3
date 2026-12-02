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

    def test_claudia_hinweis_meint_die_bescheinigung_ihres_mannes(self):
        # Persona-Unterlage S. 4: Die Todesbescheinigung des Ehemanns wurde falsch zugeordnet
        # (Befund aus der Groq-Abnahme, docs/ABNAHME.md). Autor: Lucas (A).
        hinweis = SCENARIOS["bereavement_payout"].card.hinweis
        self.assertIn("Todesbescheinigung meines Mannes", hinweis)
        self.assertNotIn("meine Todesbescheinigung", hinweis)

    def test_fallakte_fakten_erst_auf_gezielte_nachfrage(self):
        # Persona-Unterlage S. 4 und 8: weitere Fakten der Fallakte nur auf Nachfrage. Autor: Lucas (A).
        faelle = {
            "bereavement_payout": (("Wie lautet Ihre Vertragsnummer?", "LV 1004-5583"),
                                   ("Wie hoch ist Ihre monatliche Rate?", "1.150 €")),
            "beneficiary_change": (("Wie heißt Ihre Enkelin?", "Lena Braun"),
                                   ("Wie lautet die Anschrift Ihrer Enkelin?", "Musterstraße 1")),
        }
        difficulty = DIFFICULTIES["medium"]
        for fall, nachfragen in faelle.items():
            scenario = SCENARIOS[fall]
            for frage, fakt in nachfragen:
                with self.subTest(fall=fall, frage=frage):
                    context = start_context(difficulty)
                    context, _ = evaluate_turn(scenario, difficulty, context, "Wie kann ich Ihnen helfen?")
                    self.assertNotIn(fakt, " ".join(visible_case(scenario, difficulty, context)["sichtbare_fakten"]))
                    context, _ = evaluate_turn(scenario, difficulty, context, frage)
                    self.assertIn(fakt, " ".join(visible_case(scenario, difficulty, context)["sichtbare_fakten"]))
                    # Ein Fakt auf Nachfrage gibt den Haupthinweis nicht frei.
                    self.assertFalse(context.clue_revealed)

    def test_fakten_auf_nachfrage_stehen_in_der_fallreferenz(self):
        ids = {fact["id"] for fact in SCENARIOS["bereavement_payout"].reference()["facts"]}
        self.assertTrue({"contract_number", "house_rate"} <= ids)

    def test_heinrich_liest_ungenau_und_fragt_nach(self):
        self.assertIn("fragt zwei- bis dreimal nach", SCENARIOS["beneficiary_change"].card.persona)

    def test_fachfrage_folgt_einmal_auf_den_hinweis(self):
        from customer_v03 import CustomerAgent, ExampleCustomerModel
        from orchestrator_v03 import Orchestrator

        fragen = {
            "bereavement_payout": ("Das tut mir leid. Was wurde Ihnen bisher mitgeteilt?",
                                   "Bekomme ich wenigstens einen Teil vorab?"),
            "beneficiary_change": ("Was steht zum Bezugsrecht im Vertrag?",
                                   "Kann mein Sohn das später anfechten oder einen Pflichtteil verlangen?"),
        }
        for fall, (nachfrage, fachfrage) in fragen.items():
            with self.subTest(fall=fall):
                core = Orchestrator(CustomerAgent(ExampleCustomerModel()))
                view = core.start_session(
                    contract_version="0.3", request_id="start", scenario_id=fall, difficulty_preset="medium",
                    usage_mode="anonymous", training_mode="training", coach_enabled=False,
                    profile_id=None, consent_to_store=False)
                view = core.submit_turn(view["session_id"], expected_version=0, request_id="r1", text=nachfrage)
                antwort = view["messages"][-1]["text"]
                self.assertTrue(antwort.startswith(SCENARIOS[fall].card.hinweis))
                self.assertTrue(antwort.endswith(fachfrage))
                view = core.submit_turn(view["session_id"], expected_version=1, request_id="r2",
                                        text="Ich verstehe Ihre Sorge.")
                self.assertNotIn(fachfrage, view["messages"][-1]["text"])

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
