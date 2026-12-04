"""HTTP-Schicht v0.3 für das Web-Frontend (FastAPI).

Bildet die Orchestrator-Aufrufe aus `contract_v03.py` 1:1 als JSON-Endpunkte ab (`docs/API.md`).
Diese Datei enthält bewusst **keine Fachlogik**: Zustände, Hinweisfreigabe, Abschluss, Versionen
und Idempotenz entscheidet allein der Orchestrator. Die API merkt sich nur, welcher Orchestrator
(einer je Fall, weil die Rubrik vom Fall abhängt) zu welcher `session_id` gehört.
API-Keys bleiben im Backend: Das Frontend spricht nie direkt mit einem Modellanbieter.

Start (genau ein Worker, Sitzungen liegen im Prozessspeicher):
    python -m uvicorn api_v03:app --reload
"""

from __future__ import annotations

import asyncio
import logging
import os
from contextlib import asynccontextmanager
from threading import Lock
from typing import Annotated, Callable, Literal

from fastapi import FastAPI, Header, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, Response
from pydantic import UUID4, BaseModel, ConfigDict, Field, SecretStr, StrictBool, StrictInt, StrictStr

from contract_v03 import CONTRACT_VERSION, SessionError, SessionView, TrainingMode
from core_factory import build_core
from evaluation_v03 import CRITERION_LABELS, CRITICAL_RULES, PRACTICE_CASES, summarize_feedback
import voice
from fallakten_v03 import FOKUS_KURZ, START_MIT_HAUPTFALL, TRAININGSFOKUS, akte_fuer_oberflaeche, gruppe, meine_allianz_angebot
from model_access_v03 import VISIT_HEADER, RequestModel, VisitModelAccess, request_access
from scenarios_v03 import (
    DIFFICULTY_LABELS, DIMENSION_LABELS, SCENARIOS, TRAINING_MODE_LABELS, choose_scenario_variant,
    critical_rule, scenario_options, supports_scenario_variants,
)

log = logging.getLogger(__name__)

# HTTP-Status je Fehlercode des Kerns (Tabelle „Fehler“ in docs/API.md).
STATUS_BY_CODE = {
    "VALIDATION_ERROR": 422,
    "SESSION_NOT_FOUND": 404,
    "VERSION_CONFLICT": 409,
    "INVALID_STATE": 409,
    "MODEL_UNAVAILABLE": 503,
    "MODEL_OUTPUT_INVALID": 502,
}
# Abstand des Routing-Abgleichs in Sekunden (API.md: „etwa einmal pro Minute“).
SWEEP_INTERVAL_S = 60


# --- Request-Bodies --------------------------------------------------------------------------
# Strikte Typen: FastAPI soll nichts umdeuten (z. B. "1" → 1), denn der Orchestrator prüft
# Version und IDs selbst. Unbekannte Felder werden abgelehnt.

class _Body(BaseModel):
    """Basis aller Request-Bodies: Unbekannte Felder führen zu `VALIDATION_ERROR`."""

    model_config = ConfigDict(extra="forbid")


class StartBody(_Body):
    """Body für `POST /sessions`; Felder wie `Orchestrator.start_session` (anonym, ohne Coach)."""

    contract_version: StrictStr
    request_id: StrictStr
    scenario_id: StrictStr
    difficulty_preset: StrictStr
    usage_mode: StrictStr = "anonymous"
    training_mode: StrictStr
    coach_enabled: StrictBool = False
    profile_id: StrictStr | None = None
    consent_to_store: StrictBool = False


class TurnBody(_Body):
    """Body für `POST …/turns`: ein Servicebeitrag mit erwarteter Version und `request_id`."""

    expected_version: StrictInt
    request_id: StrictStr
    text: StrictStr


class EndBody(_Body):
    """Body für `POST …/end`: regulär beenden (`finish`) oder abbrechen (`abort`)."""

    expected_version: StrictInt
    request_id: StrictStr
    action: Literal["finish", "abort"]


