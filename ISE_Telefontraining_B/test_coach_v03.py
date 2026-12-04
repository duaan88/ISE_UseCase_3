"""Coach-Agent im Feedback-Ablauf, ohne Netz.

Entwurf: docs/superpowers/specs/2026-12-02-coach-agent-design.md
"""

import json
import unittest
from unittest.mock import Mock

from evaluation_v03 import CRITERION_LABELS, load_knowledge, validate_feedback
from llm_client import Modellfehler

SERVICE = "Die Bearbeitung läuft noch."


def snapshot(fall="bereavement_payout"):
    return {"scenario_id": fall, "snapshot_version": 2, "difficulty": {}, "end_reason": "user_finished",
            "messages": [
                {"id": "m1", "role": "customer", "turn": 0, "text": "Meier …", "assisted": False},
                {"id": "m2", "role": "trainee", "turn": 1, "text": SERVICE, "assisted": False},
            ]}


def report(levels, fall="bereavement_payout"):
    rubric, _ = load_knowledge(scenario_id=fall)
    raw = {"criteria": [
        {"criterion_id": key, "level": levels.get(key, "Gezeigt"), "rationale": f"Begründung {key}.",
         "evidence_ids": [] if levels.get(key) == "Keine Gelegenheit" else ["m2"]}
        for key in rubric["criteria"]
    ], "strengths": [], "improvements": [], "next_practice": None, "critical_findings": []}
    return validate_feedback(raw, snapshot(fall), rubric), rubric


def model_answer(tip="Benennen Sie die Belastung konkret.", example="Ich höre, wie sehr Sie das belastet."):
    model = Mock()
    model.antwort.return_value = json.dumps({"tip": tip, "example": example})
    return model


class ContractTests(unittest.TestCase):
    """Sichert ab, dass Vertrag und Bewertung das additive Feld `coaching` kennen."""

    def test_bewertung_hat_coaching_feld(self):
        bericht, _ = report({})
        self.assertIn("coaching", bericht)
        self.assertIsNone(bericht["coaching"])

    def test_vertrag_kennt_coaching(self):
        from contract_v03 import Coaching, Feedback
        self.assertEqual(set(Coaching.__annotations__), {"criterion_id", "tip", "example"})
        self.assertIn("coaching", Feedback.__annotations__)


class FocusTests(unittest.TestCase):
    """Sichert die Wahl des Fokuskriteriums ab: Übungsbedarf vor „Teilweise gezeigt“, sonst kein Coaching."""

    def test_uebungsbedarf_vor_teilweise(self):
        from coach_v03 import select_focus
        bericht, _ = report({"empathy": "Teilweise gezeigt", "next_step": "Übungsbedarf"})
        self.assertEqual(select_focus(bericht), "next_step")
        bericht, _ = report({"clarification": "Teilweise gezeigt"})
        self.assertEqual(select_focus(bericht), "clarification")

    def test_alles_gezeigt_kein_fokus(self):
        from coach_v03 import select_focus
        bericht, _ = report({"next_step": "Keine Gelegenheit"})
        self.assertIsNone(select_focus(bericht))


