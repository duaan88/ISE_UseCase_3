"""Streamlit-Oberfläche (Bereich B): anonymer Textablauf nach Vertrag v0.3, Ausweich-Demo zur Web-App.

Rolle in der Architektur: dünner Client ohne Fachlogik. Die App ruft nur die Vertragsmethoden
des Orchestrators auf (Start, Zug, Beenden, Feedback, Verwerfen) und zeigt `SessionView` an.
Den Kern baut `core_factory.py`; das feste Testgespräch kommt aus `fixture_v03.py`.
Der Verlauf lebt nur in `st.session_state`, also nur in der laufenden Browser-Sitzung.
"""

from hashlib import sha256
import importlib.util
from uuid import uuid4
from time import perf_counter

import streamlit as st

# Sprachmodus am Rand: voice.py spricht Kundentexte und erkennt Aufnahmen.
import voice

# Bezeichnungen und Fallbezüge kommen aus Fall- bzw. Bewertungsmodul, damit Streamlit und
# Web-Frontend dieselben Namen zeigen und hier keine Fall-IDs fest eingebaut sind.
from evaluation_v03 import CRITERION_LABELS as CRITERIA, CRITICAL_RULES
from fixture_v03 import LABELS, SCENARIO_ID as FIXTURE_SCENARIO_ID, FixtureOrchestrator, load_fixture
from llm_client import Blablador, Groq
from scenarios_v03 import (
    DIFFICULTY_LABELS as PRESETS, DIMENSION_LABELS as DIMENSIONS, TRAINING_MODE_LABELS as MODES,
    critical_rule, scenario_options,
)


# Ohne diese Module (z. B. in einer reinen B-Umgebung) bietet die App nur das Testgespräch an.
CORE_MODULES = ("orchestrator_v03", "customer_v03", "scenarios_v03", "contract_v03", "core_factory")
PRIVACY_NOTE = ("Aufnahmen werden zur Erkennung und Kundentexte zur Sprachausgabe an ElevenLabs gesendet; "
                "beides wird nicht gespeichert. Bitte nur fiktive Angaben sprechen.")


# --- Sprachmodus ---
# Streamlit lädt nach jeder Aktion neu. Deshalb merkt sich die App, welche Kundennachricht
# schon gesprochen und welche Aufnahme schon erkannt wurde. Fällt die Stimme aus, bleibt
# der Text-Chat vollständig nutzbar.

def voice_offer(mode, sample):
    """Sprachschalter anbieten, wenn Stimme möglich ist; sonst Hinweis auf den Text-Chat."""
    if mode == "Testgespräch":
        # Stufe 1 der Abgabe: beigelegte Aufnahmen, kein Key und kein Mikrofon nötig.
        available = voice.fixture_audio(sample["id"], sample["messages"][0]["id"]) is not None
        note = "Beigelegte Aufnahmen der Kundenantworten. Antworten weiter per Text."
    else:
        available = voice.voice_available()
        note = PRIVACY_NOTE
    if not available:
        st.caption("Sprachmodus nicht eingerichtet – Text-Chat aktiv")
        return False
    enabled = st.toggle("Sprachmodus")
    st.caption(note)
    return enabled


def speak_latest(state, view):
    """Spielt die neueste Kundennachricht genau einmal automatisch ab."""
    latest = next((m for m in reversed(view["messages"]) if m["role"] == "customer"), None)
    if latest is None:
        return
    autoplay = latest["id"] != state.get("spoken_message_id")
    if autoplay:
        state.last_audio = (voice.fixture_audio(state.fixture, latest["id"]) if state.fixture_mode
                            else voice.speak(latest["text"], view["scenario_id"]))
        state.spoken_message_id = latest["id"]
    if state.get("last_audio"):
        # Nach dem Neuladen bleibt der Player zum erneuten Anhören, ohne Autoplay.
        st.audio(state.last_audio, format="audio/mpeg", autoplay=autoplay)
        if autoplay:
            st.caption("spricht")
    else:
        st.caption("Stimme gerade nicht verfügbar")


def apply_recording(state, audio):
    """Neue Aufnahme einmal erkennen und ins Antwortfeld legen; liefert eine Warnung oder None."""
    digest = sha256(audio).hexdigest()
    if digest == state.get("last_recording"):
        return None
    state["last_recording"] = digest
    try:
        state["draft"] = voice.transcribe(audio)
    except voice.VoiceError as exc:
        return str(exc)
    return None