class FeedbackBody(_Body):
    """Body für `POST …/feedback`: freiwilliges Feedback zur abgeschlossenen Übung anfordern."""

    expected_version: StrictInt
    request_id: StrictStr


class ModelAccessBody(_Body):
    """Body für `POST /model-access`: Anbieter und optional ein eigener API-Key.

    `SecretStr` verhindert, dass der Key in Logs oder Fehlermeldungen erscheint.
    """

    provider: Literal["blablador", "groq"]
    api_key: SecretStr | None = Field(default=None, min_length=1, max_length=512)


class RatedExercise(_Body):
    """Eine bereits bewertete Übung: Modus und Stufe je Kriterium (für das Gesamtfeedback)."""

    training_mode: TrainingMode
    criteria: dict[StrictStr, StrictStr] = Field(min_length=1, max_length=len(CRITERION_LABELS))


class OverallFeedbackBody(_Body):
    """Body für `POST /overall-feedback`: Liste der vorliegenden Einzelbewertungen."""

    exercises: list[RatedExercise]


# --- Kernaufbau -------------------------------------------------------------------------------

def build_web_core(scenario_id: str):
    """Der gemeinsame Gesprächskern liest den Modellzugang je HTTP-Aufruf."""
    return build_core(RequestModel(), RequestModel(evaluation=True), scenario_id=scenario_id)


class SessionRouter:
    """Ein Orchestrator je Fall plus Zuordnung `session_id` → Fall (siehe API.md, Sitzungsverwaltung)."""

    def __init__(self, core_builder: Callable[[str], object]):
        self._core_builder = core_builder
        self._lock = Lock()
        self._cores: dict[str, object] = {}
        self._routes: dict[str, str] = {}
        # Erzeugtes Kunden-Audio nur im Arbeitsspeicher, je Sitzung und Nachrichten-ID. Es fällt
        # mit der Sitzung weg (Neue Übung, Abbruch, Ablauf durch Inaktivität) – nie auf der Platte.
        self._audio: dict[str, dict[str, bytes]] = {}

    def core_for_scenario(self, scenario_id: str):
        """Liefert den Orchestrator des Falls und baut ihn beim ersten Aufruf (thread-sicher)."""
        # Unbekannte Fälle nicht erst bauen; Meldung wie im Orchestrator.
        if scenario_id not in SCENARIOS:
            raise SessionError("VALIDATION_ERROR", "Unbekanntes Szenario.")
        with self._lock:
            if scenario_id not in self._cores:
                self._cores[scenario_id] = self._core_builder(scenario_id)
            return self._cores[scenario_id]

    def remember(self, session_id: str, scenario_id: str) -> None:
        """Merkt sich nach dem Start, welcher Fall-Orchestrator die Sitzung führt."""
        with self._lock:
            self._routes[session_id] = scenario_id

    def forget(self, session_id: str) -> None:
        """Trägt die Sitzung aus dem Routing aus und verwirft ihr Audio im Arbeitsspeicher."""
        with self._lock:
            self._routes.pop(session_id, None)
            self._audio.pop(session_id, None)

    def cached_audio(self, session_id: str, message_id: str) -> bytes | None:
        """Bereits erzeugtes Audio einer Kundennachricht oder `None`."""
        with self._lock:
            return self._audio.get(session_id, {}).get(message_id)

    def keep_audio(self, session_id: str, message_id: str, audio: bytes) -> None:
        """Legt erzeugtes Audio für erneutes Abspielen im Sitzungsspeicher ab."""
        with self._lock:
            # Nur für noch bekannte Sitzungen: Verwirft eine parallele Anfrage die Sitzung,
            # bleibt kein Audio zurück.
            if session_id in self._routes:
                self._audio.setdefault(session_id, {})[message_id] = audio

    def audio_ids(self, session_id: str) -> list[str]:
        """Für Tests und Abnahme: welche Nachrichten der Sitzung Audio im Speicher haben."""
        with self._lock:
            return list(self._audio.get(session_id, {}))

    def core_for_session(self, session_id: str):
        """Findet den Orchestrator einer Sitzung; unbekannte IDs ergeben `SESSION_NOT_FOUND`."""
        with self._lock:
            scenario_id = self._routes.get(session_id)
            core = self._cores.get(scenario_id) if scenario_id else None
        if core is None:
            raise SessionError("SESSION_NOT_FOUND", "Die Übung ist nicht mehr verfügbar.")
        return core

    def call(self, session_id: str, operation: str, **fields) -> SessionView | None:
        """Leitet genau einen Orchestrator-Aufruf weiter; verschwundene Sitzungen werden ausgetragen."""
        core = self.core_for_session(session_id)
        try:
            return getattr(core, operation)(session_id, **fields)
        except SessionError as exc:
            if exc.code == "SESSION_NOT_FOUND":
                self.forget(session_id)
            raise

    def routes(self) -> dict[str, str]:
        """Kopie der Zuordnung `session_id` → Fall (für den Abgleich ohne gehaltene Sperre)."""
        with self._lock:
            return dict(self._routes)

    def sweep(self) -> int:
        """Entfernt Zuordnungen, die der Orchestrator nicht mehr kennt (verlassene Sitzungen).

        Nutzt `get_session`, das die Inaktivitätsfrist nicht verlängert. Während der Kernaufrufe
        wird die Routing-Sperre nicht gehalten.
        """
        removed = 0
        for session_id in self.routes():
            try:
                self.call(session_id, "get_session")
            except SessionError as exc:
                if exc.code == "SESSION_NOT_FOUND":
                    removed += 1
        return removed


