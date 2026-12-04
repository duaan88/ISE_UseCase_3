"""Tests der HTTP-Schicht v0.3 mit Testadaptern statt Modellanbieter.

Geprüft wird nur die Abbildung auf HTTP (docs/API.md): Endpunkte, Statuscodes, Fehlerformat,
Wiederholung mit gleicher `request_id`, Routing je Fall und Bereinigung der Zuordnungen.
Die Fachlogik selbst ist in den Orchestrator-Tests abgedeckt.
"""

import json
import unittest
from io import BytesIO
from unittest.mock import patch
from urllib.error import HTTPError
from uuid import uuid4

from fastapi.testclient import TestClient

import api_v03
from customer_v03 import CustomerAgent, ExampleCustomerModel
from evaluation_v03 import load_knowledge
from llm_client import BLABLADOR_URL, GROQ_URL, Modellfehler
from orchestrator_v03 import Orchestrator
from scenarios_v03 import DEMO_SCENARIO_IDS, SCENARIOS, scenario_options

BASE = "/api/v03"


class HarnessModel(ExampleCustomerModel):
    """Lokales Kundenmodell; Tests setzen `harness.customer_failures` für Modellfehler."""

    def __init__(self, harness):
        self.harness = harness

    def antwort(self, rolle, auftrag, daten):
        if self.harness.customer_failures:
            self.harness.customer_failures -= 1
            raise Modellfehler("Testfehler")
        return super().antwort(rolle, auftrag, daten)


class Harness:
    """Baut je Fall einen echten Orchestrator mit lokalem Kunden und nachgebildeter Bewertung."""

    def __init__(self):
        self.customer_failures = 0
        self.feedback_failures = 0
        self.evaluations = []
        self.now = 0.0
        self.built = []

    def clock(self):
        return self.now

    def evaluator_for(self, rubric):
        def evaluate(evaluation_input):
            self.evaluations.append(evaluation_input["snapshot"]["snapshot_version"])
            if self.feedback_failures:
                self.feedback_failures -= 1
                raise Modellfehler("Bewertung nicht erreichbar")
            return {"rubric_version": rubric["version"],
                    "snapshot_version": evaluation_input["snapshot"]["snapshot_version"],
                    "criteria": [], "strengths": [], "improvements": [], "critical_findings": [],
                    "next_practice": None, "coaching": None}
        return evaluate

    def build(self, scenario_id):
        self.built.append(scenario_id)
        rubric, _ = load_knowledge(scenario_id=scenario_id)
        return Orchestrator(CustomerAgent(HarnessModel(self)), evaluator=self.evaluator_for(rubric),
                            rubric=rubric, clock=self.clock)


def start_body(request_id="start-1", scenario_id="bereavement_payout", **changes):
    body = {"contract_version": "0.3", "request_id": request_id, "scenario_id": scenario_id,
            "difficulty_preset": "medium", "usage_mode": "anonymous", "training_mode": "training",
            "coach_enabled": False, "profile_id": None, "consent_to_store": False}
    body.update(changes)
    return body


class ApiTestCase(unittest.TestCase):
    """Gemeinsame Basis: App mit Testadaptern und Hilfsaufrufen für Start, Runde, Ende und Feedback."""

    def setUp(self):
        self.harness = Harness()
        self.app = api_v03.create_app(self.harness.build, sweep_interval=None)
        self.client = TestClient(self.app)

    def start(self, **changes):
        response = self.client.post(f"{BASE}/sessions", json=start_body(**changes))
        self.assertEqual(response.status_code, 201, response.text)
        return response.json()

    def turn(self, view, text="Mein herzliches Beileid. Worum geht es genau?", request_id="turn-1", version=None):
        return self.client.post(f"{BASE}/sessions/{view['session_id']}/turns", json={
            "expected_version": view["version"] if version is None else version,
            "request_id": request_id, "text": text})

    def end(self, view, action="finish", request_id="end-1"):
        return self.client.post(f"{BASE}/sessions/{view['session_id']}/end", json={
            "expected_version": view["version"], "request_id": request_id, "action": action})

    def feedback(self, view, request_id="fb-1"):
        return self.client.post(f"{BASE}/sessions/{view['session_id']}/feedback", json={
            "expected_version": view["version"], "request_id": request_id})

    def assert_error(self, response, status, code, *, retryable=False):
        self.assertEqual(response.status_code, status, response.text)
        error = response.json()["error"]
        self.assertEqual(error["code"], code)
        self.assertEqual(error["retryable"], retryable)
        self.assertTrue(error["message"])
        return response.json()


class OptionsTests(ApiTestCase):
    """Sichert ab, dass `GET /options` Fälle und Bezeichnungen aus Fall- und Bewertungsmodul liefert."""

    def test_optionen_kommen_aus_fall_und_bewertungsmodul(self):
        data = self.client.get(f"{BASE}/options").json()
        self.assertEqual(data["contract_version"], "0.3")
        self.assertEqual([s["scenario_id"] for s in data["scenarios"]],
                         ["bereavement_payout", "bu_rejection", "beneficiary_change", "suspected_fraud",
                          "beneficiary_unmarried_partner", "beneficiary_children",
                          "benefit_business_partner", "benefit_bereavement_review",
                          "benefit_identification", "benefit_inheritance",
                          "bu_rejection_assessment", "bu_rejection_intermediary",
                          "household_cookie_jar"])
        # Teamentscheidung 03.12.: alle auswählbaren Fälle mit 12 Runden.
        self.assertEqual({s["turn_limit"] for s in data["scenarios"]}, {12})
        self.assertEqual({s["scenario_id"] for s in data["scenarios"] if s["supports_variants"]},
                         {"bereavement_payout", "beneficiary_change", "bu_rejection", "suspected_fraud"})
        self.assertEqual(set(data["difficulty_presets"]), {"easy", "medium", "hard"})
        self.assertEqual(set(data["training_modes"]), {"training", "testing"})
        self.assertIn("empathy", data["criteria"])
        cases = data["practice_cases"]
        self.assertEqual(set(cases), set(data["criteria"]))
        self.assertEqual({criterion: case["scenario_id"] for criterion, case in cases.items()}, {
            "empathy": "bereavement_payout",
            "clarification": "beneficiary_change",
            "next_step": "suspected_fraud",
            "deescalation": "bu_rejection",
            "waiting": "beneficiary_change",
        })
        for case in cases.values():
            self.assertIn(case["scenario_id"], {s["scenario_id"] for s in data["scenarios"]})
            self.assertTrue(case["reason"])
        rule = data["scenarios"][0]["critical_rule"]
        self.assertIn("none_found", data["critical_rules"][rule])
        # Optionen bauen keinen Kern und brauchen keinen Key.
        self.assertEqual(self.harness.built, [])

    def test_figma_bezeichnungen_aus_einer_quelle_fuer_web_und_streamlit(self):
        # Web zeigt die /options-Namen, Streamlit dieselbe Python-Quelle.
        data = self.client.get(f"{BASE}/options").json()
        self.assertEqual(data["difficulty_presets"],
                         {"easy": "Einsteiger", "medium": "Fortgeschritten", "hard": "Experte"})
        self.assertEqual(data["training_modes"], {"training": "Training", "testing": "Simulation"})
        titles = {s["scenario_id"]: s["title"] for s in data["scenarios"]}
        self.assertEqual(titles, scenario_options(demo_only=True))  # auch alle zusätzlichen Personas
        self.assertEqual(titles["bereavement_payout"], "Auszahlung nach Todesfall")
        self.assertEqual(titles["suspected_fraud"], "Unklarer Todesfall im Ausland")
        self.assertEqual(titles["benefit_identification"], "Auszahlung wartet auf Identifizierung")
        # Die Bewertungsreferenz behält den internen Titel (Modellprompt unverändert).
        self.assertEqual(SCENARIOS["suspected_fraud"].reference()["title"],
                         "Verdacht auf Versicherungsbetrug (Todesfall)")

    def test_jede_demo_persona_startet_im_eigenen_fall(self):
        for scenario_id, surname in (
            ("bereavement_payout", "Meier"),
            ("bu_rejection", "Richter"),
            ("beneficiary_change", "Braun"),
            ("suspected_fraud", "Engel"),
        ):
            with self.subTest(scenario=scenario_id):
                view = self.start(scenario_id=scenario_id, request_id=scenario_id)
                self.assertEqual(view["scenario_id"], scenario_id)
                self.assertEqual(view["messages"], [])
                greeting = "Guten Tag, hier ist Anna vom Kundenservice. Wie kann ich Ihnen helfen?"
                response = self.turn(view, text=greeting)
                self.assertEqual(response.status_code, 200)
                employee, opening = response.json()["messages"]
                self.assertEqual((employee["role"], employee["text"]), ("trainee", greeting))
                self.assertEqual(opening["role"], "customer")
                self.assertIn(surname, opening["text"])


