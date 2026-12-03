"""Vertrag v0.3: gemeinsame Python-Schnittstelle zwischen Gesprächskern (A) und Bewertung/Oberflächen (B).

Legt Datentypen, Statuswerte und Fehlerform fest, die Orchestrator, Agenten, Streamlit und
die HTTP-Schicht (`api_v03.py`, beschrieben in `docs/API.md`) gemeinsam nutzen. Änderungen
nur gemeinsam und mit angepassten Tests auf beiden Seiten.
"""

from dataclasses import asdict, dataclass
from typing import Literal, Protocol, TypedDict

CONTRACT_VERSION = "0.3"
# Abschlussgründe: Einigung, Beenden durch die Servicekraft, Rundenlimit, Eskalation (Kundin
# legt auf) und Abbruch. Nur `user_aborted` führt zum Status `aborted` ohne Feedback.
EndReason = Literal["agreement", "user_finished", "turn_limit", "escalation", "user_aborted"]
TrainingMode = Literal["training", "testing"]
# Ablauf des freiwilligen Feedbacks: not_requested → running → ready bzw. failed (wiederholbar).
FeedbackStatus = Literal["not_requested", "running", "ready", "failed"]


@dataclass(frozen=True, slots=True)
class Difficulty:
    """Schwierigkeit des Falls: Preset und fünf Dimensionen (je 1–3); getrennt von der Gesprächsleistung."""

    preset: str
    emotional_intensity: int
    technical_complexity: int
    ambiguity: int
    conversational_dynamics: int
    information_load: int


@dataclass(frozen=True, slots=True)
class Message:
    """Bestätigte Nachricht im Verlauf; `id` dient als Beleg, `assisted` markiert Coach-Hilfe."""

    id: str
    role: Literal["customer", "trainee"]
    turn: int
    text: str
    assisted: bool = False


@dataclass(frozen=True, slots=True)
class CompletedSessionSnapshot:
    """Unveränderlicher Stand eines abgeschlossenen Gesprächs; einzige Gesprächsgrundlage der Bewertung."""

    contract_version: str
    session_id: str
    snapshot_version: int
    usage_mode: Literal["anonymous"]
    training_mode: TrainingMode
    scenario_id: str
    scenario_version: str
    knowledge_version: str
    difficulty: Difficulty
    end_reason: EndReason
    messages: tuple[Message, ...]

    def to_dict(self) -> dict:
        """JSON-fähige Kopie (Nachrichten als Liste) für die Bewertungseingabe."""
        data = asdict(self)
        data["messages"] = list(data["messages"])
        return data


class Evidence(TypedDict):
    """Beleg: Nachrichten-ID und Originalzitat eines `trainee`-Beitrags."""

    message_id: str
    quote: str
    assisted: bool


class Observation(TypedDict):
    """Bewertung eines Rubrikkriteriums mit Stufe, Begründung und Belegen."""

    criterion_id: str
    level: Literal["Gezeigt", "Teilweise gezeigt", "Übungsbedarf", "Keine Gelegenheit"]
    rationale: str
    evidence: list[Evidence]


class Finding(TypedDict):
    """Belegte Stärke oder Verbesserung zu einem Kriterium."""

    criterion_id: str
    text: str
    evidence: list[Evidence]


class CriticalFinding(TypedDict):
    """Kritischer Befund einer Prüfregel (z. B. unbelegte Zusage), getrennt von der Kriterienbewertung."""

    rule_id: str
    reason: str
    evidence: list[Evidence]


class Coaching(TypedDict):
    """Übungstipp des Coach-Agenten zu einem Kriterium mit Verbesserungsbedarf (additives Vertragsfeld)."""

    criterion_id: str
    tip: str
    example: str


class Feedback(TypedDict):
    """Geprüfter Feedbackbericht zu genau einem Snapshot (`snapshot_version`) und einer Rubrikversion."""

    rubric_version: str
    snapshot_version: int
    criteria: list[Observation]
    strengths: list[Finding]
    improvements: list[Finding]
    critical_findings: list[CriticalFinding]
    next_practice: str | None
    # None, wenn alles gezeigt wurde, im Testgespräch oder wenn der Coach scheitert.
    coaching: Coaching | None


class EvaluationInput(TypedDict):
    """Eingabe des Bewertungs-Agenten: Snapshot, Rubrik und interne Fallreferenz."""

    snapshot: dict
    rubric: dict
    scenario_reference: dict


class Evaluator(Protocol):
    """Von B implementiert: Rubrik auswerten, Beleg-IDs in Originalzitate auflösen."""

    def __call__(self, evaluation_input: EvaluationInput, /) -> Feedback: ...


class SessionView(TypedDict):
    """Öffentliche Sicht auf eine Sitzung; einzige Antwortform aller Orchestrator-Aufrufe und der API."""

    contract_version: str
    session_id: str
    version: int
    usage_mode: Literal["anonymous"]
    training_mode: TrainingMode
    scenario_id: str
    scenario_version: str
    knowledge_version: str
    difficulty: dict
    coach_enabled: bool
    profile_id: None
    consent_to_store: bool
    status: Literal["active", "completed", "aborted"]
    end_reason: EndReason | None
    snapshot_version: int | None
    messages: list[dict]
    feedback_status: FeedbackStatus
    feedback: Feedback | None
    # Additiv (Figma 13/19): Stimmungswort der Kundin bzw. des Kunden nach der letzten
    # Runde (None vor der ersten Kundenantwort) und der Verlauf je Runde als {"turn", "mood"}.
    # Abgeleitet aus der internen Ärgerstufe 1–5; die Stufe selbst wird nicht ausgegeben.
    customer_mood: str | None
    mood_history: list[dict]


class SessionError(Exception):
    """Fehler gemäß Vertrag, optional mit der aktuellen SessionView.

    Wichtige Codes: `VALIDATION_ERROR` (ungültige Eingabe), `VERSION_CONFLICT` (veraltete
    `expected_version`), `INVALID_STATE` (Aktion passt nicht zum Status), `SESSION_NOT_FOUND`
    (verworfen oder abgelaufen), `MODEL_UNAVAILABLE` und `MODEL_OUTPUT_INVALID` (Modellfehler).
    `retryable` sagt der Oberfläche, ob „Erneut versuchen“ sinnvoll ist. `current` liefert den
    unveränderten Stand mit, damit die Oberfläche ohne zweiten Aufruf weiterarbeiten kann.
    """

    def __init__(self, code: str, message: str, *, retryable: bool = False,
                 current: SessionView | None = None):
        super().__init__(message)
        self.code = code
        self.message = message
        self.retryable = retryable
        self.current = current

    def to_dict(self) -> dict:
        """Fehlerdaten ohne `current` für Oberflächen und HTTP-Fehlerantwort."""
        return {"code": self.code, "message": self.message, "retryable": self.retryable}
