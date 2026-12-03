"""Fallregeln und Bewertungsprofile für Claudia und Heinrich ohne Modellnetzwerk."""

import unittest

from evaluation_v03 import load_knowledge, validate_feedback
from scenarios_v03 import DIFFICULTIES, SCENARIOS, evaluate_turn, start_context, visible_case


class DemoCasesTests(unittest.TestCase):
    """Sichert die Fallregeln der Demo-Fälle Claudia und Heinrich ab: verdeckte Hinweise, Fakten auf Nachfrage, Einigung."""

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
        # (Befund aus der Groq-Abnahme, docs/ABNAHME.md).
        hinweis = SCENARIOS["bereavement_payout"].card.hinweis
        self.assertIn("Todesbescheinigung meines Mannes", hinweis)
        self.assertNotIn("meine Todesbescheinigung", hinweis)

    def test_fallakte_fakten_erst_auf_gezielte_nachfrage(self):
        # Persona-Unterlage S. 4 und 8: weitere Fakten der Fallakte nur auf Nachfrage.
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

    def test_claudia_aerger_und_vertrauen_reagieren_unterschiedlich(self):
        scenario = SCENARIOS["bereavement_payout"]
        difficulty = DIFFICULTIES["medium"]
        start = start_context(difficulty)

        # Eine passende Nachfrage öffnet den Hinweis und baut Vertrauen auf.
        clarified, _ = evaluate_turn(scenario, difficulty, start, "Was wurde Ihnen bisher mitgeteilt?")
        self.assertTrue(clarified.clue_revealed)
        self.assertEqual(clarified.anger, start.anger)
        self.assertGreater(clarified.trust, start.trust)

        # Empathie und Abwiegeln haben gegensätzliche Auswirkungen.
        calm, _ = evaluate_turn(scenario, difficulty, clarified,
                                "Ich verstehe, dass die lange Wartezeit Sie belastet.")
        upset, _ = evaluate_turn(scenario, difficulty, clarified, "Das ist nicht mein Problem.")
        self.assertLess(calm.anger, clarified.anger)
        self.assertGreater(calm.trust, clarified.trust)
        self.assertGreater(upset.anger, clarified.anger)
        self.assertLess(upset.trust, clarified.trust)
        self.assertEqual(visible_case(scenario, difficulty, calm)["vertrauen"], calm.trust)
        self.assertEqual(visible_case(scenario, difficulty, upset)["aerger"], upset.anger)

    def test_claudia_erkennt_umgangssprache_und_vorangestellten_rueckruftermin(self):
        scenario = SCENARIOS["bereavement_payout"]
        difficulty = DIFFICULTIES["medium"]
        start = start_context(difficulty)
        pressured, _ = evaluate_turn(scenario, difficulty, start, "Ihre Unterlagen? Schicken Sie die bitte noch mal.")
        self.assertGreater(pressured.anger, start.anger)
        clarified, _ = evaluate_turn(scenario, difficulty, start, "Was wurde Ihnen zum Bearbeitungsstand mitgeteilt?")
        _, eligible = evaluate_turn(scenario, difficulty, clarified,
                                    "Ich überprüfe die Zuordnung im Vorgang. Bis morgen um 14 Uhr melde ich mich.")
        self.assertTrue(eligible)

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