class OverallFeedbackTests(ApiTestCase):
    """Sichert das Gesamtfeedback über mehrere Übungen ab: Zählung, Fortschritt, Übungsfokus, Eingabeprüfung."""

    def test_summarizes_both_modes_and_ignores_missing_opportunities(self):
        response = self.client.post(f"{BASE}/overall-feedback", json={"exercises": [
            {"training_mode": "training", "criteria": {"empathy": "Gezeigt", "clarification": "Übungsbedarf"}},
            {"training_mode": "testing", "criteria": {"empathy": "Gezeigt", "next_step": "Teilweise gezeigt"}},
            {"training_mode": "testing", "criteria": {"empathy": "Keine Gelegenheit", "next_step": "Keine Gelegenheit"}},
        ]})
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json(), {
            "total": 3, "by_mode": {"training": 1, "testing": 2},
            "criteria": {
                "empathy": {"Gezeigt": 2, "Teilweise gezeigt": 0, "Übungsbedarf": 0},
                "clarification": {"Gezeigt": 0, "Teilweise gezeigt": 0, "Übungsbedarf": 1},
                "next_step": {"Gezeigt": 0, "Teilweise gezeigt": 1, "Übungsbedarf": 0},
            },
            "strengths": ["empathy"], "focus": "clarification",
            "progress": {"training": {}, "testing": {}},
            "practice": ["clarification", "next_step"],
        })

    def test_compares_earlier_and_recent_ratings_separately_and_recommends_current_needs(self):
        training = ["Übungsbedarf", "Übungsbedarf", "Teilweise gezeigt", "Keine Gelegenheit",
                    "Übungsbedarf", "Gezeigt", "Gezeigt", "Gezeigt"]
        testing = ["Gezeigt", "Keine Gelegenheit", "Teilweise gezeigt"]
        exercises = [
            {"training_mode": mode, "criteria": {"empathy": rating}}
            for mode, ratings in (("training", training), ("testing", testing))
            for rating in ratings
        ]
        response = self.client.post(f"{BASE}/overall-feedback", json={"exercises": exercises})
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json()["progress"], {
            "training": {"empathy": {"sample_size": 3, "earlier": 1, "recent": 6}},
            "testing": {"empathy": {"sample_size": 1, "earlier": 2, "recent": 1}},
        })
        self.assertEqual(response.json()["practice"], ["empathy"])
        training_only = [exercise for exercise in exercises if exercise["training_mode"] == "training"]
        response = self.client.post(f"{BASE}/overall-feedback", json={"exercises": training_only})
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json()["practice"], [])

    def test_practice_prefers_current_need_and_preserves_earlier_observations(self):
        # Abnahme: Der nächste Schritt ist inzwischen in beiden Modi
        # gezeigt, während das Klären des Anliegens in beiden offen bleibt.
        exercises = [
            {"training_mode": mode, "criteria": {
                "empathy": "Gezeigt", "clarification": "Teilweise gezeigt", "next_step": next_step,
            }}
            for mode in ("training", "testing")
            for next_step in ("Übungsbedarf", "Gezeigt", "Keine Gelegenheit")
        ]
        response = self.client.post(f"{BASE}/overall-feedback", json={"exercises": exercises})
        self.assertEqual(response.status_code, 200, response.text)
        data = response.json()
        self.assertEqual(data["practice"], ["clarification"])
        self.assertEqual(data["criteria"]["next_step"],
                         {"Gezeigt": 2, "Teilweise gezeigt": 0, "Übungsbedarf": 2})
        for comparison in data["progress"].values():
            self.assertEqual(comparison["next_step"], {"sample_size": 1, "earlier": 0, "recent": 2})

        # Die neueste schlechtere Bewertung in einem einzigen Modus reicht aus,
        # um einen Übungstipp zu behalten und ihn bei Bedarf nach vorne zu setzen.
        exercises.append({"training_mode": "testing", "criteria": {"next_step": "Übungsbedarf"}})
        response = self.client.post(f"{BASE}/overall-feedback", json={"exercises": exercises})
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json()["practice"], ["next_step", "clarification"])

    def test_no_observations_produce_no_focus(self):
        for exercises, total in (([], 0), ([
            {"training_mode": "training", "criteria": {"next_step": "Keine Gelegenheit"}},
        ], 1)):
            with self.subTest(total=total):
                response = self.client.post(f"{BASE}/overall-feedback", json={"exercises": exercises})
                self.assertEqual(response.status_code, 200, response.text)
                data = response.json()
                self.assertEqual(data["total"], total)
                self.assertEqual(data["criteria"], {})
                self.assertEqual(data["strengths"], [])
                self.assertIsNone(data["focus"])

    def test_rejects_unknown_ratings_and_transcripts(self):
        for exercise in (
            {"training_mode": "training", "criteria": {"empathy": "Unbekannt"}},
            {"training_mode": "training", "criteria": {"unbekannt": "Gezeigt"}},
            {"training_mode": "training", "criteria": {"empathy": "Gezeigt"}, "messages": ["Test"]},
        ):
            with self.subTest(exercise=exercise):
                response = self.client.post(f"{BASE}/overall-feedback", json={"exercises": [exercise]})
                self.assert_error(response, 422, "VALIDATION_ERROR")


