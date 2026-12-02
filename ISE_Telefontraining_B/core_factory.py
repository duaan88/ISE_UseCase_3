"""Zusammenbau des v0.3-Kerns für alle Oberflächen (Streamlit, später `api_v03.py`).

Hier – und nur hier – werden Orchestrator (A), Kunden-Agent (A) und Bewertungs-Agent (B)
miteinander verbunden. Die Oberflächen bleiben dadurch dünne Clients: Sie wählen nur
Fall und Modus und rufen danach ausschließlich die Vertragsfunktionen des Orchestrators auf.
"""

from functools import partial

from customer_v03 import CustomerAgent, ExampleCustomerModel
from evaluation_v03 import evaluate, load_knowledge
from llm_client import Blablador, Modell
from orchestrator_v03 import Orchestrator

# Zeitlimits je Modellaufruf: Kundenantworten sollen in einer Runde zurückkommen,
# der strukturierte Feedbackbericht darf länger dauern.
CUSTOMER_TIMEOUT_S = 30
EVALUATION_TIMEOUT_S = 90


def build_core(customer_model: Modell, evaluation_model: Modell, *,
               scenario_id: str | None = None) -> Orchestrator:
    """Verbindet Kunden- und Bewertungsmodell über den Orchestrator.

    Die Rubrik hängt vom Fall ab; deshalb wird je Übung ein eigener Orchestrator gebaut.
    Der Orchestrator kennt den Bewertungs-Agenten nur als `evaluator`-Funktion (Vertrag v0.3).
    """
    rubric, _ = load_knowledge(scenario_id=scenario_id)
    return Orchestrator(CustomerAgent(customer_model),
                        evaluator=partial(evaluate, model=evaluation_model), rubric=rubric)


def build_blablador_core(api_key: str, *, scenario_id: str | None = None,
                         live_customer: bool = True) -> Orchestrator:
    """Kern mit Blablador-Bewertung; Kunde wahlweise live oder lokales Beispielmodell.

    `live_customer=False` erzeugt Kundenantworten lokal und sendet erst das auf Wunsch
    angeforderte Feedback an Blablador (Modus „Gesprächskern“ in Streamlit).
    """
    customer = Blablador(api_key, timeout=CUSTOMER_TIMEOUT_S) if live_customer else ExampleCustomerModel()
    return build_core(customer, Blablador(api_key, timeout=EVALUATION_TIMEOUT_S), scenario_id=scenario_id)
