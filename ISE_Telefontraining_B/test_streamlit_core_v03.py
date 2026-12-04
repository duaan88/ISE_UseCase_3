"""Streamlit mit dem echten Orchestrator und nachgebildeten Modellantworten."""

from itertools import product
import json
from pathlib import Path
import unittest
from unittest.mock import patch

from contract_v03 import SessionError
from customer_v03 import ExampleCustomerModel
from demo_v03 import TURNS
from evaluation_v03 import CRITICAL_RULES
from llm_client import Blablador, FallbackModel, Groq, Modellfehler
from scenarios_v03 import DEMO_SCENARIO_IDS, critical_rule
from test_person_b_v03 import AppTest, button


@unittest.skipIf(AppTest is None, "requirements-streamlit.txt installieren")
class CoreIntegrationTests(unittest.TestCase):
    """Sichert Streamlit mit dem echten Kern ab: API-Key je Anbieter und beide Live-Abläufe."""

    def test_api_key_is_required_and_only_applies_to_the_selected_provider(self):
        app = AppTest.from_file(str(Path(__file__).with_name("streamlit_app.py"))).run()
        self.assertFalse(app.text_input)
        self.assertFalse(button(app, "Übung starten").disabled)

        app.radio[0].set_value("Live-Gespräch").run()
        app.text_input[0].set_value("   ").run()
        self.assertTrue(button(app, "Übung starten").disabled)
        app.text_input[0].set_value("blablador-test-key").run()
        self.assertFalse(button(app, "Übung starten").disabled)
        self.assertFalse(app.text_input)

        app.selectbox(key="model_provider").set_value("Groq").run()
        self.assertEqual(app.text_input[0].value, "")
        self.assertTrue(button(app, "Übung starten").disabled)
        app.radio[0].set_value("Gesprächskern").run()
        self.assertTrue(button(app, "Übung starten").disabled)

    def test_api_key_can_be_replaced_without_changing_the_other_provider(self):
        app = AppTest.from_file(str(Path(__file__).with_name("streamlit_app.py"))).run()
        app.radio[0].set_value("Live-Gespräch").run()
        app.text_input[0].set_value("blablador-test-key").run()
        app.selectbox(key="model_provider").set_value("Groq").run()
        app.text_input[0].set_value("groq-test-key").run()

        button(app, "API-Key ändern").click().run()
        self.assertEqual(app.text_input[0].value, "")
        self.assertTrue(button(app, "Übung starten").disabled)
        button(app, "Änderung abbrechen").click().run()
        self.assertFalse(app.text_input)
        self.assertFalse(button(app, "Übung starten").disabled)

        button(app, "API-Key ändern").click().run()
        app.text_input[0].set_value("groq-replacement").run()
        self.assertFalse(app.text_input)
        self.assertEqual(app.session_state.model_api_keys, {
            Blablador.key_env: "blablador-test-key",
            Groq.key_env: "groq-replacement",
        })

    def test_both_live_flows_with_simulated_models(self):
        profiles = {"bereavement_payout": "claudia-auszahlung-0.1",
                    "beneficiary_change": "heinrich-bezugsrecht-0.1",
                    "bu_rejection": "richter-bu-0.2", "suspected_fraud": "engel-pruefung-0.2",
                    "beneficiary_unmarried_partner": "laura-fallrubrik-0.1",
                    "beneficiary_children": "julia-fallrubrik-0.1",
                    "benefit_business_partner": "andreas-fallrubrik-0.1",
                    "benefit_bereavement_review": "sandra-fallrubrik-0.1",
                    "benefit_identification": "bernd-identifizierung-0.1",
                    "benefit_inheritance": "daniel-erbnachweis-0.1",
                    "bu_rejection_assessment": "brandt-gutachten-0.1",
                    "bu_rejection_intermediary": "vogt-vermittler-0.1",
                    "household_cookie_jar": "kruemel-hausrat-0.1"}
        for scenario, provider in product(DEMO_SCENARIO_IDS, (Blablador, Groq)):
            with self.subTest(scenario=scenario, provider=provider.provider_name):
                turns = TURNS[scenario]
                calls = []
                model_findings_required = CRITICAL_RULES.get(critical_rule(scenario), {}).get("source") == "model"
                customer_inputs = []
                attempts_before_retry = 2 if provider is Blablador else 1

                def answer(model, role, prompt, data):
                    self.assertEqual(model.api_key, "test-key")
                    calls.append(role)
                    if role == "Kunde":
                        customer_inputs.append(data)
                        if len(calls) <= attempts_before_retry:
                            raise Modellfehler("Simulierter Timeout")
                        return ExampleCustomerModel().antwort(role, prompt, data)
                    self.assertNotIn("scenario_reference", data)
                    self.assertEqual(data["rubric"]["version"], profiles[scenario])
                    trainees = [message for message in data["snapshot"]["messages"] if message["role"] == "trainee"]
                    criteria = [
                        {"criterion_id": criterion, "level": "Gezeigt", "rationale": "Beispielbeobachtung.",
                         "evidence_ids": [trainees[index]["id"]]}
                        for criterion, index in (("empathy", 0), ("clarification", 0), ("next_step", -1))
                    ] + [
                        # Rubrik 0.2: Deeskalation und Wartezeiten ohne Anlass im Testgespräch.
                        {"criterion_id": criterion, "level": "Keine Gelegenheit", "rationale": "Kein Anlass.",
                         "evidence_ids": []}
                        for criterion in ("deescalation", "waiting")
                    ]
                    report = dict(criteria=criteria, strengths=[], improvements=[], next_practice=None)
                    # Erst beide automatischen Aufrufe scheitern lassen, dann den manuellen Erfolg prüfen.
                    if model_findings_required and calls.count("Bewertung") > 2:
                        report["critical_findings"] = []
                    return json.dumps(report)

                with patch.dict("os.environ", {"BLABLADOR_MODEL": "alias-fast",
                                               "BLABLADOR_FALLBACK_MODEL": "alias-qwen38-quick"}), \
                        patch.object(provider, "antwort", autospec=True, side_effect=answer) as model_call:
                    app = AppTest.from_file(str(Path(__file__).with_name("streamlit_app.py"))).run()
                    app.radio[0].set_value("Live-Gespräch").run()
                    app.selectbox(key="model_provider").set_value(provider.provider_name).run()
                    self.assertEqual(len(app.selectbox[1].options), len(DEMO_SCENARIO_IDS))
                    app.selectbox[1].set_value(scenario).run()
                    app.text_input[0].set_value(" test-key ").run()
                    button(app, "Übung starten").click().run()
                    core = app.session_state.core
                    expected_model = FallbackModel if provider is Blablador else Groq
                    self.assertIsInstance(core._customer.model, expected_model)
                    self.assertFalse(app.text_input)
                    self.assertNotIn(f"input_{provider.key_env}", app.session_state)
                    with patch.object(core, "submit_turn", wraps=core.submit_turn) as submit:
                        for index, turn in enumerate(turns):
                            app.text_area[0].set_value(turn)
                            button(app, "Antwort senden").click().run()
                            if index == 0:
                                self.assertEqual(app.text_area[0].value, turn)
                                self.assertEqual(app.session_state.view["version"], 0)
                                self.assertEqual(model_call.call_count, attempts_before_retry)
                                if provider is Blablador:
                                    self.assertEqual([call.args[0].modellname for call in model_call.call_args_list],
                                                     ["alias-fast", "alias-qwen38-quick"])
                                button(app, "Antwort senden").click().run()
                                self.assertEqual(submit.call_args_list[0], submit.call_args_list[1])
                            self.assertFalse(app.exception)
                            if app.session_state.view["status"] == "active":
                                self.assertEqual(app.text_area[0].value, "")
                                app.run()
                                self.assertEqual(app.text_area[0].value, "")
                    view = app.session_state.view
                    second_turn_history = customer_inputs[attempts_before_retry + 1]["verlauf"]
                    self.assertIn({"role": "trainee", "text": turns[0]}, second_turn_history)
                    self.assertEqual(view["end_reason"], "agreement")
                    self.assertEqual(view["snapshot_version"], len(turns))
                    self.assertNotIn("Bewertung", calls)
                    button(app, "Feedback ansehen").click().run()
                    if model_findings_required:
                        self.assertEqual(app.session_state.view["feedback_status"], "failed")
                        self.assertIsNone(app.session_state.view["feedback"])
                        button(app, "Feedback erneut versuchen").click().run()
                    report = app.session_state.view["feedback"]
                    self.assertEqual(report["snapshot_version"], len(turns))
                    closing = next(row for row in report["criteria"] if row["criterion_id"] == "next_step")
                    self.assertEqual(closing["evidence"][0]["quote"], turns[-1])
                    self.assertEqual(calls.count("Bewertung"), 3 if model_findings_required else 1)
                    button(app, "Neue Übung").click().run()
                    with self.assertRaises(SessionError):
                        core.get_session(view["session_id"])
                    self.assertNotIn("core", app.session_state)
                    app.radio[0].set_value("Live-Gespräch").run()
                    self.assertEqual(app.selectbox(key="model_provider").value, provider.provider_name)
                    self.assertFalse(app.text_input)
                    app.selectbox[1].set_value(scenario).run()
                    button(app, "Übung starten").click().run()
                    self.assertFalse(app.exception)
                    self.assertEqual(app.text_area[0].value, "")
                    app.text_area[0].set_value("Guten Tag.")
                    button(app, "Antwort senden").click().run()
                    self.assertEqual(customer_inputs[-1]["verlauf"], [])
                    self.assertIsNone(customer_inputs[-1]["fallhinweis"])