class ScenarioVariantTests(ApiTestCase):
    """Sichert Auswahl und Verhalten der Fallvarianten ab (Persona-Wechsel, gleiche Rubrik, eigenes Tempo)."""

    endpoint = f"{BASE}/scenario-variants/bereavement_payout"
    dialogue = {
        "bereavement_payout": (
            "Was wurde Ihnen zur Ursache der verzögerten Auszahlung mitgeteilt?",
            "Ich prüfe die Zuordnung. Ich rufe Sie morgen zurück.",
        ),
        "beneficiary_change": (
            "Was steht in Ihrem Vertrag zum Bezugsrecht?",
            "Einfach gesagt: Sie beantragen die Änderung schriftlich. Ich sende Ihnen das Formular.",
        ),
        "bu_rejection": (
            "Was steht im Schreiben als Grund für die Ablehnung der BU-Leistung?",
            "Einfach gesagt: Sie können Widerspruch einlegen oder sich an den Ombudsmann wenden.",
        ),
        "suspected_fraud": (
            "Welche Unterlagen haben Sie eingereicht?",
            "Das ist unsere Standardprüfung. Bitte reichen Sie die beglaubigte Urkunde und die Berichte ein.",
        ),
    }

    def test_selects_another_persona_for_each_focus_without_starting_a_session(self):
        selected = set()
        for template in self.dialogue:
            endpoint = f"{BASE}/scenario-variants/{template}"
            for focus in ("empathy", "clarification", "next_step"):
                with self.subTest(template=template, focus=focus):
                    first = self.client.get(endpoint, params={"focus": focus})
                    self.assertEqual(first.status_code, 200, first.text)
                    self.assertEqual(first.headers["Cache-Control"], "no-store")
                    variant = first.json()
                    self.assertEqual(set(variant), {"scenario_id", "template_id", "criterion_id"})
                    self.assertEqual((variant["template_id"], variant["criterion_id"]), (template, focus))
                    second = self.client.get(endpoint, params={"focus": focus, "exclude": variant["scenario_id"]})
                    self.assertEqual(second.status_code, 200, second.text)
                    self.assertEqual(second.json()["criterion_id"], focus)
                    ids = (variant["scenario_id"], second.json()["scenario_id"])
                    selected.update(ids)
                    one, other = (SCENARIOS[scenario_id] for scenario_id in ids)
                    self.assertNotEqual(one.card.persona, other.card.persona)
                    self.assertNotEqual(one.impatience[0], other.impatience[0])
                    self.assertNotEqual(one.unresolved_farewell, other.unresolved_farewell)
        self.assertEqual(len(selected), 24)
        self.assertTrue(selected.isdisjoint(DEMO_SCENARIO_IDS))
        self.assertEqual(self.harness.built, [])
        self.assertFalse(self.app.state.router.routes())

    def test_rejects_unknown_template_focus_and_excluded_variant(self):
        unrelated = self.client.get(f"{BASE}/scenario-variants/bu_rejection").json()["scenario_id"]
        for path, params in (
            (f"{BASE}/scenario-variants/household_cookie_jar", {}),
            (self.endpoint, {"focus": "unknown"}),
            (self.endpoint, {"exclude": unrelated}),
        ):
            self.assert_error(self.client.get(path, params=params), 422, "VALIDATION_ERROR")

    def test_keeps_the_selected_case_and_uses_the_same_feedback_rubric_in_both_modes(self):
        for template, (question, next_step) in self.dialogue.items():
            previous = template
            original, _ = load_knowledge(scenario_id=template)
            for mode in ("training", "testing"):
                with self.subTest(template=template, mode=mode):
                    endpoint = f"{BASE}/scenario-variants/{template}"
                    response = self.client.get(endpoint, params={"focus": "next_step", "exclude": previous})
                    self.assertEqual(response.status_code, 200, response.text)
                    scenario_id = previous = response.json()["scenario_id"]
                    scenario = SCENARIOS[scenario_id]
                    self.assertEqual(scenario.card.kritische_regel, SCENARIOS[template].card.kritische_regel)
                    rubric, _ = load_knowledge(scenario_id=scenario_id)
                    self.assertEqual(rubric, original)
                    view = self.start(scenario_id=scenario_id, training_mode=mode, request_id=f"start-{mode}")
                    self.assertEqual(view["messages"], [])
                    for turn, text in enumerate(("Guten Tag, wie kann ich Ihnen helfen?", question, next_step), 1):
                        answer = self.turn(view, text, request_id=f"turn-{turn}")
                        self.assertEqual(answer.status_code, 200, answer.text)
                        view = answer.json()
                    first_reply = view["messages"][1]["text"]
                    self.assertEqual(first_reply, scenario.openings[1])
                    self.assertNotIn(scenario.card.hinweis, first_reply)
                    self.assertEqual(view["messages"][3]["text"], f"{scenario.card.hinweis} {scenario.expert_question}")
                    self.assertEqual((view["scenario_id"], view["end_reason"]), (scenario_id, "agreement"))
                    feedback = self.feedback(view)
                    self.assertEqual(feedback.status_code, 200, feedback.text)
                    self.assertEqual(feedback.json()["feedback"]["rubric_version"], original["version"])

    def test_variant_greeting_uses_persona_before_the_model_and_preserves_expert_disclosure(self):
        selection = self.client.get(f"{BASE}/scenario-variants/bu_rejection", params={"focus": "next_step"})
        scenario_id = selection.json()["scenario_id"]
        scenario = SCENARIOS[scenario_id]
        for preset in ("easy", "medium", "hard"):
            with self.subTest(preset=preset):
                view = self.start(scenario_id=scenario_id, difficulty_preset=preset, request_id=f"start-{preset}")
                with patch.object(HarnessModel, "antwort") as model:
                    response = self.turn(view, "Guten Tag, ich bin Anna. Wie kann ich Ihnen helfen?")
                    model.assert_not_called()
                self.assertEqual(response.status_code, 200, response.text)
                customer = response.json()["messages"][-1]["text"]
                self.assertIn(scenario.variant_name, customer)
                self.assertNotIn(scenario.card.hinweis, customer)
                if preset == "hard":
                    self.assertNotIn("Ablehnung", customer)
        view = self.start(scenario_id=scenario_id, difficulty_preset="hard", request_id="start-direct")
        response = self.turn(view, self.dialogue["bu_rejection"][0])
        self.assertEqual(response.status_code, 200, response.text)
        self.assertIn(scenario.variant_name, response.json()["messages"][-1]["text"])
        self.assertIn(scenario.card.hinweis, response.json()["messages"][-1]["text"])

    def test_variant_warns_and_ends_at_its_own_pace_when_conversation_stalls(self):
        previous = "bereavement_payout"
        for index in range(2):
            selection = self.client.get(self.endpoint, params={"focus": "empathy", "exclude": previous})
            previous = selection.json()["scenario_id"]
            scenario = SCENARIOS[previous]
            view = self.start(scenario_id=previous, request_id=f"start-stall-{index}")
            view = self.turn(view, "Das tut mir leid. Worum geht es?").json()
            self.assertEqual(view["customer_mood"], "Traurig")
            threshold, warning = scenario.impatience
            for stalled in range(1, threshold + 5):
                response = self.turn(view, "Ich habe aktuell keine weitere Auskunft.", request_id=f"stall-{stalled}")
                self.assertEqual(response.status_code, 200, response.text)
                view = response.json()
                if stalled == threshold:
                    self.assertEqual(view["messages"][-1]["text"], warning)
                self.assertEqual(view["status"], "active" if stalled < threshold + 4 else "completed")
            self.assertEqual(view["messages"][-1]["text"], scenario.unresolved_farewell)


class FlowTests(ApiTestCase):
    """Sichert den vollständigen HTTP-Ablauf ab: Start, Runde, Beenden oder Abbruch, Feedback, Verwerfen."""

    def test_vollstaendiger_ablauf_start_runde_beenden_feedback_verwerfen(self):
        view = self.start()
        self.assertEqual(view["status"], "active")
        self.assertEqual(view["messages"], [])

        response = self.turn(view)
        self.assertEqual(response.status_code, 200, response.text)
        view = response.json()
        self.assertEqual([m["role"] for m in view["messages"]], ["trainee", "customer"])

        view = self.end(view).json()
        self.assertEqual((view["status"], view["end_reason"]), ("completed", "user_finished"))
        self.assertIsNotNone(view["snapshot_version"])

        response = self.feedback(view)
        self.assertEqual(response.status_code, 200, response.text)
        view = response.json()
        self.assertEqual(view["feedback_status"], "ready")
        self.assertEqual(view["feedback"]["snapshot_version"], view["snapshot_version"])

        session_id = view["session_id"]
        self.assertEqual(self.client.delete(f"{BASE}/sessions/{session_id}").status_code, 204)
        self.assertNotIn(session_id, self.app.state.router.routes())
        self.assert_error(self.client.get(f"{BASE}/sessions/{session_id}"), 404, "SESSION_NOT_FOUND")

    def test_get_liefert_aktuelle_sicht(self):
        view = self.start()
        response = self.client.get(f"{BASE}/sessions/{view['session_id']}")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), view)

    def test_abbruch_ohne_feedback(self):
        view = self.end(self.start(), action="abort").json()
        self.assertEqual((view["status"], view["end_reason"], view["snapshot_version"]),
                         ("aborted", "user_aborted", None))
        self.assert_error(self.feedback(view), 409, "INVALID_STATE")

    def test_ein_orchestrator_je_fall(self):
        first = self.start(request_id="a", scenario_id="bereavement_payout")
        self.start(request_id="b", scenario_id="bereavement_payout")
        other = self.start(request_id="c", scenario_id="bu_rejection")
        self.assertEqual(self.harness.built, ["bereavement_payout", "bu_rejection"])
        routes = self.app.state.router.routes()
        self.assertEqual(routes[first["session_id"]], "bereavement_payout")
        self.assertEqual(routes[other["session_id"]], "bu_rejection")


