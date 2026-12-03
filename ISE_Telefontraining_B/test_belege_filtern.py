"""Belege im Feedback: ungültige IDs aussortieren statt den Bericht zu verwerfen (A) und
erlaubte IDs im Auftrag nennen (B). Anlass: Live-Test 03.12., beneficiary_change brach in
2 von 5 Feedbacks mit MODEL_OUTPUT_INVALID ab, weil das Modell eine Kunden-ID zitierte."""

import json
import unittest
from unittest.mock import Mock

from evaluation_v03 import InvalidEvaluation, evaluate, load_knowledge, validate_feedback
from fixture_v03 import fixture_model_output, load_fixture


def ids_by_role(snapshot, role):
    return [msg["id"] for msg in snapshot["messages"] if msg["role"] == role]


class BelegeFilternTests(unittest.TestCase):
    """Sichert die Belegprüfung ab: ungültige IDs aussortieren, ohne gültigen Beleg Bericht verwerfen."""

    def setUp(self):
        self.rubric, _ = load_knowledge()
        self.snapshot = load_fixture("regular")
        self.trainee = ids_by_role(self.snapshot, "trainee")
        self.customer = ids_by_role(self.snapshot, "customer")

    def test_kunden_und_unbekannte_ids_werden_aussortiert_wenn_ein_gueltiger_beleg_bleibt(self):
        raw = fixture_model_output("regular")
        row = next(item for item in raw["criteria"] if item["evidence_ids"])
        row["evidence_ids"] = [self.customer[0], "unbekannt", self.trainee[0]]
        raw["strengths"] = [{"criterion_id": row["criterion_id"], "text": "Gut.",
                             "evidence_ids": [self.trainee[0], self.customer[0]]}]

        report = validate_feedback(raw, self.snapshot, self.rubric)

        checked = next(item for item in report["criteria"] if item["criterion_id"] == row["criterion_id"])
        self.assertEqual([e["message_id"] for e in checked["evidence"]], [self.trainee[0]])
        self.assertEqual([e["message_id"] for e in report["strengths"][0]["evidence"]], [self.trainee[0]])

    def test_ohne_gueltigen_beleg_bleibt_der_bericht_ungueltig(self):
        raw = fixture_model_output("regular")
        row = next(item for item in raw["criteria"] if item["evidence_ids"])
        row["evidence_ids"] = [self.customer[0], "unbekannt"]
        with self.assertRaises(InvalidEvaluation):
            validate_feedback(raw, self.snapshot, self.rubric)

    def test_keine_gelegenheit_mit_beleg_bleibt_ungueltig(self):
        raw = fixture_model_output("regular")
        raw["criteria"][0]["level"] = "Keine Gelegenheit"
        raw["criteria"][0]["evidence_ids"] = [self.customer[0]]
        with self.assertRaises(InvalidEvaluation):
            validate_feedback(raw, self.snapshot, self.rubric)

    def test_kritischer_befund_mit_kunden_id_und_unpassender_service_id_bleibt_ungueltig(self):
        # Review-Befund: Nach dem Aussortieren der Kunden-ID bliebe die Begrüßung als
        # Beleg für eine zugesagte BU-Rente stehen. Kritische Befunde lehnen jede ungültige ID ab.
        rubric, _ = load_knowledge(scenario_id="bu_rejection")
        snapshot = {"scenario_id": "bu_rejection", "snapshot_version": 3, "difficulty": {},
                    "end_reason": "user_finished", "messages": [
                        {"id": "m1", "role": "trainee", "turn": 1, "text": "Wie kann ich Ihnen helfen?",
                         "assisted": False},
                        {"id": "m2", "role": "customer", "turn": 1,
                         "text": "Ihr Kollege hat mir die Rente doch schon zugesagt!", "assisted": False},
                    ]}
        raw = {"criteria": [{"criterion_id": key, "level": "Keine Gelegenheit", "rationale": "Test.",
                             "evidence_ids": []} for key in rubric["criteria"]],
               "strengths": [], "improvements": [], "next_practice": None,
               "critical_findings": [{"rule_id": "bu_zusage_oder_kritik", "reason": "Rente zugesagt.",
                                      "evidence_ids": ["m2", "m1"]}]}
        with self.assertRaises(InvalidEvaluation):
            validate_feedback(raw, snapshot, rubric)

    def test_auftrag_nennt_nur_die_ids_der_servicebeitraege(self):
        model = Mock()
        model.antwort.return_value = json.dumps(fixture_model_output("regular"))
        evaluate(dict(snapshot=self.snapshot, rubric=self.rubric), model)
        instruction = model.antwort.call_args.args[1]
        self.assertIn("Erlaubte evidence_ids", instruction)
        for mid in self.trainee:
            self.assertIn(mid, instruction)
        for mid in self.customer:
            self.assertNotIn(mid, instruction)


if __name__ == "__main__":
    unittest.main()