def model_api_key(state, provider):
    """Merkt sich den Modellzugang getrennt vom Widget und von der Übung.

    Der Key liegt nur in der Streamlit-Sitzung (Arbeitsspeicher) und wird nie angezeigt.
    """
    keys = state.setdefault("model_api_keys", {})
    provider_id = provider.key_env
    saved = keys.get(provider_id, "")
    editing = state.get("editing_api_key") == provider_id
    if saved and not editing:
        st.caption("API-Key für diese App-Sitzung gespeichert.")
        if st.button("API-Key ändern"):
            state.editing_api_key = provider_id
            st.rerun()
        return saved

    entered = st.text_input("Neuer API-Key" if editing else "API-Key",
                            type="password", key=f"input_{provider_id}").strip()
    if entered:
        keys[provider_id] = entered
        state.pop("editing_api_key", None)
        st.rerun()
    st.caption("Gib deinen API-Key ein und bestätige mit Enter.")
    if editing and st.button("Änderung abbrechen"):
        state.pop("editing_api_key", None)
        st.rerun()
    return ""


def start_form(state):
    """Startseite: Ablauf, Modellzugang, Fall, Schwierigkeit und Modus wählen, dann die Übung starten."""
    has_core = all(importlib.util.find_spec(name) for name in CORE_MODULES)
    modes = ["Testgespräch"]
    if has_core:
        modes.extend(["Gesprächskern", "Live-Gespräch"])
    mode = st.radio("Ablauf", modes, horizontal=True)
    can_start = True
    if mode == "Testgespräch":
        title = scenario_options()[FIXTURE_SCENARIO_ID]
        fixture = st.selectbox(f"Testgespräch für „{title}“", LABELS,
                               format_func=LABELS.__getitem__)
        sample = {**load_fixture(fixture), "id": fixture}
        scenario_id = sample["scenario_id"]
        preset = sample["difficulty"]["preset"]
        training_mode = sample["training_mode"]
        st.caption("Feste Kundenantworten und nachgebildete Bewertung. Es werden keine Modellanfragen gesendet.")
    else:
        providers = {provider.provider_name: provider for provider in (Blablador, Groq)}
        last_provider = state.get("last_model_provider", "Blablador")
        selected = st.selectbox("Modellanbieter", providers, index=list(providers).index(last_provider),
                                key="model_provider")
        state.last_model_provider = selected
        provider = providers[selected]
        key = model_api_key(state, provider)
        can_start = bool(key)
        options = scenario_options(demo_only=True)
        scenario_id = st.selectbox("Übungsfall", list(options), format_func=options.__getitem__)
        title = options[scenario_id]
        preset = st.selectbox("Schwierigkeit", PRESETS, index=1, format_func=PRESETS.__getitem__)
        training_mode = st.radio("Übungsmodus", MODES, horizontal=True, format_func=MODES.__getitem__)
        if mode == "Live-Gespräch":
            st.caption(f"{provider.provider_name} erzeugt Kundenantworten und auf Wunsch das Feedback. "
                       "Nur fiktive Angaben eingeben.")
        else:
            st.caption("Lokales Kundenmodell. Erst bei angefordertem Feedback wird das fiktive Gespräch "
                       f"an {provider.provider_name} gesendet.")
        sample = None
    voice_mode = voice_offer(mode, sample)

    if not st.button("Übung starten", type="primary", disabled=not can_start):
        return
    if mode == "Testgespräch":
        core = FixtureOrchestrator(fixture)
    else:
        # Zusammenbau von Orchestrator und Agenten liegt zentral in core_factory (auch für die API).
        from core_factory import build_provider_core

        core = build_provider_core(provider, key, scenario_id=scenario_id, live_customer=mode == "Live-Gespräch")
    try:
        view = core.start_session(
            contract_version="0.3", request_id=uuid4().hex, scenario_id=scenario_id,
            difficulty_preset=preset, usage_mode="anonymous", training_mode=training_mode,
            coach_enabled=False, profile_id=None, consent_to_store=False,
        )
    except Exception as exc:
        report_error(state, exc)
        st.rerun()
    state.update(core=core, view=view, scenario_title=title,
                 fixture_mode=mode == "Testgespräch", reset_draft=True,
                 fixture=fixture if mode == "Testgespräch" else None, voice_mode=voice_mode,
                 spoken_message_id=None, last_audio=None, last_recording=None)
    st.rerun()


def report_error(state, error):
    """Übernimmt einen Vertragsfehler (Meldung, ggf. `current`) in den Zustand; andere Fehler laufen weiter."""
    to_dict = getattr(error, "to_dict", None)
    if not callable(to_dict):
        raise error
    details = to_dict()
    current = getattr(error, "current", None)
    if current is not None:
        state.view = current
    if details.get("code") == "SESSION_NOT_FOUND":
        state.pop("view", None)
        state.pop("core", None)
        state["reset_draft"] = True
    state.error = details.get("message") or "Die Aktion konnte nicht ausgeführt werden."