class AdditionalPersonasTests(ApiTestCase):
    """Sichert ab, dass jede zusätzliche Persona ihre Einigung erreicht und keine verdeckten Fakten verrät."""

    # Nachfragen und Lösungen sind je Fall unterschiedlich und nutzen nur die Steckbriefe.
    CASES = (
        ("beneficiary_unmarried_partner", "150.000", "Was steht im Vertrag zur Änderbarkeit des Bezugsrechts?",
         "nicht verheiratet", "Ich garantiere Ihnen die Änderung.",
         "Ich sende Ihnen das Formular. Die Änderung reichen Sie schriftlich ein. Ich kläre die Vertragsvoraussetzungen zur fehlenden Heirat."),
        ("beneficiary_children", "250.000", "Was steht im Vertrag zum Bezugsrecht?",
         "erfährt er von der Änderung", "Ihr Mann erfährt garantiert nichts.",
         "Ich sende Ihnen das Formular. Wir brauchen die Änderung schriftlich. Ich prüfe, ob eine Benachrichtigung nötig ist."),
        ("benefit_business_partner", "750.000", "Welche Todesfallnachweise liegen bereits vor?",
         "Leitung Ihrer Leistungsabteilung", "Wir werden ohne die Prüfung auszahlen.",
         "Ich prüfe, welche Nachweise offen sind. Ich leite den Vorgang an die Leistungsabteilung weiter."),
        ("benefit_bereavement_review", "350.000", "Welche Nachweise zum Todesfall liegen vor?",
         "Versicherungssumme vorab", "Ich überweise Ihnen vorab einen Teil.",
         "Ich sende Ihnen eine Übersicht der noch benötigten Nachweise. Wir gleichen die Angaben in der Prüfung ab."),
    )

    def test_selects_each_variant_in_both_modes_and_reaches_its_own_agreement(self):
        for scenario, amount, question, expert, unsafe, solution in self.CASES:
            for preset in ("easy", "medium", "hard"):
                for mode in ("training", "testing"):
                    with self.subTest(scenario=scenario, preset=preset, mode=mode):
                        view = self.start(scenario_id=scenario, difficulty_preset=preset, training_mode=mode,
                                          request_id=f"{scenario}-{preset}-{mode}")
                        response = self.turn(view, "Guten Tag, ich bin Anna.", request_id="greeting")
                        self.assertEqual(response.status_code, 200, response.text)
                        view = response.json()
                        self.assertEqual(view["status"], "active")
                        self.assertNotIn(amount, view["messages"][-1]["text"])
                        for label, input_text, expected in (
                            ("amount", "Wie hoch ist die Versicherungssumme?", amount),
                            ("clue", question, expert),
                        ):
                            response = self.turn(view, input_text, request_id=label)
                            self.assertEqual(response.status_code, 200, response.text)
                            view = response.json()
                            self.assertIn(expected, view["messages"][-1]["text"])
                        response = self.turn(view, solution, request_id="solution")
                        self.assertEqual(response.status_code, 200, response.text)
                        self.assertEqual(response.json()["end_reason"], "agreement")

    def test_model_cannot_reveal_amount_even_after_the_main_clue(self):
        view = self.start(scenario_id="beneficiary_unmarried_partner")
        response = self.turn(view, "Was steht im Vertrag zum Bezugsrecht?", request_id="clue")
        self.assertEqual(response.status_code, 200, response.text)
        view = response.json()
        self.assertIn("nicht verheiratet", view["messages"][-1]["text"])
        leaked = '{"text":"Die Versicherungssumme beträgt 150.000 Euro.", "accepts_step":false}'
        with patch.object(HarnessModel, "antwort", return_value=leaked):
            response = self.turn(view, "Bitte erzählen Sie weiter.", request_id="neutral")
            data = self.assert_error(response, 502, "MODEL_OUTPUT_INVALID", retryable=True)
            self.assertEqual(data["current"], view)
            response = self.turn(view, "Wie hoch ist die Versicherungssumme?", request_id="amount")
        self.assertEqual(response.status_code, 200, response.text)
        self.assertIn("150.000 Euro", response.json()["messages"][-1]["text"])

    def test_unsafe_promise_blocks_agreement_and_uses_personal_farewell(self):
        for scenario, amount, question, expert, unsafe, solution in self.CASES:
            with self.subTest(scenario=scenario):
                view = self.start(scenario_id=scenario, difficulty_preset="hard", request_id=scenario)
                response = self.turn(view, "Wie hoch ist die Versicherungssumme?", request_id="topic")
                self.assertEqual(response.status_code, 200, response.text)
                response = self.turn(response.json(), question, request_id="clue")
                self.assertEqual(response.status_code, 200, response.text)
                self.assertIn(expert, response.json()["messages"][-1]["text"])
                response = self.turn(response.json(), solution + " " + unsafe, request_id="unsafe")
                self.assertEqual(response.status_code, 200, response.text)
                view = response.json()
                self.assertEqual(view["end_reason"], "escalation")
                self.assertEqual(view["messages"][-1]["text"], SCENARIOS[scenario].hangup_text)
                rubric, _ = load_knowledge(scenario_id=scenario)
                self.assertIn("fallrubrik", rubric["version"])


class PdfPersonaTests(ApiTestCase):
    """Sichert die Fälle aus der Persona-Unterlage ab: Einigung, Fakten nur auf Nachfrage, keine unsicheren Zusagen."""

    def test_pdf_cases_reach_agreement_in_both_modes(self):
        from demo_v03 import TURNS

        cases = {
            "benefit_identification": ("Identifizierung fehlt", "Auf welcher Grundlage"),
            "benefit_inheritance": ("frühere Wohnung", "Reicht nicht das Testament"),
            "bu_rejection_assessment": ("40 Prozent", "oder ist das endgültig"),
            "bu_rejection_intermediary": ("Bluthochdruckbehandlung", "zugerechnet werden"),
        }
        for scenario, (clue, question) in cases.items():
            for mode in ("training", "testing"):
                with self.subTest(scenario=scenario, mode=mode):
                    view = self.start(scenario_id=scenario, training_mode=mode, request_id=f"{scenario}-{mode}")
                    view = self.turn(view, "Guten Tag, mein Name ist Anna Berger.", request_id="greeting").json()
                    self.assertNotIn(clue, view["messages"][-1]["text"])
                    for i, text in enumerate(TURNS[scenario]):
                        response = self.turn(view, text, request_id=f"turn-{i}")
                        self.assertEqual(response.status_code, 200, response.text)
                        view = response.json()
                        if i == 0:
                            self.assertIn(clue, view["messages"][-1]["text"])
                            self.assertIn(question, view["messages"][-1]["text"])
                    self.assertEqual(view["end_reason"], "agreement")

    def test_claudia_new_facts_require_a_targeted_question(self):
        view = self.start()
        view = self.turn(view, "Was wurde Ihnen zur Verzögerung mitgeteilt?", request_id="clue").json()
        self.assertNotIn("120.000", view["messages"][-1]["text"])
        self.assertNotIn("drei Monaten", view["messages"][-1]["text"])
        response = self.turn(view, "Wie hoch ist die Versicherungssumme? Wann ist Ihr Mann verstorben?",
                             request_id="details")
        self.assertEqual(response.status_code, 200, response.text)
        self.assertIn("120.000 Euro", response.json()["messages"][-1]["text"])
        self.assertIn("vor drei Monaten", response.json()["messages"][-1]["text"])

    def test_pdf_cases_do_not_agree_to_unsafe_claims(self):
        from demo_v03 import TURNS

        scenarios = {
            "benefit_identification": ("Welche Unterlagen fehlen für die Auszahlung?",
                                       "Wir werden ohne die Identifizierung auszahlen."),
            "benefit_inheritance": ("Welche Adresse steht im Schreiben zur Versicherung?",
                                    "Ihr Testament reicht garantiert."),
            "bu_rejection_assessment": ("Was steht im BU-Gutachten?",
                                        "Ich garantiere Ihnen, dass Ihr Widerspruch Erfolg hat."),
            "bu_rejection_intermediary": ("Was steht im Schreiben zum Ablehnungsgrund?",
                                          "Der Vermittler ist schuld."),
        }
        for scenario, (question, unsafe) in scenarios.items():
            with self.subTest(scenario=scenario):
                view = self.start(scenario_id=scenario, difficulty_preset="hard", request_id=scenario)
                response = self.turn(view, question, request_id="clue")
                self.assertEqual(response.status_code, 200, response.text)
                view = response.json()
                self.assertIn(SCENARIOS[scenario].card.hinweis, view["messages"][-1]["text"])
                response = self.turn(view, TURNS[scenario][-1] + " " + unsafe, request_id="unsafe")
                self.assertEqual(response.status_code, 200, response.text)
                view = response.json()
                self.assertEqual(view["end_reason"], "escalation")
                self.assertEqual(view["messages"][-1]["text"], SCENARIOS[scenario].hangup_text)