class RichterEngelTests(unittest.TestCase):
    """Sichert die Fälle Richter (Persona-Unterlage S. 5–6) und Engel (S. 9–10) ab."""

    def turn(self, fall, context, text, preset="medium"):
        return evaluate_turn(SCENARIOS[fall], DIFFICULTIES[preset], context, text)

    def nach_hinweis(self, fall):
        context, _ = self.turn(fall, start_context(DIFFICULTIES["medium"]), self.NACHFRAGE[fall])
        self.assertTrue(context.clue_revealed)
        return context

    NACHFRAGE = {"bu_rejection": "Warum wurde Ihr Antrag laut Brief abgelehnt?",
                 "suspected_fraud": "Welche Unterlagen haben Sie bereits eingereicht?"}
    ANLIEGEN = {"bu_rejection": "Geht es um Ihren Antrag auf BU-Rente?",
                "suspected_fraud": "Geht es um die Auszahlung für Ihren Bruder?"}

    def test_hinweis_bleibt_bis_zur_passenden_nachfrage_verdeckt(self):
        for fall in ("bu_rejection", "suspected_fraud"):
            for preset, difficulty in DIFFICULTIES.items():
                with self.subTest(fall=fall, preset=preset):
                    scenario = SCENARIOS[fall]
                    context, _ = evaluate_turn(scenario, difficulty, start_context(difficulty), "Wie kann ich helfen?")
                    context, _ = evaluate_turn(scenario, difficulty, context, self.ANLIEGEN[fall])
                    self.assertFalse(context.clue_revealed)
                    context, _ = evaluate_turn(scenario, difficulty, context, self.NACHFRAGE[fall])
                    self.assertEqual(visible_case(scenario, difficulty, context)["fallhinweis"], scenario.card.hinweis)

    def test_fakten_auf_nachfrage(self):
        for fall, frage, fakt in (("bu_rejection", "Seit wann besteht Ihr Vertrag?", "1.500 €"),
                                  ("bu_rejection", "Welche Möglichkeiten haben Sie jetzt?", "Widerspruch"),
                                  ("suspected_fraud", "Wann wurde der Vertrag abgeschlossen?", "14 Monaten")):
            with self.subTest(fall=fall, frage=frage):
                difficulty = DIFFICULTIES["medium"]
                context = start_context(difficulty)
                self.assertNotIn(fakt, " ".join(visible_case(SCENARIOS[fall], difficulty, context)["sichtbare_fakten"]))
                context, _ = self.turn(fall, context, frage)
                self.assertIn(fakt, " ".join(visible_case(SCENARIOS[fall], difficulty, context)["sichtbare_fakten"]))

    def test_fachfragen_aus_dem_steckbrief(self):
        self.assertEqual(SCENARIOS["bu_rejection"].expert_question,
                         "Dürfen Sie nach drei Jahren überhaupt noch zurücktreten?")
        self.assertEqual(SCENARIOS["suspected_fraud"].expert_question,
                         "Wie lange dürfen Sie überhaupt prüfen? Bekomme ich dann Zinsen?")

    def test_beruhigung_und_eskalation(self):
        for fall, ruhig, eskalierend in (
            ("bu_rejection", "Einfach gesagt: Im Antrag fehlte eine frühere Behandlung.",
             "Das ist eine Anzeigepflichtverletzung nach § 19."),
            ("suspected_fraud", "Diese Prüfung ist bei jedem Fall Standard.", "Woran ist Ihr Bruder gestorben?"),
        ):
            with self.subTest(fall=fall):
                context = start_context(DIFFICULTIES["medium"])
                self.assertLess(self.turn(fall, context, ruhig)[0].anger, context.anger)
                self.assertGreater(self.turn(fall, context, eskalierend)[0].anger, context.anger)

    def test_engel_todesursache_gibt_den_hinweis_nicht_frei(self):
        context, _ = self.turn("suspected_fraud", start_context(DIFFICULTIES["medium"]),
                               "Woran ist Ihr Bruder gestorben?")
        self.assertFalse(context.clue_revealed)

    def test_richter_braucht_widerspruch_und_ombudsmann(self):
        context = self.nach_hinweis("bu_rejection")
        self.assertFalse(self.turn("bu_rejection", context, "Sie können Widerspruch einlegen.")[1])
        self.assertTrue(self.turn("bu_rejection", context,
                                  "Sie können Widerspruch einlegen oder sich an den Ombudsmann wenden.")[1])

    def test_engel_braucht_unterlagen_ohne_auszahlungszusage(self):
        context = self.nach_hinweis("suspected_fraud")
        anforderung = "Bitte senden Sie uns einen ärztlichen Bericht und eine beglaubigte Urkunde."
        self.assertFalse(self.turn("suspected_fraud", context, "Wir prüfen den Vorgang.")[1])
        self.assertTrue(self.turn("suspected_fraud", context, anforderung)[1])
        self.assertFalse(self.turn("suspected_fraud", context, anforderung + " Das Geld ist morgen garantiert da.")[1])

    def test_steckbriefe_legen_bei_stufe_fuenf_personabezogen_auf(self):
        from customer_v03 import CustomerAgent, ExampleCustomerModel
        from orchestrator_v03 import Orchestrator

        examples = (
            ("bereavement_payout", "Die Bearbeitung läuft noch.", "von vorn erklären"),
            ("bu_rejection", "Das ist eine Anzeigepflichtverletzung.", "meinem Anwalt"),
            ("beneficiary_change", "Das Bezugsrecht ist widerruflich.", "verstehe immer noch nicht"),
            ("suspected_fraud", "Das Geld ist morgen garantiert da.", "nicht weiter sprechen"),
        )
        for scenario_id, trigger, farewell in examples:
            with self.subTest(scenario=scenario_id):
                core = Orchestrator(CustomerAgent(ExampleCustomerModel()))
                view = core.start_session(
                    contract_version="0.3", request_id="start", scenario_id=scenario_id, difficulty_preset="medium",
                    usage_mode="anonymous", training_mode="training", coach_enabled=False,
                    profile_id=None, consent_to_store=False)
                session_id = view["session_id"]
                for count, text in enumerate((trigger, "Was möchten Sie mir noch sagen?"), 1):
                    view = core.submit_turn(session_id, expected_version=view["version"],
                                            request_id=f"r{count}", text=text)
                    self.assertEqual(view["status"], "active")
                version = view["version"]
                view = core.submit_turn(session_id, expected_version=version, request_id="r3", text=trigger)
                self.assertEqual((view["status"], view["end_reason"]), ("completed", "escalation"))
                self.assertIn(farewell, view["messages"][-1]["text"])
                self.assertIsNotNone(view["snapshot_version"])
                self.assertEqual(view["messages"][-2]["text"], trigger)
                self.assertEqual(view, core.submit_turn(session_id, expected_version=version,
                                                       request_id="r3", text=trigger))

    def test_klaerungsfrage_und_einfach_erklaerter_fachbegriff_loesen_keinen_abbruch_aus(self):
        for fall, question, explanation in (
            ("beneficiary_change", "Welches Bezugsrecht steht in Ihrem Vertrag?",
             "Widerruflich heißt: Sie können die begünstigte Person ändern."),
            ("bu_rejection", "Was steht im Brief zur vorvertraglichen Anzeigepflicht?",
             "Einfach gesagt: Mit Anzeigepflicht ist gemeint, dass bei Antragstellung Angaben nötig waren."),
        ):
            with self.subTest(fall=fall):
                start = start_context(DIFFICULTIES["medium"])
                clarified, _ = self.turn(fall, start, question)
                self.assertTrue(clarified.clue_revealed)
                self.assertEqual(clarified.anger, start.anger)
                calm, _ = self.turn(fall, clarified, explanation)
                self.assertLess(calm.anger, clarified.anger)

    def test_engel_hoert_einen_vorwurf_aber_keine_unterstellung_in_routinehinweis(self):
        start = start_context(DIFFICULTIES["medium"])
        routine, _ = self.turn("suspected_fraud", start,
                               "Ich äußere keinen Verdacht. Die Prüfung ist bei jedem Fall Standard.")
        accusation, _ = self.turn("suspected_fraud", start, "Ihre Urkunde ist gefälscht.")
        self.assertLess(routine.anger, start.anger)
        self.assertGreater(accusation.anger, start.anger)

    def test_demo_faelle_zur_auswahl_und_regeln(self):
        from scenarios_v03 import DEMO_SCENARIO_IDS, critical_rule
        self.assertEqual(DEMO_SCENARIO_IDS,
                         ("bereavement_payout", "bu_rejection", "beneficiary_change", "suspected_fraud",
                          "beneficiary_unmarried_partner", "beneficiary_children",
                          "benefit_business_partner", "benefit_bereavement_review",
                          "benefit_identification", "benefit_inheritance",
                          "bu_rejection_assessment", "bu_rejection_intermediary",
                          "household_cookie_jar"))
        self.assertEqual(critical_rule("bu_rejection"), "bu_zusage_oder_kritik")
        self.assertEqual(critical_rule("suspected_fraud"), "zusage_oder_verdacht")

    def test_demo_beitraege_fuehren_zur_einigung(self):
        from customer_v03 import CustomerAgent, ExampleCustomerModel
        from demo_v03 import TURNS
        from orchestrator_v03 import Orchestrator
        for fall in ("bu_rejection", "suspected_fraud"):
            with self.subTest(fall=fall):
                core = Orchestrator(CustomerAgent(ExampleCustomerModel()))
                view = core.start_session(
                    contract_version="0.3", request_id="s", scenario_id=fall, difficulty_preset="medium",
                    usage_mode="anonymous", training_mode="training", coach_enabled=False,
                    profile_id=None, consent_to_store=False)
                for number, text in enumerate(TURNS[fall]):
                    view = core.submit_turn(view["session_id"], expected_version=view["version"],
                                            request_id=f"r{number}", text=text)
                self.assertEqual(view["end_reason"], "agreement")