class CoachTests(unittest.TestCase):
    """Sichert den Coach-Agenten ab: Auftrag, fallbezogene Verbote und das Verwerfen ungültiger Antworten."""

    def run_coach(self, model, levels=None, fall="bereavement_payout"):
        from coach_v03 import coach
        bericht, rubric = report(levels or {"empathy": "Übungsbedarf"}, fall)
        return coach(bericht, snapshot(fall), rubric, model)

    def test_gueltige_antwort(self):
        result = self.run_coach(model_answer())
        self.assertEqual(result, {"criterion_id": "empathy", "tip": "Benennen Sie die Belastung konkret.",
                                  "example": "Ich höre, wie sehr Sie das belastet."})

    def test_auftrag_enthaelt_fokus_und_originalzitat(self):
        model = model_answer()
        self.run_coach(model)
        rolle, auftrag, daten = model.antwort.call_args.args
        self.assertEqual(rolle, "Coach")
        text = auftrag + json.dumps(daten, ensure_ascii=False)
        self.assertIn("empathy", text)
        self.assertIn(SERVICE, text)

    def test_verbot_der_modellregel_bei_engel(self):
        from evaluation_v03 import CRITICAL_RULES
        model = model_answer()
        self.run_coach(model, fall="suspected_fraud")
        self.assertIn(CRITICAL_RULES["zusage_oder_verdacht"]["description"], model.antwort.call_args.args[1])

    def test_bu_formulierungshilfe_nennt_den_grund_erst_nach_offenlegung(self):
        from coach_v03 import coach
        from scenarios_v03 import SCENARIOS, choose_scenario_variant

        variant = choose_scenario_variant("bu_rejection", focus="clarification", exclude=None)
        for scenario_id in ("bu_rejection", variant["scenario_id"]):
            with self.subTest(scenario_id=scenario_id):
                report_data, rubric = report({"clarification": "Übungsbedarf"}, scenario_id)
                report_data["criteria"][1]["rationale"] = "Die Ablehnung erfolgte wegen fehlender Nachweise."
                model = model_answer(example="Die Unterlagen sind nicht vollständig.")
                data = snapshot(scenario_id)
                example = coach(report_data, data, rubric, model)["example"]
                self.assertIn("Was steht in Ihrem Schreiben", example)
                self.assertNotIn("Rückenbehandlung", example)
                data["messages"].append({
                    "role": "customer", "text": SCENARIOS[scenario_id].card.hinweis,
                })
                result = coach(report_data, data, rubric, model)
                self.assertIn("Rückenbehandlung", result["example"])
                self.assertNotIn("Nachweise", result["example"])
                self.assertNotIn("Unterlagen", result["example"])
                model.antwort.assert_not_called()

    def test_claudia_erlaubt_rueckruf_und_verwirft_auszahlungsfrist(self):
        model = model_answer(tip="Bieten Sie einen Rückruf an.",
                             example="Ich prüfe die Zuordnung und rufe Sie morgen bis 14 Uhr zurück.")
        self.assertIsNotNone(self.run_coach(model))
        instruction = model.antwort.call_args.args[1]
        self.assertIn("Beispielformulierung auf Deutsch", instruction)
        self.assertIn("Konkrete Zeit".lower(), instruction.lower())
        self.assertIn("für den Rückruf", instruction)

        for field in ("tip", "example"):
            with self.subTest(field=field):
                unsafe = model_answer(**{field: "Nennen Sie eine konkrete Frist für die Auszahlung."})
                self.assertIsNone(self.run_coach(unsafe))
        self.assertIsNone(self.run_coach(model_answer(tip="Sie bekommen morgen eine Abschlagszahlung.")))

    def test_kein_aufruf_ohne_fokus(self):
        model = model_answer()
        self.assertIsNone(self.run_coach(model, levels={"empathy": "Gezeigt"}))
        model.antwort.assert_not_called()

    def test_ungueltige_antworten_ergeben_kein_coaching(self):
        cases = {
            "zu lang": model_answer(tip="x" * 301),
            "Beispiel zu lang": model_answer(example="y" * 251),
            "Zusage im Beispiel": model_answer(example="Das Geld ist morgen garantiert da."),
            "leer": model_answer(tip=" "),
        }
        kein_json = Mock()
        kein_json.antwort.return_value = "Kein JSON"
        feld_fehlt = Mock()
        feld_fehlt.antwort.return_value = json.dumps({"tip": "Nur Tipp."})
        modellfehler = Mock()
        modellfehler.antwort.side_effect = Modellfehler("Zeit")
        cases.update({"kein JSON": kein_json, "Feld fehlt": feld_fehlt, "Modellfehler": modellfehler})
        for name, model in cases.items():
            with self.subTest(name=name):
                self.assertIsNone(self.run_coach(model))


class PipelineTests(unittest.TestCase):
    """Sichert den Feedback-Teilprozess ab: Coaching wird ergänzt, ein Coach-Fehler macht das Feedback nicht ungültig."""

    def evaluation_input(self, levels):
        bericht, rubric = report(levels)
        raw = {"criteria": [{"criterion_id": row["criterion_id"], "level": row["level"],
                             "rationale": row["rationale"],
                             "evidence_ids": [e["message_id"] for e in row["evidence"]]}
                            for row in bericht["criteria"]],
               "strengths": [], "improvements": [], "next_practice": None}
        evaluation_model = Mock()
        evaluation_model.antwort.return_value = json.dumps(raw)
        return {"snapshot": snapshot(), "rubric": rubric}, evaluation_model

    def test_coaching_wird_ergaenzt(self):
        from coach_v03 import evaluate_and_coach
        data, evaluation_model = self.evaluation_input({"empathy": "Übungsbedarf"})
        result = evaluate_and_coach(data, evaluation_model=evaluation_model, coach_model=model_answer())
        self.assertEqual(result["coaching"]["criterion_id"], "empathy")

    def test_feedback_bleibt_gueltig_wenn_coach_scheitert(self):
        from coach_v03 import evaluate_and_coach
        data, evaluation_model = self.evaluation_input({"empathy": "Übungsbedarf"})
        broken = Mock()
        broken.antwort.side_effect = Modellfehler("Zeit")
        result = evaluate_and_coach(data, evaluation_model=evaluation_model, coach_model=broken)
        self.assertIsNone(result["coaching"])
        self.assertEqual(len(result["criteria"]), len(CRITERION_LABELS))

    def test_core_factory_nutzt_coach_pipeline(self):
        from coach_v03 import evaluate_and_coach
        from core_factory import build_core
        from customer_v03 import ExampleCustomerModel
        core = build_core(ExampleCustomerModel(), ExampleCustomerModel(), scenario_id="bereavement_payout")
        self.assertIs(core._evaluator.func, evaluate_and_coach)


if __name__ == "__main__":
    unittest.main()