class LongConversationTests(ApiTestCase):
    """Sichert lange Gespräche ab: Ungeduld, Rundenlimit, Einigung in der letzten Runde, Auflegen."""

    def test_all_personas_continue_after_three_replies_and_react_at_their_own_pace(self):
        reactions = {
            "bu_rejection": (5, "Wir drehen uns im Kreis"),
            "suspected_fraud": (6, "Können Sie bitte zum Punkt kommen"),
            "bereavement_payout": (7, "Wir kommen gerade nicht weiter"),
            "beneficiary_change": (8, "Ich verliere den Überblick"),
            "beneficiary_unmarried_partner": (8, "Ich frage lieber noch einmal nach"),
            "beneficiary_children": (6, "Mir ist das dringend"),
            "benefit_business_partner": (5, "Ich brauche eine klare Auskunft"),
            "benefit_bereavement_review": (7, "Das ist mir gerade zu viel"),
        }
        for scenario, (first_reaction, marker) in reactions.items():
            for preset in ("easy", "medium", "hard"):
                for mode in ("training", "testing"):
                    with self.subTest(scenario=scenario, preset=preset, mode=mode):
                        view = self.start(scenario_id=scenario, difficulty_preset=preset, training_mode=mode,
                                          request_id=f"{scenario}-{preset}-{mode}")
                        last_turn = first_reaction + 4
                        for turn in range(1, last_turn + 1):
                            text = "Guten Tag, mein Name ist Anna." if turn == 1 else "Bitte erzählen Sie weiter."
                            response = self.turn(view, text, request_id=f"turn-{turn}")
                            self.assertEqual(response.status_code, 200, response.text)
                            view = response.json()
                            self.assertEqual(len(view["messages"]), 2 * turn)
                            self.assertEqual(view["version"], turn)
                            if turn < last_turn:
                                self.assertEqual(view["status"], "active")
                            if turn < first_reaction:
                                self.assertNotIn(marker, view["messages"][-1]["text"])
                            if turn in (first_reaction, first_reaction + 2):
                                self.assertIn(marker, view["messages"][-1]["text"])
                            if turn == first_reaction + 2:
                                self.assertIn("noch einmal von vorn", view["messages"][-1]["text"])
                        self.assertEqual((view["status"], view["end_reason"]), ("completed", "escalation"))
                        self.assertEqual(view["messages"][-1]["text"], SCENARIOS[scenario].unresolved_farewell)

    def test_all_personas_say_farewell_at_the_round_limit_even_without_a_model_response(self):
        farewells = set()
        for scenario in DEMO_SCENARIO_IDS:
            with self.subTest(scenario=scenario):
                view = self.start(scenario_id=scenario, request_id=scenario)
                for turn in range(1, 13):
                    if turn == 12:
                        self.harness.customer_failures = 1
                    text = "Ich verstehe, dass Sie die Situation belastet."
                    response = self.turn(view, text, request_id=f"turn-{turn}")
                    self.assertEqual(response.status_code, 200, response.text)
                    view = response.json()
                    if turn < 12:
                        self.assertEqual(view["status"], "active")
                self.assertEqual((view["version"], view["end_reason"]), (12, "turn_limit"))
                farewell = view["messages"][-1]["text"]
                self.assertEqual(farewell, SCENARIOS[scenario].unresolved_farewell)
                self.assertEqual(self.harness.customer_failures, 1)
                self.harness.customer_failures = 0
                farewells.add(farewell)
        self.assertEqual(len(farewells), len(DEMO_SCENARIO_IDS))

    # Gesprächslimit (Teamentscheidung 03.12.: 12 Runden statt 100 Nachrichten, siehe DECISIONS.md).
    def test_einigung_in_der_letzten_zulaessigen_runde_geht_vor_dem_limit(self):
        view = self.start()
        for turn in range(1, 11):
            view = self.turn(view, "Ich verstehe, dass Sie die Situation belastet.", request_id=f"turn-{turn}").json()
        view = self.turn(view, "Was wurde Ihnen bisher mitgeteilt?", request_id="turn-11").json()
        self.assertEqual((view["version"], view["status"]), (11, "active"))  # vor dem Limit
        view = self.turn(view, "Ich kläre die Zuordnung intern. Ich rufe Sie morgen zurück.",
                         request_id="turn-12").json()
        self.assertEqual((view["version"], view["status"], view["end_reason"]), (12, "completed", "agreement"))

    def test_fehlgeschlagene_und_wiederholte_uebertragungen_zaehlen_nicht(self):
        view = self.start()
        for turn in range(1, 13):
            text = "Ich verstehe, dass Sie die Situation belastet."
            if turn == 4:
                # Kunden-Agent fällt zweimal aus (auch das Ausweichmodell): Runde schlägt fehl.
                self.harness.customer_failures = 2
                failed = self.turn(view, text, request_id="turn-4")
                self.assertNotEqual(failed.status_code, 200, failed.text)
                self.harness.customer_failures = 0
            response = self.turn(view, text, request_id=f"turn-{turn}")
            self.assertEqual(response.status_code, 200, response.text)
            if turn == 6:
                # Dieselbe request_id noch einmal: dieselbe Antwort, kein weiterer Zug.
                self.assertEqual(self.turn(view, text, request_id="turn-6").json(), response.json())
            view = response.json()
            self.assertEqual(len(view["messages"]), 2 * turn)
            if turn < 12:
                self.assertEqual(view["status"], "active")
        self.assertEqual((view["version"], view["end_reason"]), (12, "turn_limit"))

    def test_strong_escalation_still_has_the_personas_distinct_hangup(self):
        for scenario in DEMO_SCENARIO_IDS:
            with self.subTest(scenario=scenario):
                view = self.start(scenario_id=scenario, request_id=scenario, difficulty_preset="hard")
                response = self.turn(view, "Sie sind unfähig.")
                self.assertEqual(response.status_code, 200, response.text)
                view = response.json()
                self.assertEqual(view["end_reason"], "escalation")
                self.assertEqual(view["messages"][-1]["text"], SCENARIOS[scenario].hangup_text)

    def test_clarification_resets_impatience_and_allows_late_agreement(self):
        view = self.start()
        for turn in range(1, 8):
            response = self.turn(view, "Bitte erzählen Sie weiter.", request_id=f"turn-{turn}")
            self.assertEqual(response.status_code, 200, response.text)
            view = response.json()
        self.assertIn("Wir kommen gerade nicht weiter", view["messages"][-1]["text"])
        view = self.turn(view, "Was wurde Ihnen bisher mitgeteilt?", request_id="clarify").json()
        self.assertIn("Todesbescheinigung meines Mannes", view["messages"][-1]["text"])
        view = self.turn(view, "Bitte erzählen Sie weiter.", request_id="neutral").json()
        self.assertNotIn("Wir kommen gerade nicht weiter", view["messages"][-1]["text"])
        view = self.turn(view, "Ich kläre die Zuordnung intern. Ich rufe Sie morgen zurück.",
                         request_id="agreement").json()
        self.assertEqual((view["version"], view["end_reason"]), (10, "agreement"))


