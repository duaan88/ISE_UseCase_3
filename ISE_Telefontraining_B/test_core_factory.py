"""Prüft den zentralen Zusammenbau in `core_factory` ohne Netz und ohne Modellaufruf.

Absichtlich nah an der Verdrahtung (private Attribute des Orchestrators): Der Test soll
zeigen, dass Streamlit und später die API denselben Kern mit denselben Zeitlimits erhalten.
"""

import os
import unittest
from unittest.mock import patch

from core_factory import (
    CUSTOMER_FALLBACK_TIMEOUT_S, CUSTOMER_TIMEOUT_S, EVALUATION_FALLBACK_TIMEOUT_S, EVALUATION_TIMEOUT_S,
    build_blablador_core, build_core,
)
from customer_v03 import ExampleCustomerModel
from llm_client import FallbackModel
from orchestrator_v03 import Orchestrator


class CoreFactoryTests(unittest.TestCase):
    """Sichert den Zusammenbau ab: Rubrik passend zum Fall, Zeitlimits je Agent, lokales Kundenmodell."""

    def setUp(self):
        # Modellwahl nur über die Standardwerte, unabhängig von der lokalen Umgebung.
        env = patch.dict("os.environ", {})
        env.start()
        self.addCleanup(env.stop)
        for name in ("BLABLADOR_MODEL", "BLABLADOR_FALLBACK_MODEL"):
            os.environ.pop(name, None)

    def test_rubrik_passt_zum_fall(self):
        # Gleiche Profile wie in test_streamlit_core_v03.
        for scenario_id, version in (("payout_missing", "auszahlung-0.2"),
                                     ("bereavement", "trauerfall-0.2")):
            core = build_core(ExampleCustomerModel(), ExampleCustomerModel(), scenario_id=scenario_id)
            self.assertIsInstance(core, Orchestrator)
            self.assertEqual(core._rubric["version"], version)

    def test_live_kunde_und_bewertung_mit_eigenen_zeitlimits(self):
        core = build_blablador_core("test", scenario_id="payout_missing")
        # Kunde und Bewertung: alias-fast mit kurzem Zeitlimit, dann Ausweichmodell.
        customer = core._customer.model
        self.assertIsInstance(customer, FallbackModel)
        self.assertEqual((customer.primary.timeout, customer.fallback.timeout), (8, 30))
        self.assertEqual((CUSTOMER_TIMEOUT_S, CUSTOMER_FALLBACK_TIMEOUT_S), (8, 30))
        evaluation_model = core._evaluator.keywords["evaluation_model"]
        self.assertIsInstance(evaluation_model, FallbackModel)
        self.assertEqual((evaluation_model.primary.timeout, evaluation_model.fallback.timeout), (40, 90))
        self.assertEqual((EVALUATION_TIMEOUT_S, EVALUATION_FALLBACK_TIMEOUT_S), (40, 90))

    def test_gespraechskern_nutzt_lokales_kundenmodell(self):
        core = build_blablador_core("test", scenario_id="payout_missing", live_customer=False)
        self.assertIsInstance(core._customer.model, ExampleCustomerModel)
        self.assertIsInstance(core._evaluator.keywords["evaluation_model"], FallbackModel)


if __name__ == "__main__":
    unittest.main()
