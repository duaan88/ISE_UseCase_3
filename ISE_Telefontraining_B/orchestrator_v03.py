"""Flüchtige, versionierte Sitzungen für den anonymen Textablauf v0.3."""

from collections.abc import Callable, Iterator
from contextlib import contextmanager
from copy import deepcopy
from dataclasses import asdict, dataclass, field
from hashlib import sha256
from secrets import token_urlsafe
from threading import Lock
from time import monotonic

from contract_v03 import (
    CONTRACT_VERSION, CompletedSessionSnapshot, Difficulty, EndReason, Evaluator,
    Feedback, FeedbackStatus, Message, SessionError, SessionView, TrainingMode,
)
from customer_v03 import CustomerAgent, CustomerReply
from fallakten_v03 import stimmung
from scenarios_v03 import (
    DIFFICULTIES, SCENARIOS, VERSION, Conversation, Scenario,
    evaluate_turn, scenario_template_id, start_context,
)
from llm_client import Modellausgabefehler


@dataclass
class _Session:
    """Interner, flüchtiger Zustand einer Übung; nach außen nur als `SessionView` sichtbar."""

    id: str
    start_request: str
    scenario: Scenario
    difficulty: Difficulty
    training_mode: TrainingMode
    messages: tuple[Message, ...]
    context: Conversation
    last_activity: float
    lock: Lock = field(default_factory=Lock)
    version: int = 0
    status: str = "active"
    end_reason: EndReason | None = None
    snapshot: CompletedSessionSnapshot | None = None
    requests: dict[str, tuple] = field(default_factory=dict)
    completed_requests: set[str] = field(default_factory=set)
    feedback_status: FeedbackStatus = "not_requested"
    feedback: Feedback | None = None
    discarded: bool = False
    # Stimmung je bestätigter Runde: (Runde, Stimmungswort) für Figma 13 (Chip) und 19 (Verlauf).
    moods: tuple[tuple[int, str], ...] = ()

    def view(self) -> SessionView:
        """Vertragskonforme, kopierte Sicht auf die Sitzung (keine Referenzen auf den Zustand)."""
        return {
            "contract_version": CONTRACT_VERSION, "session_id": self.id,
            "version": self.version, "usage_mode": "anonymous",
            "training_mode": self.training_mode, "scenario_id": self.scenario.id,
            "scenario_version": VERSION, "knowledge_version": VERSION,
            "difficulty": asdict(self.difficulty), "coach_enabled": False,
            "profile_id": None, "consent_to_store": False,
            "status": self.status, "end_reason": self.end_reason,
            "snapshot_version": self.snapshot.snapshot_version if self.snapshot else None,
            "messages": [asdict(message) for message in self.messages],
            "feedback_status": self.feedback_status, "feedback": deepcopy(self.feedback),
            "customer_mood": self.moods[-1][1] if self.moods else None,
            "mood_history": [{"turn": turn, "mood": mood} for turn, mood in self.moods],
        }

    def finish(self, reason: EndReason) -> None:
        """Beendet die Übung; nur abgeschlossene Gespräche mit Dialog erhalten einen Snapshot fürs Feedback."""
        self.status = "aborted" if reason == "user_aborted" else "completed"
        self.end_reason = reason
        if self.status == "completed" and len(self.messages) > 1:
            self.snapshot = CompletedSessionSnapshot(
                CONTRACT_VERSION, self.id, self.version, "anonymous",
                self.training_mode, self.scenario.id, VERSION, VERSION,
                self.difficulty, reason, self.messages,
            )