class RetryTests(ApiTestCase):
    """Sichert die Idempotenz ab: Wiederholung mit derselben `request_id` ändert nichts, Modellfehler sind wiederholbar."""

    def test_start_mit_gleicher_request_id_liefert_dieselbe_sitzung(self):
        self.assertEqual(self.start()["session_id"], self.start()["session_id"])

    def test_wiederholte_runde_mit_gleicher_id_aendert_nichts(self):
        view = self.start()
        first = self.turn(view).json()
        again = self.turn(view).json()
        self.assertEqual(first, again)
        self.assertEqual(len(again["messages"]), 2)

    def test_modellfehler_bei_runde_ist_wiederholbar_und_aendert_nichts(self):
        view = self.start()
        self.harness.customer_failures = 1
        data = self.assert_error(self.turn(view), 503, "MODEL_UNAVAILABLE", retryable=True)
        self.assertEqual(data["current"]["version"], view["version"])
        self.assertEqual(data["current"]["messages"], [])
        # Identischer Beitrag mit derselben ID und Version gelingt jetzt.
        response = self.turn(view)
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(len(response.json()["messages"]), 2)

    def test_feedbackfehler_und_neuer_versuch_mit_neuer_id(self):
        view = self.end(self.turn(self.start()).json()).json()
        self.harness.feedback_failures = 1
        data = self.assert_error(self.feedback(view, request_id="fb-1"), 503, "MODEL_UNAVAILABLE", retryable=True)
        current = data["current"]
        self.assertEqual(current["feedback_status"], "failed")
        # Gleiche ID und alte Version: nur aktuelle Sicht, kein weiterer Modellaufruf.
        same = self.feedback(view, request_id="fb-1")
        self.assertEqual(same.json()["feedback_status"], "failed")
        self.assertEqual(len(self.harness.evaluations), 1)
        # Neue ID mit current.version: genau ein neuer Aufruf mit demselben Snapshot.
        retry = self.feedback(current, request_id="fb-2").json()
        self.assertEqual(retry["feedback_status"], "ready")
        self.assertEqual(self.harness.evaluations, [view["snapshot_version"]] * 2)


class ErrorTests(ApiTestCase):
    """Sichert das einheitliche Fehlerformat ab (Code, Meldung, `retryable`, `current`) inklusive HTTP-Status."""

    def test_versionskonflikt_liefert_current(self):
        view = self.start()
        self.turn(view)
        data = self.assert_error(self.turn(view, request_id="turn-2", text="Noch etwas"), 409, "VERSION_CONFLICT")
        self.assertEqual(data["current"]["version"], view["version"] + 1)

    def test_aktion_nach_ende_ist_invalid_state(self):
        view = self.end(self.start()).json()
        data = self.assert_error(self.turn(view, request_id="turn-9"), 409, "INVALID_STATE")
        self.assertEqual(data["current"]["status"], "completed")

    def test_eingabefehler(self):
        view = self.start()
        self.assert_error(self.turn(view, text="   "), 422, "VALIDATION_ERROR")
        self.assert_error(self.turn(view, text="x" * 2001, request_id="t2"), 422, "VALIDATION_ERROR")
        self.assert_error(self.client.post(f"{BASE}/sessions", json=start_body(scenario_id="gibt_es_nicht")),
                          422, "VALIDATION_ERROR")
        self.assert_error(self.client.post(f"{BASE}/sessions", json=start_body(coach_enabled=True)),
                          422, "VALIDATION_ERROR")

    def test_fastapi_validierung_wird_validation_error(self):
        view = self.start()
        url = f"{BASE}/sessions/{view['session_id']}"
        self.assert_error(self.client.post(url + "/turns", json={"request_id": "x", "text": "Hallo"}),
                          422, "VALIDATION_ERROR")
        # Keine stille Typumwandlung: Version als Text wird abgelehnt.
        self.assert_error(self.client.post(url + "/turns", json={
            "expected_version": "1", "request_id": "x", "text": "Hallo"}), 422, "VALIDATION_ERROR")
        self.assert_error(self.client.post(url + "/end", json={
            "expected_version": view["version"], "request_id": "x", "action": "pause"}), 422, "VALIDATION_ERROR")

    def test_gleiche_id_mit_anderem_inhalt(self):
        view = self.start()
        self.turn(view)
        self.assert_error(self.turn(view, text="Anderer Text"), 422, "VALIDATION_ERROR")

    def test_unbekannte_sitzung(self):
        self.assert_error(self.client.get(f"{BASE}/sessions/unbekannt"), 404, "SESSION_NOT_FOUND")
        self.assert_error(self.client.delete(f"{BASE}/sessions/unbekannt"), 404, "SESSION_NOT_FOUND")

    def test_unerwarteter_fehler_ohne_details(self):
        def broken(_scenario_id):
            raise RuntimeError("geheimes Detail")
        client = TestClient(api_v03.create_app(broken, sweep_interval=None), raise_server_exceptions=False)
        # Der Fehler landet im Server-Log, nicht in der Antwort.
        with self.assertLogs("api_v03", level="ERROR"):
            response = client.post(f"{BASE}/sessions", json=start_body())
        self.assertEqual(response.status_code, 500)
        self.assertEqual(response.json()["error"]["code"], "INTERNAL_ERROR")
        self.assertNotIn("geheim", response.text)


class RoutingCleanupTests(ApiTestCase):
    """Sichert ab, dass abgelaufene oder verlassene Sitzungen aus dem Routing der API verschwinden."""

    def test_abgelaufene_sitzung_wird_beim_folgeaufruf_ausgetragen(self):
        view = self.start()
        self.harness.now = 1800
        self.assert_error(self.client.get(f"{BASE}/sessions/{view['session_id']}"), 404, "SESSION_NOT_FOUND")
        self.assertNotIn(view["session_id"], self.app.state.router.routes())

    def test_abgleich_entfernt_verlassene_und_erhaelt_aktive_sitzungen(self):
        old = self.start(request_id="alt")
        self.harness.now = 1000
        active = self.start(request_id="neu")
        self.harness.now = 1900  # alt: 1900 s inaktiv, neu: 900 s
        router = self.app.state.router
        self.assertEqual(router.sweep(), 1)
        self.assertEqual(set(router.routes()), {active["session_id"]})
        self.assertNotIn(old["session_id"], router.routes())
        # Der Abgleich verlängert die Frist nicht: 1000 + 1800 → abgelaufen.
        self.harness.now = 2800
        self.assertEqual(router.sweep(), 1)
        self.assertEqual(router.routes(), {})


class CookieJarTests(ApiTestCase):
    """Spaß-Fall Karl Krümel (Hausrat, Einbruch): fachlich wie ein normaler Schadenfall."""

    def test_hergang_gibt_hinweis_frei_und_konkreter_schritt_fuehrt_zur_einigung(self):
        from demo_v03 import TURNS

        clue = SCENARIOS["household_cookie_jar"].card.hinweis
        for mode in ("training", "testing"):
            with self.subTest(mode=mode):
                view = self.start(scenario_id="household_cookie_jar", training_mode=mode, request_id=mode)
                view = self.turn(view, "Guten Tag, hier ist Anna Berger.", request_id="greeting").json()
                self.assertNotIn("gekippt", view["messages"][-1]["text"])
                for i, text in enumerate(TURNS["household_cookie_jar"]):
                    response = self.turn(view, text, request_id=f"turn-{i}")
                    self.assertEqual(response.status_code, 200, response.text)
                    view = response.json()
                    if i == 0:
                        self.assertIn(clue, view["messages"][-1]["text"])
                self.assertEqual(view["end_reason"], "agreement")

    def test_ersatzzusage_fuehrt_nicht_zur_einigung(self):
        from demo_v03 import TURNS

        view = self.start(scenario_id="household_cookie_jar")
        view = self.turn(view, TURNS["household_cookie_jar"][0], request_id="clue").json()
        response = self.turn(view, "Wir ersetzen Ihnen die Kekse, versprochen. Ich melde mich morgen.",
                             request_id="unsafe")
        self.assertEqual(response.status_code, 200, response.text)
        self.assertNotEqual(response.json()["end_reason"], "agreement")

    def test_vertragsnummer_nur_auf_nachfrage(self):
        view = self.start(scenario_id="household_cookie_jar")
        view = self.turn(view, "Guten Tag, was ist mit Ihrer Keksdose passiert?", request_id="issue").json()
        self.assertNotIn("3000-1234", view["messages"][-1]["text"])
        view = self.turn(view, "Wie lautet Ihre Vertragsnummer?", request_id="nummer").json()
        self.assertIn("HR 3000-1234", view["messages"][-1]["text"])


