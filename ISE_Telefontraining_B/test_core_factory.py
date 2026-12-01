"""Prüft den zentralen Zusammenbau in `core_factory` ohne Netz und ohne Modellaufruf.

Absichtlich nah an der Verdrahtung (private Attribute des Orchestrators): Der Test soll
zeigen, dass Streamlit und später die API denselben Kern mit denselben Zeitlimits erhalten.
"""

import unittest

from core_factory import CUSTOMER_TIMEOUT_S, EVALUATION_TIMEOUT_S, build_blablador_core, build_core
from customer_v03 import ExampleCustomerModel
from llm_client import Blablador
from orchestrator_v03 import Orchestrator


class CoreFactoryTests(unittest.TestCase):
    def test_rubrik_passt_zum_fall(self):
        # Gleiche Profile wie in test_streamlit_core_v03.
        for scenario_id, version in (("payout_missing", "auszahlung-0.2"),
                                     ("bereavement", "trauerfall-0.2")):
            core = build_core(ExampleCustomerModel(), ExampleCustomerModel(), scenario_id=scenario_id)
            self.assertIsInstance(core, Orchestrator)
            self.assertEqual(core._rubric["version"], version)

    def test_live_kunde_und_bewertung_mit_eigenen_zeitlimits(self):
        core = build_blablador_core("test", scenario_id="payout_missing")
        customer = core._customer.model
        self.assertIsInstance(customer, Blablador)
        self.assertEqual(customer.timeout, CUSTOMER_TIMEOUT_S)
        evaluation_model = core._evaluator.keywords["model"]
        self.assertIsInstance(evaluation_model, Blablador)
        self.assertEqual(evaluation_model.timeout, EVALUATION_TIMEOUT_S)

    def test_gespraechskern_nutzt_lokales_kundenmodell(self):
        core = build_blablador_core("test", scenario_id="payout_missing", live_customer=False)
        self.assertIsInstance(core._customer.model, ExampleCustomerModel)
        self.assertIsInstance(core._evaluator.keywords["model"], Blablador)


if __name__ == "__main__":
    unittest.main()
