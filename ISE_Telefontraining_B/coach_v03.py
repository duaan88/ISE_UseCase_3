"""Coach-Agent: Übungstipp und Beispielformulierung nach der Bewertung.

Entwurf: docs/superpowers/specs/2026-12-02-coach-agent-design.md

Ablauf im Feedback-Teilprozess: Bewertungs-Agent → Python wählt das Fokuskriterium → Coach-Agent
→ Python prüft die Antwort hart. Der Coach ist eine Ergänzung: Scheitert er, bleibt das Feedback
gültig, nur ohne `coaching`. Das Coach-Modell sieht nur Bewertung, Rubrik und Servicebeiträge.
Bei der BU-Ablehnung liefert Python ein fallgeprüftes Beispiel anhand des bestätigten Verlaufs.
"""

import json
import logging
import re

from contract_v03 import Coaching, Feedback
from evaluation_v03 import CLAUDIA_CALLBACK_GUIDANCE, CRITICAL_RULES, evaluate, recommends_payout_deadline
from llm_client import Modell
from pruefregeln import zusage_beleg
from scenarios_v03 import SCENARIOS, critical_rule, scenario_template_id

# Höchstlängen in Zeichen; längere Antworten werden verworfen statt gekürzt.
TIP_MAX = 300
EXAMPLE_MAX = 250
# Reihenfolge der Dringlichkeit: erst Übungsbedarf, dann teilweise gezeigt.
FOCUS_LEVELS = ("Übungsbedarf", "Teilweise gezeigt")

INSTRUCTION = """Du bist Coach für Servicekräfte in einem fiktiven deutschen Kundenservice-Training.
Gib zu genau dem genannten Kriterium einen kurzen, konkreten Übungstipp und eine
Beispielformulierung, die die Servicekraft im selben Gespräch hätte sagen können.
Stütze dich nur auf Bewertung, Rubrik und die zitierten Servicebeiträge. Erfinde keine Fakten,
Termine, Beträge oder Zusagen. Bewerte keine Persönlichkeit.
Schreibe den Übungstipp und die Beispielformulierung auf Deutsch.
Gib ausschließlich JSON aus: {"tip": "<höchstens zwei Sätze>", "example": "<ein bis zwei Sätze wörtliche Rede>"}"""

_log = logging.getLogger(__name__)


def select_focus(report: Feedback) -> str | None:
    """Erstes Kriterium mit Übungsbedarf, sonst mit „Teilweise gezeigt“; sonst kein Coaching."""
    for level in FOCUS_LEVELS:
        for row in report["criteria"]:
            if row["level"] == level:
                return row["criterion_id"]
    return None


def _bu_rejection_coaching(focus: str, snapshot: dict) -> Coaching | None:
    """Feste, fallgeprüfte Formulierungshilfe für die BU-Ablehnung (ohne Modellaufruf)."""
    # Erst die offengelegte Kundenäußerung gibt den Grund für die Formulierungshilfe frei.
    clue = SCENARIOS[snapshot["scenario_id"]].card.hinweis
    reason_known = any(msg["role"] == "customer" and clue in msg["text"] for msg in snapshot["messages"])
    if focus == "empathy":
        tip = "Gib Raum für die geschilderte Sicht und gehe respektvoll auf die geäußerte Belastung ein."
        example = "Ich möchte verstehen, was Sie an der Entscheidung besonders beschäftigt. Lassen Sie uns das gemeinsam anschauen."
    elif focus == "clarification":
        tip = "Kläre, welcher Grund im Schreiben steht, und gib ihn in einfachen Worten wieder."
        example = ("Im Schreiben steht, dass eine frühere Rückenbehandlung im Antrag nicht angegeben wurde. "
                   "Welcher Punkt daran ist für Sie noch offen?" if reason_known else
                   "Was steht in Ihrem Schreiben als Grund für die Ablehnung? Dann können wir das gemeinsam einordnen.")
    elif focus == "next_step":
        tip = "Nenne den Widerspruch und den unabhängigen Ombudsmann als Möglichkeiten. Lass den Ausgang offen."
        example = ("Sie können Widerspruch einlegen oder sich an den unabhängigen Ombudsmann wenden. "
                   "Welchen Weg möchten Sie zuerst besprechen?" if reason_known else
                   "Lassen Sie uns zuerst den Grund im Schreiben klären. Dann kann ich Ihnen die möglichen nächsten Schritte erklären.")
    else:
        return None
    return {"criterion_id": focus, "tip": tip, "example": example}


def coach(report: Feedback, snapshot: dict, rubric: dict, model: Modell) -> Coaching | None:
    """Fragt den Coach-Agenten und liefert nur eine geprüfte Antwort, sonst None.

    Fehler des Coach-Modells führen nie zu einem Fehler im Feedback: Der Bericht bleibt
    gültig und erscheint dann ohne `coaching`.
    """
    focus = select_focus(report)
    if focus is None:
        return None
    scenario_id = snapshot["scenario_id"]
    template = scenario_template_id(scenario_id)
    if template == "bu_rejection":
        return _bu_rejection_coaching(focus, snapshot)
    row = next(r for r in report["criteria"] if r["criterion_id"] == focus)
    instruction = INSTRUCTION
    payout = template == "bereavement_payout"
    if payout:
        instruction += CLAUDIA_CALLBACK_GUIDANCE
    rule = CRITICAL_RULES.get(critical_rule(scenario_id) or "", {})
    if rule.get("source") == "model":
        # Was im Fall ein kritischer Befund wäre, darf auch das Beispiel nicht enthalten.
        instruction += f"\nDie Beispielformulierung darf Folgendes nicht tun: {rule['description']}"
    data = {
        "kriterium": focus,
        "rubrik": rubric["criteria"][focus],
        "stufe": row["level"],
        "begruendung": row["rationale"],
        "zitate": [item["quote"] for item in row["evidence"]],
        "gespraechsausgang": snapshot.get("end_reason"),
    }
    try:
        answer = json.loads(_strip_fence(model.antwort("Coach", instruction, data)))
        tip, example = answer["tip"].strip(), answer["example"].strip()
    except Exception as exc:  # Modellfehler, kein JSON, fehlende Felder: Feedback ohne Coaching.
        _log.warning("Coach ohne Ergebnis: %s", type(exc).__name__)
        return None
    if not tip or not example or len(tip) > TIP_MAX or len(example) > EXAMPLE_MAX or zusage_beleg(example):
        _log.warning("Coach-Antwort verworfen (Länge oder Zusage).")
        return None
    # Dieselbe Zeitvorgabe wie in der Bewertung gilt für beide Coaching-Textfelder.
    if payout and (
        zusage_beleg(tip) or any(recommends_payout_deadline(text) for text in (tip, example))
    ):
        _log.warning("Coach-Antwort zur Auszahlung verworfen (Auszahlungsfrist oder Zusage).")
        return None
    return {"criterion_id": focus, "tip": tip, "example": example}


def evaluate_and_coach(evaluation_input: dict, *, evaluation_model: Modell, coach_model: Modell) -> Feedback:
    """Evaluator für den Orchestrator: unveränderte Bewertung, danach der Coach."""
    report = evaluate(evaluation_input, evaluation_model)
    report["coaching"] = coach(report, evaluation_input["snapshot"], evaluation_input["rubric"], coach_model)
    return report


def _strip_fence(text: str) -> str:
    """Entfernt einen Markdown-Codeblock um die JSON-Antwort des Modells."""
    fenced = re.fullmatch(r"```(?:json)?\s*(.*?)\s*```", text.strip(), re.DOTALL | re.IGNORECASE)
    return fenced.group(1) if fenced else text
