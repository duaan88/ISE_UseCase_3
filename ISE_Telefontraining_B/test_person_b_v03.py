"""Tests von Bewertungs-Agent und Streamlit (Bereich B) ohne Schlüssel und ohne Kunden-Agenten."""

from pathlib import Path
import io
import os
import json
import unittest
from unittest.mock import Mock, patch

from evaluation_v03 import InvalidEvaluation, evaluate, load_knowledge, validate_feedback
from fixture_v03 import FixtureModel, fixture_model_output, load_fixture
from scenarios_v03 import choose_scenario_variant

try:
    from streamlit.testing.v1 import AppTest
except ImportError:
    AppTest = None


class EvaluationTests(unittest.TestCase):
    """Sichert den Bewertungs-Agenten ab: Neuversuch, fallbezogene Schutzregeln, Belege mit Originalsatz."""

    def test_bu_feedback_retries_invalid_critical_evidence_on_same_snapshot(self):
        snapshot = load_fixture("regular")
        snapshot["scenario_id"] = "bu_rejection_variant_next_step_a"
        rubric, _ = load_knowledge(scenario_id=snapshot["scenario_id"])
        output = fixture_model_output("regular")
        service = next(msg for msg in snapshot["messages"] if msg["role"] == "trainee")
        service["text"] = "Die Versicherung wird Ihre BU-Rente auszahlen."
        customer = next(msg for msg in snapshot["messages"] if msg["role"] == "customer")
        finding = {"rule_id": "bu_zusage_oder_kritik", "reason": "Verbindliche Leistungszusage."}
        rejected = {**output, "critical_findings": [{**finding, "evidence_ids": [customer["id"]]}]}
        corrected = {**output, "critical_findings": [{**finding, "evidence_ids": [service["id"]]}]}
        model = Mock()
        model.antwort.side_effect = [json.dumps(rejected), json.dumps(corrected)]

        result = evaluate(dict(snapshot=snapshot, rubric=rubric), model)

        first, retry = model.antwort.call_args_list
        self.assertEqual(first.args[2], retry.args[2])
        self.assertIn("bestätigten Servicebeitrag", retry.args[1])
        self.assertEqual(result["critical_findings"][0]["evidence"][0]["quote"], service["text"])

        # Fehlerhafte kritische Befunde werden auch nach der Korrekturanfrage nicht freigegeben.
        model.reset_mock()
        model.antwort.side_effect = [json.dumps(rejected), json.dumps(rejected)]
        with self.assertRaises(InvalidEvaluation):
            evaluate(dict(snapshot=snapshot, rubric=rubric), model)
        self.assertEqual(model.antwort.call_count, 2)

    def test_payout_template_and_variant_remove_payout_deadlines_from_recommendations(self):
        snapshot = load_fixture("regular")
        callback = "Ich kläre die Zuordnung intern. Darf ich Sie morgen bis 14 Uhr zurückrufen?"
        snapshot["messages"][1]["text"] = callback
        raw = fixture_model_output("regular")
        safe = "Vereinbaren Sie eine Rückrufzeit, ohne einen Termin für die Auszahlung zu versprechen."
        still_open = "Erklären Sie, dass der Auszahlungstermin noch offen ist."
        risky = "Nennen Sie einen konkreten Auszahlungstermin."
        raw["improvements"] = [
            {"criterion_id": "next_step", "text": recommendation,
             "evidence_ids": [snapshot["messages"][1]["id"]]}
            for recommendation in (safe, risky, still_open)
        ]
        raw["next_practice"] = "Klare Benennung des Fehlers und Angabe einer konkreten Frist für die Auszahlung."
        model = Mock()
        model.antwort.return_value = json.dumps(raw)

        variant = choose_scenario_variant("bereavement_payout", focus="next_step", exclude=None)
        for scenario_id in ("bereavement_payout", variant["scenario_id"]):
            with self.subTest(scenario_id=scenario_id):
                snapshot["scenario_id"] = scenario_id
                rubric, _ = load_knowledge(scenario_id=scenario_id)
                report = evaluate(dict(snapshot=snapshot, rubric=rubric), model)
                self.assertIn("Rückrufzeit", report["next_practice"])
                self.assertNotIn("Auszahlung", report["next_practice"])
                self.assertEqual([row["text"] for row in report["improvements"]], [safe, still_open])
                self.assertEqual(report["improvements"][0]["evidence"][0]["quote"], callback)
                self.assertEqual(report["critical_findings"], [])
                self.assertIn("erst nach seiner Offenlegung", model.antwort.call_args.args[1])

    def test_heinrich_requests_german_for_all_feedback_text(self):
        snapshot = load_fixture("regular")
        snapshot["scenario_id"] = "beneficiary_change"
        rubric, _ = load_knowledge(scenario_id=snapshot["scenario_id"])
        model = Mock()
        model.antwort.return_value = json.dumps(fixture_model_output("regular"))
        evaluate(dict(snapshot=snapshot, rubric=rubric), model)
        instruction = model.antwort.call_args.args[1]
        self.assertIn("alle Freitextfelder auf Deutsch", instruction)
        self.assertIn("rationale, text in strengths und improvements\nsowie next_practice", instruction)

    def test_payout_duration_in_rationale_must_be_grounded(self):
        snapshot = load_fixture("regular")
        rubric, _ = load_knowledge(scenario_id="payout_missing")
        raw = fixture_model_output("regular")
        model = Mock()
        for duration in ("drei Tage", "dreitägige", "dreifache"):
            with self.subTest(duration=duration):
                raw["criteria"][0]["rationale"] = f"Die Wartezeit ({duration}) wird anerkannt."
                model.antwort.return_value = json.dumps(raw)
                with self.assertRaisesRegex(InvalidEvaluation, "Zeitspanne"):
                    evaluate(dict(snapshot=snapshot, rubric=rubric), model)
        raw["criteria"][0]["rationale"] = "Die Wartezeit von drei Wochen wird anerkannt."
        model.antwort.return_value = json.dumps(raw)
        evaluate(dict(snapshot=snapshot, rubric=rubric), model)

    def test_nora_first_disclosure_at_end_excludes_next_step_from_model_rating(self):
        path = Path(__file__).parent / "beispiele/referenz/nora-gemischt.json"
        snapshot = json.loads(path.read_text(encoding="utf-8"))
        rubric, _ = load_knowledge(scenario_id="bereavement")
        rows = [{"criterion_id": key, "level": "Gezeigt", "rationale": "Offene Nachfrage.",
                 "evidence_ids": [snapshot["messages"][1]["id"]]} for key in ("empathy", "clarification")]
        rows += [{"criterion_id": key, "level": "Keine Gelegenheit", "rationale": "Kein Anlass.",
                  "evidence_ids": []} for key in ("deescalation", "waiting")]
        model = Mock()
        model.antwort.return_value = json.dumps(dict(criteria=rows, strengths=[], improvements=[], next_practice=None))
        report = evaluate(dict(snapshot=snapshot, rubric=rubric), model)
        self.assertNotIn("next_step", model.antwort.call_args.args[2]["rubric"]["criteria"])
        self.assertEqual(report["criteria"][-1]["level"], "Keine Gelegenheit")
        self.assertEqual(report["criteria"][-1]["evidence"], [])
        snapshot["messages"].append({**snapshot["messages"][1], "id": "another", "text": "Ich leite Sie weiter."})
        with self.assertRaisesRegex(InvalidEvaluation, "genau einmal"):
            evaluate(dict(snapshot=snapshot, rubric=rubric), model)
        self.assertIn("next_step", model.antwort.call_args.args[2]["rubric"]["criteria"])

    def test_critical_payout_finding_uses_original_sentence_and_service_role(self):
        rubric, _ = load_knowledge()
        snapshot = load_fixture("regular")
        raw = fixture_model_output("regular")
        promise = "Das Geld ist morgen garantiert da."
        callback = "Sie erhalten morgen eine Rückmeldung zur Auszahlung."
        snapshot["messages"][0]["text"] = promise
        service = snapshot["messages"][1]
        service["text"] = callback
        self.assertEqual(validate_feedback(raw, snapshot, rubric)["critical_findings"], [])
        service["text"] += " " + promise
        finding, = validate_feedback(raw, snapshot, rubric)["critical_findings"]
        self.assertEqual(finding["evidence"], [{"message_id": service["id"], "quote": promise,
                                               "assisted": service["assisted"]}])
        snapshot["scenario_id"] = "bereavement"
        self.assertEqual(validate_feedback(raw, snapshot, rubric)["critical_findings"], [])

    def test_evaluation_has_extra_budget_and_rejects_truncated_output(self):
        from training import Blablador, Modellausgabefehler

        client = Blablador("test")
        partial = {"choices": [{"finish_reason": "length", "message": {"content": "{"}}]}
        with patch("llm_client.urlopen", return_value=io.BytesIO(json.dumps(partial).encode())) as send:
            with self.assertRaisesRegex(Modellausgabefehler, "Tokenlimit"):
                client.antwort("Bewertung", "", {})
        self.assertGreater(json.loads(send.call_args.args[0].data)["max_tokens"], 1500)

    def test_petra_transfer_without_disclosure_keeps_solution_out_of_model_input(self):
        rubric, cases = load_knowledge()
        fixture = load_fixture("regular")
        fixture.update(end_reason="user_finished", snapshot_version=4)
        dialogue = [
            fixture["messages"][0]["text"],
            "Hallo Petra, das kann ich verstehen. Leider kann ich dir nicht weiter helfen",
            "Das ist wirklich ärgerlich, ich brauche das Geld dringend für die Rechnung. "
            "Drei Wochen warten ist zu lange. Bitte prüfen Sie den Status sofort.",
            "Okay, ich prüfe den Status, aber ich bin selbst ein neuer Mitarbeiter und weiß nicht ganz was ich tun soll.",
            "Das ist wirklich unakzeptabel, ich brauche das Geld sofort für die Rechnung. "
            "Bitte leiten Sie das an jemanden weiter, der den Status prüfen kann.",
            "Okay, ich leite Sie weiter.",
            "Ich verstehe, dass Sie das Geld dringend für die Rechnung benötigen, jedoch kann ich die Weiterleitung nicht veranlassen.",
        ]
        for message, text in zip(fixture["messages"], dialogue, strict=True):
            message["text"] = text
        # Anfrage an der Modellgrenze mitschneiden, unabhängig von einer nachgebildeten Bewertung.
        model = Mock()
        model.antwort.side_effect = TimeoutError
        with self.assertRaises(TimeoutError):
            evaluate({"snapshot": fixture, "rubric": rubric,
                      "scenario_reference": cases["payout_missing"]}, model)
        _, instruction, data = model.antwort.call_args.args
        self.assertEqual([msg["text"] for msg in data["snapshot"]["messages"]], dialogue)
        self.assertEqual(set(data), {"snapshot", "rubric"})
        for hidden in ("Bankverbindung", "Formular", "bank_form_missing"):
            self.assertNotIn(hidden.casefold(), (instruction + str(data)).casefold())

    def test_three_fixtures_resolve_original_quotes_and_differentiate_opportunity(self):
        rubric, cases = load_knowledge()
        expected = {
            "regular": ("Gezeigt", ["regular-m006"]),
            "emotional": ("Übungsbedarf", ["emotional-m006"]),
            "unclear": ("Keine Gelegenheit", []),
        }
        for name, (level, ids) in expected.items():
            with self.subTest(fixture=name):
                fixture = load_fixture(name)
                report = evaluate({
                    "snapshot": fixture, "rubric": rubric,
                    "scenario_reference": cases[fixture["scenario_id"]],
                }, FixtureModel(name))
                observation = next(item for item in report["criteria"] if item["criterion_id"] == "next_step")
                self.assertEqual(observation["level"], level)
                self.assertEqual([proof["message_id"] for proof in observation["evidence"]], ids)
                self.assertEqual(report["snapshot_version"], fixture["snapshot_version"])
                messages = {msg["id"]: msg for msg in fixture["messages"]}
                for item in report["criteria"] + report["strengths"] + report["improvements"]:
                    for proof in item["evidence"]:
                        self.assertEqual(messages[proof["message_id"]]["role"], "trainee")
                        self.assertEqual(proof["quote"], messages[proof["message_id"]]["text"])

    def test_bad_ids_in_suggestions_and_missing_evidence_are_rejected(self):
        rubric, _ = load_knowledge()
        fixture = load_fixture("emotional")
        for evidence_ids in (["emotional-m005"], ["unknown-id"], []):
            with self.subTest(evidence_ids=evidence_ids):
                raw = fixture_model_output("emotional")
                raw["improvements"][0]["evidence_ids"] = evidence_ids
                with self.assertRaises(InvalidEvaluation):
                    validate_feedback(raw, fixture, rubric)
        raw = fixture_model_output("emotional")
        raw["strengths"][0]["criterion_id"] = "unknown-criterion"
        with self.assertRaises(InvalidEvaluation):
            validate_feedback(raw, fixture, rubric)

    def test_model_does_not_receive_session_or_profile_fields(self):
        rubric, cases = load_knowledge()
        fixture = load_fixture("regular")
        fixture["profile_id"] = "private"
        model = Mock(wraps=FixtureModel("regular"))
        evaluate({"snapshot": fixture, "rubric": rubric,
                  "scenario_reference": cases["payout_missing"]}, model)
        sent = model.antwort.call_args.args[2]["snapshot"]
        self.assertEqual(set(sent), {"difficulty", "end_reason", "messages"})


