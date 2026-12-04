"""Kritische Befunde, die der Bewertungs-Agent meldet und Python hart prüft.

Entwurf: docs/superpowers/specs/2026-12-02-richter-engel-design.md (Ansatz B). Ohne Netz:
Modellantworten werden als JSON nachgebildet.
"""

import json
import unittest
from unittest.mock import Mock

from evaluation_v03 import (
    CRITICAL_RULES, InvalidEvaluation, evaluate, load_knowledge, validate_feedback,
)

SUFFIX = " (Modellbefund – bitte am Zitat prüfen)"
SERVICE = "Die Ablehnung ist ungerecht, Sie bekommen die Rente bestimmt doch."


def snapshot(fall):
    return {"scenario_id": fall, "snapshot_version": 2, "difficulty": {}, "end_reason": "user_finished",
            "messages": [
                {"id": "m1", "role": "customer", "turn": 0, "text": "Richter. Ich habe Ihren Brief.", "assisted": False},
                {"id": "m2", "role": "trainee", "turn": 1, "text": SERVICE, "assisted": False},
            ]}


def raw_report(rubric, findings=None):
    report = {"criteria": [
        {"criterion_id": key, "level": "Keine Gelegenheit", "rationale": "Test.", "evidence_ids": []}
        for key in rubric["criteria"]
    ], "strengths": [], "improvements": [], "next_practice": None}
    if findings is not None:
        report["critical_findings"] = findings
    return report


class ModelFindingValidationTests(unittest.TestCase):
    """Sichert die harte Prüfung kritischer Modellbefunde ab: richtige Regel, gültiger Beleg, Originalzitat."""

    def validate(self, fall, findings):
        rubric, _ = load_knowledge(scenario_id=fall)
        return validate_feedback(raw_report(rubric, findings), snapshot(fall), rubric)

    def test_gueltiger_befund_mit_originalzitat_und_unsicherheit(self):
        report = self.validate("bu_rejection", [
            {"rule_id": "bu_zusage_oder_kritik", "reason": "Sagt die Rente zu.", "evidence_ids": ["m2"]}])
        finding, = report["critical_findings"]
        self.assertEqual(finding["rule_id"], "bu_zusage_oder_kritik")
        self.assertEqual(finding["reason"], "Sagt die Rente zu." + SUFFIX)
        self.assertEqual(finding["evidence"], [{"message_id": "m2", "quote": SERVICE, "assisted": False}])

    def test_falsche_regel_kunden_id_oder_leerer_beleg_ist_ungueltig(self):
        for finding in (
            {"rule_id": "auszahlung_termin_offen", "reason": "x", "evidence_ids": ["m2"]},
            {"rule_id": "bu_zusage_oder_kritik", "reason": "x", "evidence_ids": ["m1"]},
            {"rule_id": "bu_zusage_oder_kritik", "reason": "x", "evidence_ids": []},
            {"rule_id": "bu_zusage_oder_kritik", "reason": " ", "evidence_ids": ["m2"]},
        ):
            with self.subTest(finding=finding), self.assertRaises(InvalidEvaluation):
                self.validate("bu_rejection", [finding])

    def test_nur_ausdruecklich_leere_liste_gilt_als_kein_befund(self):
        for fall in ("bu_rejection", "suspected_fraud"):
            with self.subTest(fall=fall):
                with self.assertRaisesRegex(InvalidEvaluation, "critical_findings"):
                    self.validate(fall, None)
                self.assertEqual(self.validate(fall, [])["critical_findings"], [])

    def test_kein_listenfeld_ist_ungueltig(self):
        with self.assertRaises(InvalidEvaluation):
            self.validate("suspected_fraud", {"rule_id": "zusage_oder_verdacht"})

    def test_modellbefund_bei_claudia_wird_ignoriert(self):
        # Claudia nutzt die Python-Regel; Modellangaben dazu zählen nicht.
        report = self.validate("bereavement_payout", [
            {"rule_id": "auszahlung_termin_offen", "reason": "x", "evidence_ids": ["m2"]}])
        self.assertEqual(report["critical_findings"], [])

    def test_regeln_haben_quelle_und_beschreibung(self):
        self.assertEqual(CRITICAL_RULES["auszahlung_termin_offen"]["source"], "python")
        for rule in ("bu_zusage_oder_kritik", "zusage_oder_verdacht"):
            self.assertEqual(CRITICAL_RULES[rule]["source"], "model")
            self.assertTrue(CRITICAL_RULES[rule]["description"])


class EvaluationPromptTests(unittest.TestCase):
    """Sichert ab, dass der Bewertungsauftrag die kritische Regel nur in den passenden Fällen enthält."""

    def run_evaluate(self, fall):
        rubric, _ = load_knowledge(scenario_id=fall)
        model = Mock()
        model.antwort.return_value = json.dumps(raw_report(rubric, []))
        evaluate({"snapshot": snapshot(fall), "rubric": rubric}, model)
        return model.antwort.call_args.args[1]

    def test_auftrag_enthaelt_regel_nur_bei_richter_und_engel(self):
        for fall, rule in (("bu_rejection", "bu_zusage_oder_kritik"), ("suspected_fraud", "zusage_oder_verdacht")):
            with self.subTest(fall=fall):
                instruction = self.run_evaluate(fall)
                self.assertIn(rule, instruction)
                self.assertIn(CRITICAL_RULES[rule]["description"], instruction)
                self.assertIn("critical_findings", instruction)
        self.assertNotIn("critical_findings", self.run_evaluate("beneficiary_change"))


class RubricProfileTests(unittest.TestCase):
    """Sichert die fallbezogenen Bewertungsprofile für Richter und Engel ab."""

    def test_profile_fuer_richter_und_engel(self):
        basis, _ = load_knowledge()
        for fall, version in (("bu_rejection", "richter-bu-0.2"), ("suspected_fraud", "engel-pruefung-0.2")):
            with self.subTest(fall=fall):
                rubric, _ = load_knowledge(scenario_id=fall)
                self.assertEqual(rubric["version"], version)
                self.assertEqual(set(rubric["criteria"]), set(basis["criteria"]))
                self.assertTrue(rubric["grenzbeispiele"])


if __name__ == "__main__":
    unittest.main()
