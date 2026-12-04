"""Zusammenbau des v0.3-Kerns für alle Oberflächen (Streamlit und `api_v03.py`).

Hier – und nur hier – werden Orchestrator (A), Kunden-Agent (A) und Bewertungs-Agent (B)
miteinander verbunden. Die Oberflächen bleiben dadurch dünne Clients: Sie wählen nur
Fall und Modus und rufen danach ausschließlich die Vertragsfunktionen des Orchestrators auf.
"""

from functools import partial

from customer_v03 import CustomerAgent, ExampleCustomerModel
from coach_v03 import evaluate_and_coach
from evaluation_v03 import load_knowledge
from llm_client import Blablador, Modell, OpenAIChat, blablador_model
from orchestrator_v03 import Orchestrator

# Zeitlimits je Modellaufruf. Zuerst das schnelle Hauptmodell mit kurzem
# Limit, bei Fehler das Ausweichmodell (llm_client.FallbackModel). Messung 02.12.: Kunde
# alias-fast ~1,5 s, Ausweich ≤ 18 s; Bewertungswerte vorläufig, noch nicht live gemessen.
CUSTOMER_TIMEOUT_S = 8
CUSTOMER_FALLBACK_TIMEOUT_S = 30
EVALUATION_TIMEOUT_S = 40
EVALUATION_FALLBACK_TIMEOUT_S = 90
# Groq stellt pro Aufruf genau eine Modellanfrage.
GROQ_CUSTOMER_TIMEOUT_S = 30
GROQ_EVALUATION_TIMEOUT_S = 90


def build_core(customer_model: Modell, evaluation_model: Modell, *,
               scenario_id: str | None = None) -> Orchestrator:
    """Verbindet Kunden- und Bewertungsmodell über den Orchestrator.

    Die Rubrik hängt vom Fall ab; deshalb wird je Übung ein eigener Orchestrator gebaut.
    Der Orchestrator kennt den Bewertungs-Agenten nur als `evaluator`-Funktion (Vertrag v0.3).
    """
    rubric, _ = load_knowledge(scenario_id=scenario_id)
    return Orchestrator(CustomerAgent(customer_model),
                        # Feedback-Teilprozess: Bewertungs-Agent, danach Coach-Agent (gleiches Modell).
                        evaluator=partial(evaluate_and_coach, evaluation_model=evaluation_model,
                                          coach_model=evaluation_model), rubric=rubric)


def build_provider_core(provider: type[OpenAIChat], api_key: str, *, scenario_id: str | None = None,
                        live_customer: bool = True) -> Orchestrator:
    """Bindet beide Agenten an den gewählten Anbieter.

    Mit `live_customer=False` bleiben Kundenantworten lokal (Beispielmodell); dann geht nur
    angefordertes Feedback an den Anbieter. Standard ist ein live antwortender Kunden-Agent.
    """
    customer, evaluation = provider_models(provider, api_key, live_customer=live_customer)
    return build_core(customer, evaluation, scenario_id=scenario_id)


def provider_models(provider: type[OpenAIChat], api_key: str, *, live_customer: bool = True) -> tuple[Modell, Modell]:
    """Erzeugt die Kunden- und Bewertungsadapter mit den vorhandenen Zeitlimits."""
    if provider is Blablador:
        customer = (blablador_model(api_key, primary_timeout=CUSTOMER_TIMEOUT_S,
                                    fallback_timeout=CUSTOMER_FALLBACK_TIMEOUT_S)
                    if live_customer else ExampleCustomerModel())
        evaluation = blablador_model(api_key, primary_timeout=EVALUATION_TIMEOUT_S,
                                     fallback_timeout=EVALUATION_FALLBACK_TIMEOUT_S)
    else:
        customer = provider(api_key, timeout=GROQ_CUSTOMER_TIMEOUT_S) if live_customer else ExampleCustomerModel()
        evaluation = provider(api_key, timeout=GROQ_EVALUATION_TIMEOUT_S)
    return customer, evaluation


def build_blablador_core(api_key: str, *, scenario_id: str | None = None,
                         live_customer: bool = True) -> Orchestrator:
    """Kern mit Blablador-Bewertung; Kunde wahlweise live oder lokales Beispielmodell.

    `live_customer=False` erzeugt Kundenantworten lokal und sendet erst das auf Wunsch
    angeforderte Feedback an Blablador (Modus „Gesprächskern“ in Streamlit).
    """
    return build_provider_core(Blablador, api_key, scenario_id=scenario_id, live_customer=live_customer)