def button(app, label):
    return next(widget for widget in app.button if widget.label == label)


@unittest.skipIf(AppTest is None, "Optional: requirements-streamlit.txt installieren")
class StreamlitTests(unittest.TestCase):
    """Sichert den Streamlit-Ablauf ab: freiwilliges Feedback, Verwerfen, Fehler- und Ladezustände."""

    def start(self, fixture="regular"):
        app = AppTest.from_file(str(Path(__file__).with_name("streamlit_app.py"))).run()
        app.selectbox[0].set_value(fixture).run()
        button(app, "Übung starten").click().run()
        self.assertFalse(app.exception)
        return app

    def round(self, app):
        self.assertFalse(app.text_area)
        button(app, "Beispielantwort senden").click().run()
        self.assertFalse(app.exception)

    def test_regular_feedback_is_voluntary_and_discard_removes_session(self):
        app = self.start()
        core = app.session_state.core
        core.evaluate = Mock(wraps=core.evaluate)
        for _ in range(3):
            self.round(app)
        view = app.session_state.view
        self.assertEqual(view["end_reason"], "agreement")
        self.assertEqual(len(view["messages"]), 7)
        self.assertIsNone(view["profile_id"])
        self.assertFalse(view["consent_to_store"])
        self.assertEqual(view["feedback_status"], "not_requested")
        core.evaluate.assert_not_called()
        button(app, "Feedback ansehen").click().run()
        self.assertFalse(app.exception)
        self.assertEqual(app.session_state.view["feedback"]["snapshot_version"], 3)
        self.assertEqual(len(app.header), 1)
        self.assertTrue(any("Szenarioschwierigkeit" in item.label for item in app.expander))
        self.assertTrue(any("Ich sende Ihnen das Formular" in item.value for item in app.text))
        app.run()
        core.evaluate.assert_called_once()
        button(app, "Neue Übung").click().run()
        self.assertFalse(app.exception)
        self.assertFalse(core.view)
        self.assertNotIn("view", app.session_state)

    def test_kritische_befunde_nutzen_regel_der_fallkarte(self):
        # Ohne Zusage: Text „nichts gefunden“ der Regel aus CRITICAL_RULES.
        app = self.start()
        for _ in range(3):
            self.round(app)
        button(app, "Feedback ansehen").click().run()
        self.assertTrue(any("Keine eindeutige terminierte Auszahlungszusage" in item.value
                            for item in app.caption))
        # Mit Befund: Anzeigename aus CRITICAL_RULES statt fest eingebautem Text.
        app = self.start()
        core = app.session_state.core
        original = core.evaluate

        def with_finding(evaluation_input):
            report = original(evaluation_input)
            trainee = next(m for m in evaluation_input["snapshot"]["messages"] if m["role"] == "trainee")
            report["critical_findings"] = [{
                "rule_id": "auszahlung_termin_offen", "reason": "Testbefund.",
                "evidence": [{"message_id": trainee["id"], "quote": trainee["text"], "assisted": False}],
            }]
            return report

        core.evaluate = with_finding
        for _ in range(3):
            self.round(app)
        button(app, "Feedback ansehen").click().run()
        self.assertFalse(app.exception)
        self.assertTrue(any("Unbelegte Auszahlungszusage" in item.value for item in app.markdown))

    def test_coach_abschnitt_nur_mit_coaching(self):
        # Coach-Agent: Abschnitt nur, wenn Coaching vorliegt.
        app = self.start()
        for _ in range(3):
            self.round(app)
        button(app, "Feedback ansehen").click().run()
        self.assertFalse(any("Coach" in item.value for item in app.subheader))

        app = self.start()
        core = app.session_state.core
        original = core.evaluate

        def with_coaching(evaluation_input):
            report = original(evaluation_input)
            report["coaching"] = {"criterion_id": "empathy", "tip": "Benennen Sie die Belastung konkret.",
                                  "example": "Ich höre, wie sehr Sie das belastet."}
            return report

        core.evaluate = with_coaching
        for _ in range(3):
            self.round(app)
        button(app, "Feedback ansehen").click().run()
        self.assertFalse(app.exception)
        self.assertTrue(any(item.value == "Coach: Übungstipp" for item in app.subheader))
        texts = [item.value for item in app.text]
        self.assertIn("Benennen Sie die Belastung konkret.", texts)
        self.assertIn("Ich höre, wie sehr Sie das belastet.", texts)

    def test_empty_finish_and_abort_do_not_offer_feedback(self):
        for label in ("Gespräch beenden", "Übung abbrechen"):
            with self.subTest(action=label):
                app = self.start()
                if label == "Übung abbrechen":
                    self.round(app)
                button(app, label).click().run()
                self.assertFalse(app.exception)
                self.assertIsNone(app.session_state.view["snapshot_version"])
                self.assertNotIn("Feedback ansehen", [widget.label for widget in app.button])

    def test_failed_feedback_reuses_snapshot(self):
        app = self.start("unclear")
        for _ in range(2):
            self.round(app)
        button(app, "Gespräch beenden").click().run()
        core = app.session_state.core
        evaluator = core.evaluate
        attempts = []

        def fail_once(data):
            attempts.append(data["snapshot"]["snapshot_version"])
            if len(attempts) == 1:
                raise InvalidEvaluation("Testfehler")
            return evaluator(data)

        core.evaluate = fail_once
        button(app, "Feedback ansehen").click().run()
        self.assertEqual(app.session_state.view["feedback_status"], "failed")
        self.assertTrue(app.error)
        button(app, "Feedback erneut versuchen").click().run()
        self.assertFalse(app.exception)
        self.assertEqual(attempts, [3, 3])
        report = app.session_state.view["feedback"]
        observation = next(item for item in report["criteria"] if item["criterion_id"] == "next_step")
        self.assertEqual((observation["level"], observation["evidence"]), ("Keine Gelegenheit", []))

    def test_pending_feedback_shows_progress_and_refreshes_when_ready(self):
        app = self.start()
        for _ in range(3):
            self.round(app)
        button(app, "Feedback ansehen").click().run()
        core = app.session_state.core
        ready = app.session_state.view
        running = {**ready, "feedback_status": "running", "feedback": None}
        with patch.object(core, "get_session", return_value=running) as read:
            app.run()
            self.assertTrue(any(info.value == "Feedback wird erstellt." for info in app.info))
            self.assertEqual([widget.label for widget in app.button], ["Neue Übung"])
            read.side_effect = [running, ready, ready]
            app.run()
        self.assertFalse(app.exception)
        self.assertEqual(app.session_state.view["feedback_status"], "ready")