class Orchestrator:
    """Prozesslokaler Gesprächskern. B bindet optional Rubrik und Bewertungsfunktion ein."""

    def __init__(self, customer: CustomerAgent, *, evaluator: Evaluator | None = None,
                 rubric: dict | None = None, idle_seconds: float = 1800,
                 clock: Callable[[], float] = monotonic):
        if (evaluator is None) != (rubric is None) or rubric is not None and (
            not isinstance(rubric.get("version"), str) or not rubric["version"].strip()
        ):
            raise ValueError("Bewertungsfunktion und Rubrik mit version gemeinsam konfigurieren.")
        if idle_seconds <= 0:
            raise ValueError("Die Inaktivitätsfrist muss positiv sein.")
        self._customer = customer
        self._evaluator = evaluator
        self._rubric = deepcopy(rubric)
        self._clock = clock
        self._idle_seconds = idle_seconds
        self._registry = Lock()
        self._sessions: dict[str, _Session] = {}
        self._starts: dict[str, tuple[tuple, str]] = {}

    def start_session(self, *, contract_version: str, request_id: str, scenario_id: str,
                      difficulty_preset: str, usage_mode: str, training_mode: TrainingMode,
                      coach_enabled: bool, profile_id: str | None,
                      consent_to_store: bool) -> SessionView:
        """Legt eine anonyme Sitzung an; dieselbe `request_id` liefert dieselbe Sitzung (idempotent).

        Es gibt noch keine Kundennachricht: Die Kundin reagiert erst auf die Begrüßung im ersten Zug.
        """
        _check_id(request_id)
        if contract_version != CONTRACT_VERSION:
            raise SessionError("VALIDATION_ERROR", "Erwartete Vertragsversion: 0.3.")
        if (usage_mode != "anonymous" or profile_id is not None or coach_enabled is not False
                or consent_to_store is not False or training_mode not in ("training", "testing")):
            raise SessionError("VALIDATION_ERROR", "Der Textablauf erwartet eine anonyme Sitzung ohne Coach.")
        if not isinstance(scenario_id, str) or scenario_id not in SCENARIOS:
            raise SessionError("VALIDATION_ERROR", "Unbekanntes Szenario.")
        if not isinstance(difficulty_preset, str) or difficulty_preset not in DIFFICULTIES:
            raise SessionError("VALIDATION_ERROR", "Unbekannte Schwierigkeit.")

        self.cleanup_expired()
        fingerprint = (scenario_id, difficulty_preset, training_mode)
        with self._registry:
            previous = self._starts.get(request_id)
            if previous:
                if previous[0] != fingerprint:
                    raise _request_conflict()
                session_id = previous[1]
            else:
                session_id = token_urlsafe(18)
                scenario, difficulty = SCENARIOS[scenario_id], DIFFICULTIES[difficulty_preset]
                state = _Session(
                    session_id, request_id, scenario, difficulty, training_mode,
                    (), start_context(difficulty), self._clock(),
                )
                state.requests[request_id] = ("start", *fingerprint)
                state.completed_requests.add(request_id)
                self._sessions[session_id] = state
                self._starts[request_id] = fingerprint, session_id
        return self.get_session(session_id)

    def get_session(self, session_id: str) -> SessionView:
        """Liest die Sitzung, ohne die Inaktivitätsfrist zu verlängern."""
        with self._locked(session_id) as state:
            return state.view()

    def submit_turn(self, session_id: str, *, expected_version: int, request_id: str,
                    text: str) -> SessionView:
        """Verarbeitet einen Servicebeitrag und bestätigt ihn zusammen mit genau einer Kundenantwort.

        Ablauf: Regeln der Szenario-Engine (`evaluate_turn`) bestimmen Ärger, offengelegte Fakten
        und ob ein Angebot zulässig ist. Feste Texte (Auflegen, Rundenlimit, Varianteneinstieg)
        haben Vorrang, sonst formuliert der Kunden-Agent. Schlägt das Modell fehl, bleibt der
        Zustand unverändert und derselbe Zug kann mit derselben `request_id` wiederholt werden.
        """
        if not isinstance(text, str) or not text.strip() or len(text) > 2000:
            raise SessionError("VALIDATION_ERROR", "Gib einen Beitrag mit 1 bis 2.000 Zeichen ein.")
        # Wiederholungen erkennen, ohne unbestätigte Beiträge im Zustand zu behalten.
        fingerprint = sha256(text.encode("utf-8")).digest()
        with self._locked(session_id) as state:
            if self._begin(state, expected_version, request_id, ("turn", fingerprint)):
                return state.view()
            self._require_active(state)
            # Ein bestätigter Zug enthält immer einen Servicebeitrag und eine Kundenantwort.
            turn = len(state.messages) // 2 + 1
            scenario = state.scenario
            turn_limit = turn >= scenario.turn_limit
            context, eligible_step = evaluate_turn(scenario, state.difficulty, state.context,
                                                  text.strip(), opening=turn == 1)
            # Nach beiden Warnstufen bleiben noch zwei Züge für Klärung oder Deeskalation.
            hangup = scenario.hangup_text if context.anger == 5 else None
            if scenario.impatience and context.stalled_turns >= scenario.impatience[0] + 4:
                hangup = hangup or scenario.unresolved_farewell
            # Ältere Testfälle behalten das Verhalten mit zwei Runden auf Ärgerstufe 5.
            escalation = bool(hangup) or (state.context.anger == context.anger == 5 and turn > 1)
            farewell = scenario.unresolved_farewell if turn_limit else None
            # Ohne zulässiges Angebot steht am Limit bereits fest, wie die Runde endet.
            scripted_end = hangup or (farewell if not eligible_step else None)
            # Varianten stellen sich nach der Servicebegrüßung mit ihrem redaktionellen Einstieg vor.
            # Auf Experte bleibt das Anliegen verdeckt, bis eine passende Frage es freigibt.
            variant_intro = scenario.variant_name if turn == 1 and not (escalation or context.personal_attack) else None
            scripted_reply = scripted_end
            if variant_intro and not scripted_reply:
                index = state.difficulty.ambiguity - 1
                scripted_reply = scenario.openings[0 if index == 2 and context.issue_known else index]
            try:
                reply = CustomerReply(scripted_reply, False) if scripted_reply else self._customer.reply(
                    scenario, state.difficulty, context, state.messages, text.strip(),
                    eligible_step=eligible_step and not escalation,
                    escalation=escalation, turn_limit=turn_limit,
                )
            except SessionError as exc:
                exc.current = state.view()
                raise
            finally:
                state.last_activity = self._clock()

            customer_text = reply.text
            if farewell and not escalation and not reply.accepts_step:
                customer_text = farewell
            new_facts = [
                fact.text for fact in scenario.facts_on_request
                if fact.id in context.revealed_facts - state.context.revealed_facts
            ]
            if not hangup and context.clue_revealed and not state.context.clue_revealed:
                # Die Fallkarte beantwortet die auslösende Nachfrage vollständig.
                # Freitext kann denselben Fakt auch mit ganz anderen Worten wiederholen.
                customer_text = " ".join((scenario.card.hinweis, *new_facts))
                if escalation or turn_limit:
                    customer_text += " " + (farewell or "Ich beende das Gespräch jetzt.")
                elif scenario.expert_question:
                    # Fachfrage aus dem Bot-Steckbrief genau einmal mit dem Hinweis stellen,
                    # damit jede Übung sie enthält (Autor: Lucas (A)).
                    customer_text += " " + scenario.expert_question
                if variant_intro:
                    customer_text = f"{variant_intro} hier. {customer_text}"
            elif new_facts and not (escalation or turn_limit or reply.accepts_step):
                # Die gezielte Frage bekommt auch im lokalen Beispielmodell die Antwort aus der Fallakte.
                customer_text = " ".join(new_facts)
                if variant_intro:
                    customer_text = f"{variant_intro} hier. {customer_text}"
            state.messages += (
                Message(f"{state.id}-m{2 * turn:03d}", "trainee", turn, text.strip()),
                Message(f"{state.id}-m{2 * turn + 1:03d}", "customer", turn, customer_text),
            )
            state.context = context
            state.moods += ((turn, stimmung(scenario_template_id(scenario.id), context.anger)),)
            state.version += 1
            if escalation:
                state.finish("escalation")
            elif eligible_step and reply.accepts_step:
                state.finish("agreement")
            elif turn_limit:
                state.finish("turn_limit")
            state.completed_requests.add(request_id)
            return state.view()

    def end_conversation(self, session_id: str, *, expected_version: int, request_id: str,
                         action: str) -> SessionView:
        """Beendet (`finish`) oder bricht ab (`abort`); nur `finish` ermöglicht Feedback."""
        if action not in ("finish", "abort"):
            raise SessionError("VALIDATION_ERROR", "Unbekannte Abschlussaktion.")
        with self._locked(session_id) as state:
            if self._begin(state, expected_version, request_id, (action,)):
                return state.view()
            self._require_active(state)
            state.version += 1
            state.finish("user_finished" if action == "finish" else "user_aborted")
            state.completed_requests.add(request_id)
            return state.view()

    def get_completed_snapshot(self, session_id: str) -> CompletedSessionSnapshot:
        """Unveränderlicher Abschluss-Snapshot; Grundlage der Bewertung (mit Rubrik und Fallreferenz)."""
        with self._locked(session_id) as state:
            return self._require_snapshot(state)

    def request_feedback(self, session_id: str, *, expected_version: int,
                         request_id: str) -> SessionView:
        """Freiwilliges Feedback: ruft den Bewertungs-Agenten genau einmal auf und prüft den Bericht.

        Der Modellaufruf läuft außerhalb der Sitzungssperre, damit die Oberfläche `running`
        lesen oder die Übung verwerfen kann. Fehler setzen `failed` und sind wiederholbar.
        """
        with self._locked(session_id) as state:
            if self._begin(state, expected_version, request_id, ("feedback",)):
                return state.view()
            snapshot = self._require_snapshot(state)
            if state.feedback_status in ("ready", "running"):
                state.completed_requests.add(request_id)
                return state.view()
            if self._evaluator is None or self._rubric is None:
                raise SessionError("INVALID_STATE", "Die Bewertung ist für diese Anwendung noch nicht eingerichtet.",
                                   current=state.view())

            state.feedback_status = "running"
            state.version += 1
            state.completed_requests.add(request_id)
            evaluation_input = {
                "snapshot": snapshot.to_dict(), "rubric": deepcopy(self._rubric),
                "scenario_reference": state.scenario.reference(),
            }

        # Während des Modellaufrufs kann die UI 'running' lesen oder verwerfen.
        try:
            report = deepcopy(self._evaluator(evaluation_input))
            self._validate_report(report, snapshot)
        except Exception as exc:
            if isinstance(exc, SessionError) and exc.code in ("MODEL_UNAVAILABLE", "MODEL_OUTPUT_INVALID"):
                code = exc.code
            elif isinstance(exc, (Modellausgabefehler, ValueError, TypeError, KeyError)):
                code = "MODEL_OUTPUT_INVALID"
            else:
                code = "MODEL_UNAVAILABLE"
            with self._locked(session_id) as current:
                current.feedback_status = "failed"
                current.version += 1
                current.last_activity = self._clock()
                view = current.view()
            raise SessionError(code, "Feedback konnte nicht erstellt werden.", retryable=True, current=view) from exc

        with self._locked(session_id) as current:
            current.feedback = report
            current.feedback_status = "ready"
            current.version += 1
            current.last_activity = self._clock()
            return current.view()

    def discard_session(self, session_id: str) -> None:
        """Löscht die Sitzung sofort aus dem Arbeitsspeicher (anonymer Modus, keine Speicherung)."""
        _check_id(session_id)
        with self._registry:
            state = self._sessions.get(session_id)
        if state is not None:
            with state.lock:
                self._remove(state)

    def cleanup_expired(self) -> int:
        """Entfernt abgelaufene Sitzungen ohne laufende gesperrte Gesprächsrunden."""
        with self._registry:
            states = tuple(self._sessions.values())
        count = 0
        for state in states:
            if state.lock.acquire(blocking=False):
                try:
                    if not state.discarded and self._expired(state):
                        self._remove(state)
                        count += 1
                finally:
                    state.lock.release()
        return count

    @contextmanager
    def _locked(self, session_id: str) -> Iterator[_Session]:
        """Sperrt eine gültige Sitzung; verworfene oder abgelaufene ergeben `SESSION_NOT_FOUND`."""
        _check_id(session_id)
        with self._registry:
            state = self._sessions.get(session_id)
        if state is not None:
            with state.lock:
                if not state.discarded and not self._expired(state):
                    yield state
                    return
                if not state.discarded:
                    self._remove(state)
        raise SessionError("SESSION_NOT_FOUND", "Die Übung ist nicht mehr verfügbar.")

    def _remove(self, state: _Session) -> None:
        """Entfernt Sitzung und Start-Zuordnung; der Aufrufer hält die Sitzungssperre."""
        with self._registry:
            state.discarded = True
            self._sessions.pop(state.id, None)
            if self._starts.get(state.start_request, (None, None))[1] == state.id:
                self._starts.pop(state.start_request, None)

    def _expired(self, state: _Session) -> bool:
        """Wahr, wenn die Inaktivitätsfrist (Standard 30 Minuten) überschritten ist."""
        return self._clock() - state.last_activity >= self._idle_seconds

    def _begin(self, state: _Session, version: int, request_id: str, action: tuple) -> bool:
        """Prüft `request_id` und `expected_version` einer Aktion.

        Gibt True zurück, wenn die Aktion bereits bestätigt ist (Wiederholung: aktuelle Sicht
        liefern). Eine andere Aktion unter derselben ID oder eine veraltete Version ist ein Fehler.
        """
        _check_id(request_id)
        if type(version) is not int or version < 0:
            raise SessionError("VALIDATION_ERROR", "Die erwartete Version ist ungültig.")
        fingerprint = (version, *action)
        previous = state.requests.get(request_id)
        if previous is not None and previous != fingerprint:
            raise _request_conflict()
        if request_id in state.completed_requests:
            state.last_activity = self._clock()
            return True
        if version != state.version:
            raise SessionError("VERSION_CONFLICT", "Die Sitzung wurde bereits aktualisiert.",
                               current=state.view())
        state.requests[request_id] = fingerprint
        state.last_activity = self._clock()
        return False

    @staticmethod
    def _require_active(state: _Session) -> None:
        """Erlaubt Gesprächsaktionen nur, solange die Übung läuft."""
        if state.status != "active":
            raise SessionError("INVALID_STATE", "Diese Übung ist bereits beendet.", current=state.view())

    @staticmethod
    def _require_snapshot(state: _Session) -> CompletedSessionSnapshot:
        """Feedback gibt es nur für abgeschlossene Übungen mit Snapshot."""
        if state.snapshot is None:
            raise SessionError("INVALID_STATE", "Für diese Übung ist kein Feedback verfügbar.",
                               current=state.view())
        return state.snapshot

    def _validate_report(self, report: Feedback, snapshot: CompletedSessionSnapshot) -> None:
        """Prüft Rubrik- und Snapshot-Version sowie die Pflichtfelder des Berichts (Vertrag v0.3)."""
        if not isinstance(report, dict) or (
            report.get("rubric_version") != self._rubric["version"]
            or type(report.get("snapshot_version")) is not int
            or report["snapshot_version"] != snapshot.snapshot_version
            or any(not isinstance(report.get(name), list) for name in ("criteria", "strengths", "improvements"))
            or "next_practice" not in report
            or report["next_practice"] is not None and not isinstance(report["next_practice"], str)
        ):
            raise ValueError("Das Feedback entspricht nicht dem Abschluss-Snapshot oder dem Vertrag.")


def _check_id(value: str) -> None:
    """Sitzungs- und Anforderungs-IDs: 1–160 Zeichen, ohne Leerraum am Rand."""
    if not isinstance(value, str) or not 1 <= len(value) <= 160 or value != value.strip():
        raise SessionError("VALIDATION_ERROR", "Erwartet wird eine nichtleere ID.")


def _request_conflict() -> SessionError:
    """Fehler für eine `request_id`, die schon zu einer anderen Aktion gehört."""
    return SessionError("VALIDATION_ERROR", "Diese Anforderungs-ID gehört bereits zu einer anderen Aktion.")
