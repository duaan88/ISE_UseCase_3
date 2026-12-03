"""Tests der HTTP-Schicht v0.3 mit Testadaptern statt Modellanbieter (Autor: Lucas (A)).

Geprüft wird nur die Abbildung auf HTTP (docs/API.md): Endpunkte, Statuscodes, Fehlerformat,
Wiederholung mit gleicher `request_id`, Routing je Fall und Bereinigung der Zuordnungen.
Die Fachlogik selbst ist in den Orchestrator-Tests abgedeckt.
"""

import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

import api_v03
from customer_v03 import CustomerAgent, ExampleCustomerModel
from evaluation_v03 import load_knowledge
from llm_client import Modellfehler
from orchestrator_v03 import Orchestrator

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
    def test_optionen_kommen_aus_fall_und_bewertungsmodul(self):
        data = self.client.get(f"{BASE}/options").json()
        self.assertEqual(data["contract_version"], "0.3")
        self.assertEqual([s["scenario_id"] for s in data["scenarios"]],
                         ["bereavement_payout", "bu_rejection", "beneficiary_change", "suspected_fraud"])
        self.assertEqual(set(data["difficulty_presets"]), {"easy", "medium", "hard"})
        self.assertEqual(set(data["training_modes"]), {"training", "testing"})
        self.assertIn("empathy", data["criteria"])
        rule = data["scenarios"][0]["critical_rule"]
        self.assertIn("none_found", data["critical_rules"][rule])
        # Optionen bauen keinen Kern und brauchen keinen Key.
        self.assertEqual(self.harness.built, [])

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
        # Lucas' Abnahme: Der nächste Schritt ist inzwischen in beiden Modi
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


class FlowTests(ApiTestCase):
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


class RetryTests(ApiTestCase):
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


class EnvironmentCoreTests(unittest.TestCase):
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


if __name__ == "__main__":
    unittest.main()
