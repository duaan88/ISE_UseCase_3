"""Tests für Fallakten, Szenario-Gruppen und Stimmung (Figma-Abgleich)."""

import re
import unittest

from fastapi.testclient import TestClient

import api_v03
import fallakten_v03 as fa
from customer_v03 import CustomerAgent
from orchestrator_v03 import Orchestrator
from scenarios_v03 import DEMO_SCENARIO_IDS, SCENARIOS
from test_v03 import START, RecordingCustomer


class FallaktenTest(unittest.TestCase):
    """Sichert die Anzeigedaten ab: jede Demo-Akte passt zu ihrem Fall, Stimmungswörter bleiben begrenzt."""

    def test_jeder_demofall_hat_akte_und_genau_eine_gruppe(self):
        self.assertEqual(set(DEMO_SCENARIO_IDS), set(fa.PERSONENAKTEN))
        varianten = [scenario_id for ids in fa.SZENARIO_GRUPPEN.values() for scenario_id in ids]
        self.assertCountEqual(varianten, DEMO_SCENARIO_IDS)
        for main, ids in fa.SZENARIO_GRUPPEN.items():
            self.assertIn(main, ids)
            self.assertIn(main, fa.TRAININGSFOKUS)

    def test_akte_passt_zu_den_fakten_des_falls(self):
        # Vertragsnummern und Summen, die der Kunde im Gespräch nennen kann, stehen gleich in der Akte.
        for scenario_id in DEMO_SCENARIO_IDS:
            akte = fa.PERSONENAKTEN[scenario_id]
            fakten = " ".join(fact.text for fact in SCENARIOS[scenario_id].facts_on_request)
            for nummer in re.findall(r"\b(?:LV|HR) \d{4}-\d{4}\b", fakten):
                self.assertEqual(akte["vertrag"]["nummer"], nummer, scenario_id)
            self.assertIn(akte["kontakt"]["name"].split()[-1], SCENARIOS[scenario_id].card.persona, scenario_id)

    def test_fehlende_angaben_kennt_nur_der_kunde(self):
        akte = fa.akte_fuer_oberflaeche("bereavement_payout")
        self.assertIsNone(akte["kontakt"]["email"])
        self.assertNotIn("auf_nachfrage", akte)
        self.assertEqual(fa.eigene_stammdaten("bereavement_payout")["email"], "claudia.meier@beispiel.de")
        self.assertIsNone(fa.akte_fuer_oberflaeche("unbekannt"))

    def test_stimmung_begrenzt_und_trauerfall_eigene_woerter(self):
        self.assertEqual(fa.stimmung("bu_rejection", 9), "Wütend")
        self.assertEqual(fa.stimmung("bu_rejection", 0), "Ruhig")
        self.assertEqual(fa.stimmung("bereavement_payout", 4), "Verzweifelt")

    def test_kunden_agent_bekommt_eigene_stammdaten(self):
        model = RecordingCustomer()
        core = Orchestrator(CustomerAgent(model))
        view = core.start_session(**{**START, "scenario_id": "bereavement_payout"})
        core.submit_turn(view["session_id"], expected_version=0, request_id="t1", text="Allianz, guten Tag.")
        self.assertEqual(model.calls[-1][1]["eigene_stammdaten"]["mobil"], "+49 171 234 5678")


class StimmungInSessionViewTest(unittest.TestCase):
    """Sichert ab, dass `SessionView` die Stimmung je Runde zeigt, aber nie die Ärgerstufe selbst."""

    def test_stimmung_je_runde_ohne_aergerstufe(self):
        core = Orchestrator(CustomerAgent(RecordingCustomer()))
        view = core.start_session(**{**START, "scenario_id": "bu_rejection"})
        self.assertIsNone(view["customer_mood"])
        self.assertEqual(view["mood_history"], [])
        view = core.submit_turn(view["session_id"], expected_version=0, request_id="t1",
                                text="Allianz, guten Tag, mein Name ist Test.")
        self.assertEqual([entry["turn"] for entry in view["mood_history"]], [1])
        self.assertEqual(view["customer_mood"], view["mood_history"][-1]["mood"])
        self.assertIn(view["customer_mood"], {"Ruhig", "Gefasst", "Besorgt", "Aufgebracht", "Wütend"})


class OptionsTest(unittest.TestCase):
    """Sichert ab, dass die Optionen Gruppe, Trainingsfokus und Personenakte je Fall enthalten."""

    def test_options_liefern_gruppe_fokus_und_akte(self):
        client = TestClient(api_v03.create_app(sweep_interval=None))
        scenarios = {s["scenario_id"]: s for s in client.get("/api/v03/options").json()["scenarios"]}
        self.assertEqual(scenarios["benefit_inheritance"]["group"], "bereavement_payout")
        self.assertEqual(scenarios["bereavement_payout"]["minutes"], 10)
        self.assertIn("Trauer", scenarios["benefit_inheritance"]["focus"])
        self.assertEqual(scenarios["bereavement_payout"]["case_file"]["vertrag"]["nummer"], "LV 1004-5583")

    def test_options_liefern_kurzfokus_und_meine_allianz_angebot_der_karte(self):
        # Figma 08 „Fokus: Empathie, Deeskalation“; „Szenario-Daten“: Angebot je Karte, Varianten erben es.
        client = TestClient(api_v03.create_app(sweep_interval=None))
        scenarios = {s["scenario_id"]: s for s in client.get("/api/v03/options").json()["scenarios"]}
        self.assertEqual(scenarios["benefit_inheritance"]["focus_short"], "Empathie, Deeskalation")
        self.assertEqual(scenarios["bu_rejection"]["meine_allianz_offer"]["label"], "Meine Verträge")
        self.assertEqual(scenarios["beneficiary_children"]["meine_allianz_offer"]["label"],
                         "Vorsorge- & Nachlassplaner")
        # Auszahlung nach Todesfall startet immer mit Claudia Meier (Hauptfall), andere Karten zufällig.
        self.assertTrue(scenarios["benefit_inheritance"]["starts_with_main"])
        self.assertFalse(scenarios["bu_rejection"]["starts_with_main"])
        for card in scenarios.values():
            self.assertTrue(card["focus_short"])
            self.assertTrue(card["meine_allianz_offer"]["benefit"])


if __name__ == "__main__":
    unittest.main()