def act(state, operation, **fields):
    """Führt eine Orchestrator-Aktion aus; eine Wiederholung derselben Aktion nutzt dieselbe `request_id`.

    So erzeugt ein erneuter Klick nach `MODEL_UNAVAILABLE` keine doppelte Runde. Bei
    `VERSION_CONFLICT` oder verschwundener Sitzung wird die gemerkte ID verworfen.
    """
    view = state.view
    signature = (view["session_id"], view["version"], operation, fields)
    previous = state.get("pending_action")
    if previous is None or previous[0] != signature:
        state.pending_action = (signature, uuid4().hex)
    started = perf_counter()
    try:
        state.view = getattr(state.core, operation)(
            view["session_id"], expected_version=view["version"], request_id=state.pending_action[1], **fields)
    except Exception as exc:
        report_error(state, exc)
        if operation == "request_feedback" or exc.to_dict()["code"] in ("SESSION_NOT_FOUND", "VERSION_CONFLICT"):
            state.pop("pending_action", None)
    else:
        state.pop("pending_action", None)
        if operation in ("submit_turn", "request_feedback"):
            state[operation + "_seconds"] = perf_counter() - started
        if operation in ("submit_turn", "end_conversation"):
            state.reset_draft = True
    st.rerun()


def evidence_rows(evidence, messages):
    """Zeigt Belege mit Runde, Nachrichten-ID und Originalzitat."""
    for item in evidence:
        message = messages[item["message_id"]]
        help_label = " · mit Coach-Hilfe" if item["assisted"] else ""
        st.caption(f"Runde {message['turn']} · {item['message_id']}{help_label}")
        st.text(item["quote"])


def render_feedback(report, messages):
    """Zeigt das geprüfte Feedback: kritische Befunde, Kriterien, Stärken, Verbesserungen und Coach."""
    st.header("Feedback zur Übung")
    st.caption(f"Rubrik {report['rubric_version']} · Gesprächsversion {report['snapshot_version']}")
    st.subheader("Kritische Befunde")
    if report["critical_findings"]:
        for finding in report["critical_findings"]:
            rule = CRITICAL_RULES.get(finding["rule_id"], {})
            st.write(rule.get("label", finding["rule_id"]))
            st.text(finding["reason"])
            evidence_rows(finding["evidence"], messages)
    else:
        # Ob der Fall eine kritische Regel hat, steht auf der Fallkarte.
        rule_id = critical_rule(st.session_state.view["scenario_id"])
        st.caption(CRITICAL_RULES[rule_id]["none_found"] if rule_id in CRITICAL_RULES else
                   "Für diesen Fall ist keine kritische Prüfregel hinterlegt.")
    st.subheader("Kriterienbewertung")
    for item in report["criteria"]:
        st.write(CRITERIA.get(item["criterion_id"], item["criterion_id"]), "·", item["level"])
        st.text(item["rationale"])
        evidence_rows(item["evidence"], messages)
    for key, heading in (("strengths", "Stärken"), ("improvements", "Verbesserungsvorschläge")):
        if report[key]:
            st.subheader(heading)
            for item in report[key]:
                st.caption(CRITERIA.get(item["criterion_id"], item["criterion_id"]))
                st.text(item["text"])
                evidence_rows(item["evidence"], messages)
    if report["next_practice"]:
        st.subheader("Nächster Übungsschritt")
        st.text(report["next_practice"])
    # Coach-Agent: nur, wenn ein geprüftes Coaching vorliegt.
    if coaching := report.get("coaching"):
        st.subheader("Coach: Übungstipp")
        st.caption(CRITERIA.get(coaching["criterion_id"], coaching["criterion_id"]))
        st.text(coaching["tip"])
        st.caption("Beispielformulierung")
        st.text(coaching["example"])


@st.fragment(run_every=1.0)
def wait_for_feedback(state, session_id):
    """Aktualisiert einen laufenden Abruf, ohne einen zweiten anzustoßen."""
    try:
        current = state.core.get_session(session_id)
    except Exception as exc:
        report_error(state, exc)
    else:
        if current["feedback_status"] == "running":
            st.info("Feedback wird erstellt.")
            return
    st.rerun()