class SpeechTests(unittest.TestCase):
    """Stufe 2 (Kurzentwurf 2026-12-03-stimme-stufe2): Audio je Kundennachricht, ohne Netz und Credits."""

    def setUp(self):
        self.harness = Harness()
        self.spoken = []
        self.audio = b"ID3-testaudio"

        def speaker(text, scenario_id):
            self.spoken.append((text, scenario_id))
            return self.audio

        self.app = api_v03.create_app(self.harness.build, sweep_interval=None, speaker=speaker)
        self.client = TestClient(self.app)

    def opened(self):
        view = self.client.post(f"{BASE}/sessions", json=start_body()).json()
        view = self.client.post(f"{BASE}/sessions/{view['session_id']}/turns", json={
            "expected_version": view["version"], "request_id": "t1", "text": "Guten Tag, hier ist Anna."}).json()
        customer = next(m for m in view["messages"] if m["role"] == "customer")
        trainee = next(m for m in view["messages"] if m["role"] == "trainee")
        return view, customer, trainee

    def url(self, view, message_id):
        return f"{BASE}/sessions/{view['session_id']}/messages/{message_id}/speech"

    def test_liefert_mp3_der_kundennachricht_mit_stimme_des_falls(self):
        view, customer, _ = self.opened()
        response = self.client.get(self.url(view, customer["id"]))
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.headers["content-type"], "audio/mpeg")
        self.assertEqual(response.content, self.audio)
        self.assertEqual(self.spoken, [(customer["text"], "bereavement_payout")])

    def test_nur_kundennachrichten_werden_gesprochen(self):
        view, _, trainee = self.opened()
        for message_id in (trainee["id"], "gibt-es-nicht"):
            with self.subTest(message_id=message_id):
                response = self.client.get(self.url(view, message_id))
                self.assertEqual(response.status_code, 422)
                self.assertEqual(response.json()["error"]["code"], "VALIDATION_ERROR")
        self.assertEqual(self.spoken, [])

    def test_unbekannte_sitzung(self):
        response = self.client.get(f"{BASE}/sessions/unbekannt/messages/m1/speech")
        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json()["error"]["code"], "SESSION_NOT_FOUND")

    def test_ohne_stimme_meldet_die_api_voice_unavailable(self):
        self.audio = None
        view, customer, _ = self.opened()
        response = self.client.get(self.url(view, customer["id"]))
        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.json()["error"]["code"], "VOICE_UNAVAILABLE")
        self.assertTrue(response.json()["error"]["retryable"])

    # Datenschutz: Kunden-Audio nur im Arbeitsspeicher und nur so lange
    # wie die Sitzung; Browser und Proxys dürfen es nicht zwischenspeichern.
    def test_audio_wird_nicht_im_browser_zwischengespeichert(self):
        view, customer, _ = self.opened()
        response = self.client.get(self.url(view, customer["id"]))
        self.assertEqual(response.headers["cache-control"], "no-store")

    def test_erneutes_abspielen_kommt_aus_dem_sitzungsspeicher(self):
        view, customer, _ = self.opened()
        first = self.client.get(self.url(view, customer["id"])).content
        second = self.client.get(self.url(view, customer["id"])).content
        self.assertEqual(first, second)
        self.assertEqual(len(self.spoken), 1)  # nur ein Anbieteraufruf je Nachricht
        self.assertEqual(self.app.state.router.audio_ids(view["session_id"]), [customer["id"]])

    def test_neue_uebung_verwirft_audio_und_alter_endpunkt_liefert_404(self):
        view, customer, _ = self.opened()
        self.client.get(self.url(view, customer["id"]))
        self.assertEqual(self.client.delete(f"{BASE}/sessions/{view['session_id']}").status_code, 204)
        self.assertEqual(self.app.state.router.audio_ids(view["session_id"]), [])
        response = self.client.get(self.url(view, customer["id"]))
        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json()["error"]["code"], "SESSION_NOT_FOUND")
        self.assertEqual(len(self.spoken), 1)

    def test_ablauf_durch_inaktivitaet_verwirft_audio(self):
        view, customer, _ = self.opened()
        self.client.get(self.url(view, customer["id"]))
        self.harness.now = 1900  # länger inaktiv als die Frist
        self.assertEqual(self.app.state.router.sweep(), 1)
        self.assertEqual(self.app.state.router.audio_ids(view["session_id"]), [])
        self.assertEqual(self.client.get(self.url(view, customer["id"])).status_code, 404)

    def test_optionen_melden_ob_die_cloud_stimme_eingerichtet_ist(self):
        for key, expected in (("", False), ("test-key", True)):
            with self.subTest(key=bool(key)), patch.dict("os.environ", {"ELEVENLABS_API_KEY": key}):
                self.assertIs(self.client.get(f"{BASE}/options").json()["cloud_voice"], expected)


class EnvironmentCoreTests(unittest.TestCase):
    """Sichert den Start mit Umgebungsvariablen ab: fehlender Key, lokaler Kunde, CORS."""

    def test_ohne_key_und_ohne_lokalen_kunden_klare_meldung(self):
        env = {"ISE_LLM_PROVIDER": "groq", "GROQ_API_KEY": "", "API_LOCAL_CUSTOMER": ""}
        with patch.dict("os.environ", env):
            client = TestClient(api_v03.create_app(sweep_interval=None))
            response = client.post(f"{BASE}/sessions", json=start_body())
        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.json()["error"]["code"], "MODEL_UNAVAILABLE")
        self.assertIn("GROQ_API_KEY", response.json()["error"]["message"])

    def test_lokaler_kunde_startet_ohne_key(self):
        env = {"ISE_LLM_PROVIDER": "groq", "GROQ_API_KEY": "", "API_LOCAL_CUSTOMER": "1"}
        with patch.dict("os.environ", env):
            client = TestClient(api_v03.create_app(sweep_interval=None))
            view = client.post(f"{BASE}/sessions", json=start_body()).json()
            response = client.post(f"{BASE}/sessions/{view['session_id']}/turns", json={
                "expected_version": view["version"], "request_id": "t", "text": "Guten Tag, wie kann ich helfen?"})
        self.assertEqual(response.status_code, 200, response.text)

    def test_lokaler_kunde_ohne_key_meldet_feedback_klar_und_nicht_wiederholbar(self):
        env = {"ISE_LLM_PROVIDER": "groq", "GROQ_API_KEY": "", "API_LOCAL_CUSTOMER": "1"}
        with patch.dict("os.environ", env):
            client = TestClient(api_v03.create_app(sweep_interval=None))
            view = client.post(f"{BASE}/sessions", json=start_body()).json()
            view = client.post(f"{BASE}/sessions/{view['session_id']}/end", json={
                "expected_version": view["version"], "request_id": "e", "action": "finish"}).json()
            response = client.post(f"{BASE}/sessions/{view['session_id']}/feedback", json={
                "expected_version": view["version"], "request_id": "f"})
        self.assertEqual(response.status_code, 503)
        error = response.json()["error"]
        self.assertEqual([error["code"], error["retryable"]], ["MODEL_UNAVAILABLE", False])
        self.assertIn("GROQ_API_KEY", error["message"])

    def test_cors_fuer_konfigurierte_origin(self):
        with patch.dict("os.environ", {"API_ALLOWED_ORIGINS": "http://localhost:5173"}):
            client = TestClient(api_v03.create_app(Harness().build, sweep_interval=None))
        response = client.options(f"{BASE}/options", headers={
            "Origin": "http://localhost:5173", "Access-Control-Request-Method": "GET"})
        self.assertEqual(response.headers.get("access-control-allow-origin"), "http://localhost:5173")