# --- App --------------------------------------------------------------------------------------

def options() -> dict:
    """Auswahl und Anzeigenamen aus Fall- und Bewertungsmodul (keine festen IDs im Frontend)."""
    scenarios = scenario_options(demo_only=True)
    # Je Fall eine Karte; Gruppe und Trainingsfokus werden einmal ermittelt statt je Feld neu.
    cards = []
    for scenario_id, title in scenarios.items():
        group = gruppe(scenario_id)
        focus, minutes = TRAININGSFOKUS.get(group, (None, None))
        cards.append({"scenario_id": scenario_id, "title": title, "critical_rule": critical_rule(scenario_id),
                      "turn_limit": SCENARIOS[scenario_id].turn_limit,
                      "group": group, "focus": focus, "minutes": minutes,
                      "focus_short": FOKUS_KURZ.get(group),
                      "starts_with_main": group in START_MIT_HAUPTFALL,
                      "case_file": akte_fuer_oberflaeche(scenario_id),
                      "meine_allianz_offer": meine_allianz_angebot(scenario_id),
                      "supports_variants": supports_scenario_variants(scenario_id)})
    return {
        "contract_version": CONTRACT_VERSION,
        # turn_limit: Rundenlimit des Falls (Teamentscheidung: 12 Runden), damit das Briefing
        # es anzeigen kann, ohne die Zahl im Frontend festzuschreiben.
        # group/focus/minutes/case_file (Figma 06/08/13d): Szenario-Karte der Variante,
        # Trainingsfokus und Dauer der Karte sowie die fiktive Personenakte (fallakten_v03).
        # focus_short/meine_allianz_offer (Figma 08 Fokus-Chip, „Szenario-Daten“): Kurzfokus und
        # passendes meineAllianz-Angebot der Karte; reine Anzeigedaten ohne Einfluss auf die Bewertung.
        # starts_with_main: Die Karte startet immer mit dem Hauptfall statt einer zufälligen Persona.
        "scenarios": cards,
        "difficulty_presets": dict(DIFFICULTY_LABELS),
        "training_modes": dict(TRAINING_MODE_LABELS),
        "dimensions": dict(DIMENSION_LABELS),
        "criteria": dict(CRITERION_LABELS),
        "practice_cases": {criterion: case for criterion, case in PRACTICE_CASES.items()
                           if case["scenario_id"] in scenarios},
        "critical_rules": {rule_id: {"label": rule["label"], "none_found": rule["none_found"]}
                           for rule_id, rule in CRITICAL_RULES.items()},
        # Sprachmodus Stufe 2: ElevenLabs-Key im Backend gesetzt. Ohne ihn liest das Frontend mit
        # der Browser-Stimme vor (Stufe 1); der Key selbst verlässt das Backend nie.
        "cloud_voice": voice.voice_available(),
    }