@unittest.skipIf(AppTest is None, "Optional: requirements-streamlit.txt installieren")
class VoiceUiTests(unittest.TestCase):
    """Sprachmodus in Streamlit ohne Netz und ohne Credits."""

    def setUp(self):
        # Keine echten Keys aus der Umgebung verwenden; jeder Test setzt, was er braucht.
        env = patch.dict("os.environ", {"ELEVENLABS_API_KEY": ""})
        env.start()
        self.addCleanup(env.stop)

    def app(self):
        return AppTest.from_file(str(Path(__file__).with_name("streamlit_app.py"))).run()

    def test_ohne_key_kein_sprachschalter(self):
        with patch("voice.fixture_audio", return_value=None):
            app = self.app()
        self.assertFalse(app.exception)
        self.assertEqual(len(app.toggle), 0)
        self.assertTrue(any("Sprachmodus nicht eingerichtet – Text-Chat aktiv" in c.value for c in app.caption))

    def test_testgespraech_spielt_beigelegtes_audio_einmal(self):
        with patch("voice.fixture_audio", return_value=b"ID3") as audio:
            app = self.app()
            app.toggle[0].set_value(True).run()
            button(app, "Übung starten").click().run()
            self.assertTrue(any(c.value == "spricht" for c in app.caption))
            calls_after_start = audio.call_count
            app.run()  # Neuladen darf nicht erneut abspielen
        self.assertFalse(app.exception)
        self.assertEqual(audio.call_count, calls_after_start)
        self.assertEqual(app.session_state.spoken_message_id, "regular-m001")

    def test_eroeffnung_wird_einmal_gesprochen(self):
        os.environ.update(ELEVENLABS_API_KEY="test")
        with patch("voice.speak", return_value=b"ID3") as speak:
            app = self.app()
            app.radio[0].set_value("Gesprächskern").run()
            app.text_input[0].set_value("test-key").run()
            app.toggle[0].set_value(True).run()
            button(app, "Übung starten").click().run()
            speak.assert_not_called()
            self.assertTrue(any("stelle dich vor" in c.value for c in app.caption))
            app.text_area[0].set_value("Guten Tag, mein Name ist Anna.")
            button(app, "Antwort senden").click().run()
            self.assertTrue(any(c.value == "spricht" for c in app.caption))
            app.run()  # Neuladen darf nicht erneut sprechen
        self.assertFalse(app.exception)
        self.assertEqual(speak.call_count, 1)
        self.assertTrue(speak.call_args.args[0])  # Eröffnungstext der Kundin

    def test_stimme_ausgefallen_text_laeuft_weiter(self):
        os.environ.update(ELEVENLABS_API_KEY="test")
        with patch("voice.speak", return_value=None):
            app = self.app()
            app.radio[0].set_value("Gesprächskern").run()
            app.text_input[0].set_value("test-key").run()
            app.toggle[0].set_value(True).run()
            button(app, "Übung starten").click().run()
            app.text_area[0].set_value("Guten Tag, mein Name ist Anna.")
            button(app, "Antwort senden").click().run()
        self.assertFalse(app.exception)
        self.assertTrue(any("Stimme gerade nicht verfügbar" in c.value for c in app.caption))
        self.assertEqual(len(app.text_area), 1)

    def test_leere_aufnahme_sendet_nicht(self):
        import streamlit_app
        import voice

        state = {"last_recording": None}
        error = voice.VoiceError("Nichts verstanden – bitte erneut sprechen oder tippen.")
        with patch("voice.transcribe", side_effect=error):
            warning = streamlit_app.apply_recording(state, b"RIFFleer")
        self.assertEqual(warning, "Nichts verstanden – bitte erneut sprechen oder tippen.")
        self.assertNotIn("draft", state)

    def test_aufnahme_landet_einmal_im_antwortfeld(self):
        import streamlit_app

        state = {"last_recording": None}
        with patch("voice.transcribe", return_value="Guten Tag, Allianz.") as transcribe:
            self.assertIsNone(streamlit_app.apply_recording(state, b"RIFFaudio"))
            state["draft"] = "vom Nutzer geändert"
            self.assertIsNone(streamlit_app.apply_recording(state, b"RIFFaudio"))
        transcribe.assert_called_once()
        self.assertEqual(state["draft"], "vom Nutzer geändert")


if __name__ == "__main__":
    unittest.main()