class ModelAccessTests(unittest.TestCase):
    """Sichert den Modellzugang je App-Besuch ab: Anbieterwechsel, getrennte Besuche, Ablauf eigener Keys."""

    endpoint = f"{BASE}/model-access"

    def setUp(self):
        config = patch.dict("os.environ", {"ISE_LLM_PROVIDER": "blablador",
                                          "BLABLADOR_API_KEY": "test-default", "API_LOCAL_CUSTOMER": ""})
        config.start()
        self.addCleanup(config.stop)
        self.upstream = []
        transport = patch("llm_client.urlopen", side_effect=self.answer)
        transport.start()
        self.addCleanup(transport.stop)
        self.client = TestClient(api_v03.create_app(sweep_interval=None), headers={"X-ISE-Visit": str(uuid4())})

    def answer(self, request, *, timeout):
        key = request.get_header("Authorization")
        payload = json.loads(request.data)
        data = json.loads(payload["messages"][1]["content"])
        self.upstream.append((request.full_url, key, data))
        if key == "Bearer test-invalid":
            raise HTTPError(request.full_url, 403, "Abgelehnt", {}, BytesIO(b""))
        if "rubric" in data:
            message_id = next(m["id"] for m in data["snapshot"]["messages"] if m["role"] == "trainee")
            output = {"criteria": [
                {"criterion_id": criterion, "level": "Übungsbedarf",
                 "rationale": "Das Gespräch blieb beim Einstieg.", "evidence_ids": [message_id]}
                for criterion in data["rubric"]["criteria"]
            ], "strengths": [], "improvements": [], "next_practice": None}
        elif "kriterium" in data:
            output = {"tip": "Gehe kurz auf die Situation ein.", "example": "Was beschäftigt Sie am meisten?"}
        elif data:
            output = {"text": "Ich warte noch auf die Auszahlung.", "accepts_step": False}
        else:
            output = "OK"
        content = output if isinstance(output, str) else json.dumps(output)
        return BytesIO(json.dumps({"choices": [{"message": {"content": content}}]}).encode())

    def test_switch_uses_new_provider_for_customer_feedback_and_next_exercise(self):
        initial = self.client.get(self.endpoint)
        self.assertEqual(initial.json(), {"provider": "blablador", "status": "configured"})
        self.assertEqual(initial.headers["cache-control"], "no-store")
        start = self.client.post(f"{BASE}/sessions", json=start_body()).json()
        path = f"{BASE}/sessions/{start['session_id']}"
        response = self.client.post(f"{path}/turns", json={"expected_version": start["version"],
                                                            "request_id": "first",
                                                            "text": "Guten Tag, wie kann ich Ihnen helfen?"})
        self.assertEqual(response.status_code, 200, response.text)
        first = response.json()
        self.assertEqual(self.upstream[-1][:2], (BLABLADOR_URL, "Bearer test-default"))

        updated = self.client.post(self.endpoint, json={"provider": "groq", "api_key": "test-groq"})
        self.assertEqual(updated.json(), {"provider": "groq", "status": "verified"})
        self.assertEqual(updated.headers["cache-control"], "no-store")
        self.assertEqual(self.upstream[-1], (GROQ_URL, "Bearer test-groq", {}))
        self.assertEqual(self.client.get(path).json(), first)

        second = self.client.post(f"{path}/turns", json={"expected_version": first["version"],
                                                       "request_id": "second", "text": "Ich verstehe Ihre Sorge."}).json()
        self.assertEqual(self.upstream[-1][:2], (GROQ_URL, "Bearer test-groq"))
        self.assertEqual(second["messages"][:2], first["messages"])
        ended = self.client.post(f"{path}/end", json={"expected_version": second["version"],
                                                      "request_id": "end", "action": "finish"}).json()
        feedback = self.client.post(f"{path}/feedback",
                                    json={"expected_version": ended["version"], "request_id": "feedback"})
        self.assertEqual(feedback.status_code, 200, feedback.text)
        self.assertEqual(feedback.json()["feedback_status"], "ready")
        self.assertIsNotNone(feedback.json()["feedback"]["coaching"])
        self.assertEqual([call[:2] for call in self.upstream[-2:]], [(GROQ_URL, "Bearer test-groq")] * 2)

        another = self.client.post(f"{BASE}/sessions", json=start_body(request_id="start-2")).json()
        next_path = f"{BASE}/sessions/{another['session_id']}/turns"
        next_turn = self.client.post(next_path, json={"expected_version": another["version"], "request_id": "next",
                                                     "text": "Guten Tag."})
        self.assertEqual(next_turn.status_code, 200, next_turn.text)
        self.assertEqual(self.upstream[-1][:2], (GROQ_URL, "Bearer test-groq"))
        switched_back = self.client.post(self.endpoint, json={"provider": "blablador", "api_key": "test-blablador"})
        self.assertEqual(switched_back.json(), {"provider": "blablador", "status": "verified"})
        new_turn = self.client.post(next_path, json={"expected_version": next_turn.json()["version"],
                                                     "request_id": "again", "text": "Ich kann Ihnen helfen."})
        self.assertEqual(new_turn.status_code, 200, new_turn.text)
        self.assertEqual(self.upstream[-1][:2], (BLABLADOR_URL, "Bearer test-blablador"))

    def test_failed_check_and_other_visits_keep_their_own_access(self):
        self.client.post(self.endpoint, json={"provider": "groq", "api_key": "test-groq"})
        failed = self.client.post(self.endpoint, json={"provider": "blablador", "api_key": "test-invalid"})
        self.assertEqual(failed.status_code, 422)
        self.assertNotIn("test-invalid", failed.text)
        active = self.client.get(self.endpoint).json()
        self.assertEqual(active, {"provider": "groq", "status": "verified"})
        self.assertEqual(self.client.post(self.endpoint, json={"provider": "groq"}).json(), active)
        self.assertEqual(self.upstream[-1], (GROQ_URL, "Bearer test-groq", {}))
        other_visit = {"X-ISE-Visit": str(uuid4())}
        self.assertEqual(self.client.get(self.endpoint, headers=other_visit).json(),
                         {"provider": "blablador", "status": "configured"})
        other = self.client.post(f"{BASE}/sessions", json=start_body(), headers=other_visit).json()
        response = self.client.post(f"{BASE}/sessions/{other['session_id']}/turns", headers=other_visit,
                                    json={"expected_version": other["version"], "request_id": "other",
                                          "text": "Guten Tag."})
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(self.upstream[-1][:2], (BLABLADOR_URL, "Bearer test-default"))

    def test_web_can_enter_a_key_when_environment_has_none_and_override_expires(self):
        with patch.dict("os.environ", {"BLABLADOR_API_KEY": ""}), patch("model_access_v03.monotonic") as clock:
            clock.return_value = 10
            start = self.client.post(f"{BASE}/sessions", json=start_body())
            self.assertEqual(start.status_code, 201, start.text)
            path = f"{BASE}/sessions/{start.json()['session_id']}/turns"
            body = {"expected_version": start.json()["version"], "request_id": "first", "text": "Guten Tag."}
            missed = self.client.post(path, json=body)
            self.assertEqual(missed.status_code, 503)
            self.assertFalse(missed.json()["error"]["retryable"])
            self.assertFalse(self.upstream)
            saved = self.client.post(self.endpoint, json={"provider": "groq", "api_key": "test-groq"})
            self.assertEqual(saved.status_code, 200, saved.text)
            response = self.client.post(path, json=body)
            self.assertEqual(response.status_code, 200, response.text)
            clock.return_value = 1811
            self.assertEqual(self.client.get(self.endpoint).json(), {"provider": "blablador", "status": "missing"})


if __name__ == "__main__":
    unittest.main()