def _error(code: str, message: str, *, retryable: bool = False, current=None, status: int | None = None):
    """Einheitliche Fehlerantwort `{error: {code, message, retryable}, current}` mit HTTP-Status je Code."""
    body = {"error": {"code": code, "message": message, "retryable": retryable}, "current": current}
    return JSONResponse(body, status_code=status or STATUS_BY_CODE.get(code, 500))


def _allowed_origins() -> list[str]:
    """Erlaubte Frontend-Ursprünge für CORS aus `API_ALLOWED_ORIGINS` (kommagetrennt)."""
    raw = os.environ.get("API_ALLOWED_ORIGINS", "http://localhost:5173")
    return [origin.strip() for origin in raw.split(",") if origin.strip()]


def create_app(core_builder: Callable[[str], object] = build_web_core, *,
               sweep_interval: float | None = SWEEP_INTERVAL_S,
               speaker: Callable[[str, str], bytes | None] = voice.speak) -> FastAPI:
    """Erzeugt die App; Tests übergeben eigene `core_builder` und `speaker` (ohne Netz und Credits)."""
    router = SessionRouter(core_builder)
    access_store = VisitModelAccess()

    @asynccontextmanager
    async def lifespan(_app: FastAPI):
        """Bereinigt den früheren Audio-Plattencache und steuert den minütlichen Routing-Abgleich."""
        # Einmalige Bereinigung des früheren Plattencaches (ältere Versionen legten Kunden-Audio dort ab).
        removed = voice.purge_legacy_cache()
        if removed:
            log.info("Früheren Audio-Zwischenspeicher bereinigt: %d Datei(en)", removed)
        task = None
        if sweep_interval:
            async def sweep_loop():
                """Entfernt verlassene Sitzungen und abgelaufene Modellzugänge im Hintergrund."""
                while True:
                    await asyncio.sleep(sweep_interval)
                    try:
                        await asyncio.to_thread(router.sweep)
                        access_store.expire()
                    except Exception:  # Abgleich darf die API nie stoppen.
                        log.exception("Routing-Abgleich fehlgeschlagen")
            task = asyncio.create_task(sweep_loop())
        yield
        if task:
            task.cancel()

    app = FastAPI(title="ISE Telefontraining API", version=CONTRACT_VERSION, lifespan=lifespan)
    app.state.router = router
    app.add_middleware(CORSMiddleware, allow_origins=_allowed_origins(),
                       allow_methods=["GET", "POST", "DELETE"], allow_headers=["Content-Type", VISIT_HEADER])

    # Fehler immer als {"error": {code, message, retryable}, "current": SessionView|null}.
    @app.exception_handler(SessionError)
    async def session_error(_request: Request, exc: SessionError):
        """Fachliche Fehler des Kerns unverändert mit Code, Meldung und `current` weitergeben."""
        return _error(exc.code, exc.message, retryable=exc.retryable, current=exc.current)

    @app.exception_handler(RequestValidationError)
    async def validation_error(_request: Request, _exc: RequestValidationError):
        """Ungültige Bodies (Typen, fehlende oder fremde Felder) als `VALIDATION_ERROR` melden."""
        return _error("VALIDATION_ERROR", "Die Anfrage ist unvollständig oder hat falsche Typen.")

    @app.exception_handler(Exception)
    async def internal_error(_request: Request, exc: Exception):
        """Unerwartete Ausnahmen als `INTERNAL_ERROR` ohne technische Details melden."""
        # Keine technischen Details nach außen; im Server-Log bleibt der Fehler sichtbar.
        log.exception("Unerwarteter Fehler", exc_info=exc)
        return _error("INTERNAL_ERROR", "Interner Fehler. Bitte später erneut versuchen.", status=500)

    prefix = "/api/v03"

    def model_call(session_id: str, operation: str, visit: UUID4 | None, **fields):
        """Leitet einen Aufruf mit Modellbedarf (Kundenrunde, Feedback) weiter.

        `request_access` ist eine Kontextvariable: Sie gilt nur für diesen einen Aufruf und
        Thread, so mischen sich Zugänge paralleler Besuche nicht.

        Vorher wird der Modellzugang des App-Besuchs geprüft und für genau diesen Aufruf
        gesetzt. Fehlt er, antwortet die API sofort mit `MODEL_UNAVAILABLE`, ohne den Kern
        zu verändern. Tests mit eigenem `core_builder` umgehen die Prüfung.
        """
        if core_builder is not build_web_core:
            return router.call(session_id, operation, **fields)
        router.core_for_session(session_id)
        access = access_store.get(str(visit) if visit else None)
        evaluation = operation == "request_feedback"
        if (access.evaluation if evaluation else access.customer) is None:
            reason = f"{access.provider.key_env} ist im Backend nicht eingerichtet."
            if visit:
                reason += " Öffne den Modellzugang und hinterlege einen Schlüssel."
            raise SessionError("MODEL_UNAVAILABLE", reason, retryable=False)
        token = request_access.set(access)
        try:
            return router.call(session_id, operation, **fields)
        finally:
            request_access.reset(token)

    @app.get(f"{prefix}/options")
    def get_options() -> dict:
        """Fälle, Schwierigkeiten, Modi und Bezeichnungen für Auswahl und Briefing."""
        return options()

    @app.get(prefix + "/scenario-variants/{scenario_id}")
    def get_scenario_variant(scenario_id: str, response: Response, focus: str | None = None,
                             exclude: str | None = None) -> dict:
        """Wählt eine Fallvariante passend zum Trainingsfokus; `exclude` erzwingt einen Wechsel."""
        response.headers["Cache-Control"] = "no-store"
        return choose_scenario_variant(scenario_id, focus=focus, exclude=exclude)

    @app.post(f"{prefix}/overall-feedback")
    def overall_feedback(body: OverallFeedbackBody) -> dict:
        """Verdichtet vorliegende Einzelbewertungen ohne neuen Modellaufruf."""
        return summarize_feedback([(exercise.training_mode, exercise.criteria) for exercise in body.exercises])

    @app.get(f"{prefix}/model-access")
    def get_model_access(visit: Annotated[UUID4, Header(alias=VISIT_HEADER)]) -> Response:
        """Status des Modellzugangs dieses App-Besuchs (ohne Key)."""
        status = access_store.get(str(visit)).public_status()
        return JSONResponse(status, headers={"Cache-Control": "no-store"})

    @app.post(f"{prefix}/model-access")
    def update_model_access(body: ModelAccessBody, visit: Annotated[UUID4, Header(alias=VISIT_HEADER)]) -> Response:
        """Prüft den gewählten Anbieter per Modellprobe und übernimmt ihn nur bei Erfolg."""
        key = body.api_key.get_secret_value() if body.api_key is not None else None
        access = access_store.verify(str(visit), body.provider, key)
        return JSONResponse(access.public_status(), headers={"Cache-Control": "no-store"})

    # Synchrone Endpunkte laufen in FastAPIs Threadpool: ein langer Feedbackaufruf blockiert
    # andere Sitzungen und GET-Abfragen nicht.
    @app.post(f"{prefix}/sessions", status_code=201)
    def start_session(body: StartBody, visit: Annotated[UUID4 | None, Header(alias=VISIT_HEADER)] = None) -> dict:
        """`start_session` des Fall-Orchestrators; merkt sich danach die Zuordnung der Sitzung."""
        core = router.core_for_scenario(body.scenario_id)
        if core_builder is build_web_core and visit is None:
            access = access_store.get(None)
            if access.customer is None:
                raise SessionError("MODEL_UNAVAILABLE",
                                   f"{access.provider.key_env} ist im Backend nicht eingerichtet.", retryable=False)
        view = core.start_session(**body.model_dump())
        router.remember(view["session_id"], body.scenario_id)
        return view

    @app.get(prefix + "/sessions/{session_id}")
    def get_session(session_id: str) -> dict:
        """Aktuelle `SessionView` (verlängert die Inaktivitätsfrist nicht)."""
        return router.call(session_id, "get_session")

    @app.post(prefix + "/sessions/{session_id}/turns")
    def submit_turn(session_id: str, body: TurnBody,
                    visit: Annotated[UUID4 | None, Header(alias=VISIT_HEADER)] = None) -> dict:
        """Ein Servicebeitrag; der Orchestrator holt genau eine Kundenantwort."""
        return model_call(session_id, "submit_turn", visit, **body.model_dump())

    @app.post(prefix + "/sessions/{session_id}/end")
    def end_conversation(session_id: str, body: EndBody) -> dict:
        """Gespräch beenden oder abbrechen (kein Modellaufruf)."""
        return router.call(session_id, "end_conversation", **body.model_dump())

    @app.post(prefix + "/sessions/{session_id}/feedback")
    def request_feedback(session_id: str, body: FeedbackBody,
                         visit: Annotated[UUID4 | None, Header(alias=VISIT_HEADER)] = None) -> dict:
        """Freiwilliges Feedback: Bewertungs- und Coach-Agent laufen nur auf diesen Abruf."""
        return model_call(session_id, "request_feedback", visit, **body.model_dump())

    @app.get(prefix + "/sessions/{session_id}/messages/{message_id}/speech")
    def speech(session_id: str, message_id: str) -> Response:
        """Audio einer vorhandenen Kundennachricht (Sprachmodus Stufe 2) oder `VOICE_UNAVAILABLE`."""
        # Sprachmodus Stufe 2 (docs/superpowers/specs/2026-12-03-stimme-stufe2-design.md): Audio nur
        # für vorhandene Kundennachrichten der Sitzung, nie für frei übergebenen Text. Den Text liefert
        # der Orchestrator (get_session verlängert die Inaktivitätsfrist nicht); Tonlage-Markierungen
        # übersetzt voice.py. Ohne Stimme liest das Frontend selbst vor.
        view = router.call(session_id, "get_session")
        message = next((m for m in view["messages"] if m["id"] == message_id and m["role"] == "customer"), None)
        if message is None:
            raise SessionError("VALIDATION_ERROR", "Keine Kundennachricht mit dieser ID.")
        # Erneutes Abspielen derselben Nachricht kommt aus dem Sitzungsspeicher (spart Credits).
        audio = router.cached_audio(session_id, message_id)
        if audio is None:
            audio = speaker(message["text"], view["scenario_id"])
            if not audio:
                return _error("VOICE_UNAVAILABLE", "Stimme gerade nicht verfügbar.", retryable=True, status=503)
            router.keep_audio(session_id, message_id, audio)
        # no-store: Browser und Proxys legen das Audio nicht ab; es lebt nur so lange wie die Sitzung.
        return Response(content=audio, media_type="audio/mpeg", headers={"Cache-Control": "no-store"})

    @app.delete(prefix + "/sessions/{session_id}", status_code=204)
    def discard_session(session_id: str) -> Response:
        """Verwirft die Sitzung im Orchestrator und im Routing („Neue Übung“)."""
        router.call(session_id, "discard_session")
        router.forget(session_id)
        return Response(status_code=204)

    return app


app = create_app()