def render_session(state):
    """Gesprächsansicht mit Verlauf, Eingabe, Abschluss und Feedbackabruf."""
    try:
        view = state.core.get_session(state.view["session_id"])
    except Exception as exc:
        report_error(state, exc)
        st.rerun()
    state.view = view
    difficulty = view["difficulty"]
    st.subheader(state.scenario_title)
    if not state.fixture_mode:
        for operation, label in (("submit_turn", "Letzte Gesprächsrunde"), ("request_feedback", "Bewertung")):
            if (seconds := state.get(operation + "_seconds")) is not None:
                st.caption(f"{label} · {seconds:.1f} s")
    st.caption(("Testgespräch · " if state.fixture_mode else "") +
               MODES[view["training_mode"]])
    with st.expander(f"Szenarioschwierigkeit · {PRESETS[difficulty['preset']]}"):
        for key, label in DIMENSIONS.items():
            st.write(f"{label} · {difficulty[key]} von 3")
    messages = {message["id"]: message for message in view["messages"]}
    for message in messages.values():
        is_trainee = message["role"] == "trainee"
        with st.chat_message("user" if is_trainee else "assistant",
                             avatar="👤" if is_trainee else "☎️"):
            st.caption("Servicekraft" if is_trainee else "Kunde")
            st.text(message["text"])
    if state.get("voice_mode"):
        speak_latest(state, view)

    # --- Laufendes Gespräch: Eingabe, Beenden, Abbrechen ---
    if view["status"] == "active":
        if state.fixture_mode:
            # Im festen Testgespräch akzeptiert der Orchestrator nur die Beispielantwort.
            if (sample := state.core.next_sample()) is not None:
                st.caption("Beispielantwort für diese Runde")
                st.text(sample)
                if st.button("Beispielantwort senden", type="primary"):
                    act(state, "submit_turn", text=sample)
        else:
            if state.get("voice_mode"):
                # Vor dem Formular, damit die Erkennung das Antwortfeld noch füllen darf.
                st.caption("hört zu – Antwort sprechen, Text prüfen, dann senden")
                recording = st.audio_input("Antwort sprechen")
                if recording is not None and (warning := apply_recording(state, recording.getvalue())):
                    st.warning(warning)
            if not messages:
                st.caption("Begrüße die Kundin oder den Kunden und stelle dich vor.")
            with st.form("turn"):
                text = st.text_area("Deine Antwort", key="draft", max_chars=2000)
                send = st.form_submit_button("Antwort senden", type="primary")
            if send:
                if not text.strip():
                    st.warning("Gib eine Antwort ein.")
                else:
                    with st.spinner("denkt nach …"):
                        act(state, "submit_turn", text=text.strip())
        finish, abort = st.columns(2)
        if finish.button("Gespräch beenden"):
            act(state, "end_conversation", action="finish")
        if abort.button("Übung abbrechen"):
            act(state, "end_conversation", action="abort")
        return

    # --- Beendete Übung: freiwilliges Feedback, dann „Neue Übung“ (verwirft die Sitzung) ---
    st.write("Übung abgebrochen." if view["status"] == "aborted" else "Gespräch beendet.")
    if view["status"] == "completed" and view["snapshot_version"] is not None:
        status = view["feedback_status"]
        if status == "ready":
            render_feedback(view["feedback"], messages)
        elif status == "running":
            wait_for_feedback(state, view["session_id"])
        elif st.button("Feedback erneut versuchen" if status == "failed" else "Feedback ansehen", type="primary"):
            with st.spinner("Feedback wird erstellt …"):
                act(state, "request_feedback")
    elif view["status"] == "completed":
        st.caption("Für Feedback ist mindestens eine bestätigte Serviceantwort nötig.")

    if st.button("Neue Übung"):
        try:
            state.core.discard_session(view["session_id"])
        except Exception as exc:
            report_error(state, exc)
        else:
            state.pop("view", None)
            state.pop("core", None)
            state.reset_draft = True
        st.rerun()


def main():
    """Einstieg der Streamlit-App: Fehler anzeigen, dann Gespräch oder Startformular."""
    st.set_page_config(page_title="ISE Telefontraining", page_icon="☎️")
    st.title("Telefontraining")
    st.caption("Anonyme Textübung mit fiktiven Fällen · kein Lernprofil")
    state = st.session_state
    if state.pop("reset_draft", False):
        # Den leeren Wert beim nächsten Rendern ausdrücklich an das Formular senden.
        state["draft"] = ""
    if error := state.pop("error", None):
        st.error(error)
    if "view" in state:
        render_session(state)
    else:
        for key in ("pending_action", "submit_turn_seconds", "request_feedback_seconds"):
            state.pop(key, None)
        start_form(state)


if __name__ == "__main__":
    main()
