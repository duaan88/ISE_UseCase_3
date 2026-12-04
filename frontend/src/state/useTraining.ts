// Ablaufsteuerung der Oberfläche.
// Hält nur Anzeigezustand: welche Seite, welche Auswahl, letzte SessionView, laufende Aktion und
// Fehler. Ob eine Aktion erlaubt ist, wie das Gespräch endet und was im Feedback steht, entscheidet
// allein der Orchestrator; dieser Hook ruft dafür ausschließlich den ApiClient auf.

import { useCallback, useEffect, useRef, useState } from 'react'
import { ApiClient, ApiError } from '../api/client'
import type { ErrorCode, Options, RatedExercise, ScenarioVariant, SessionView, TrainingMode } from '../api/types'
import { useLearningProfile } from './useLearningProfile'
import { groupOf, pickVariant } from '../scenarios'
import { keepPendingAfter, newRequestId, requestIdFor, signatureOf, type PendingAction } from './requests'

export type Screen = 'start' | 'select' | 'briefing' | 'session' | 'overall' | 'profile'
export type Operation = 'start' | 'turn' | 'end' | 'feedback' | 'variant'

export interface Selection {
  /** Gewählter vorhandener Fall. Bei einer vorbereiteten Variante hat der Start eine eigene Fall-ID. */
  scenarioId: string
  preset: string
  mode: TrainingMode
  focus?: string
  variant?: ScenarioVariant
  /** Modus kam von der Startseite (Figma 05 → 08f/08g): Das Briefing zeigt nur diesen Modus. */
  modeLocked?: boolean
}

export interface UiError {
  operation: Operation | 'options' | 'discard'
  code: ErrorCode
  message: string
  retryable: boolean
}

/** Abfrageintervall, falls die Antwort auf den Feedbackaufruf verloren ging (Status „running“). */
const FEEDBACK_POLL_MS = 3000

/**
 * React-Hook mit dem gesamten Anzeigezustand und allen Nutzeraktionen
 * (Fall wählen, starten, Runde senden, beenden, Feedback, Neue Übung).
 * Fehler landen als `UiError` im Zustand und werden nie als Ausnahme geworfen.
 */
export function useTraining(api: ApiClient) {
  const [options, setOptions] = useState<Options | null>(null)
  const [screen, setScreen] = useState<Screen>('start')
  const [selection, setSelection] = useState<Selection>({ scenarioId: '', preset: 'medium', mode: 'training' })
  const [view, setViewState] = useState<SessionView | null>(null)
  const [sessionVariant, setSessionVariant] = useState<ScenarioVariant>()
  // Nur Kriterien und Stufen dieses Besuchs behalten. Die Sitzungs-ID verhindert Doppelzählung.
  const [ratedExercises, setRatedExercises] = useState<ReadonlyMap<string, RatedExercise>>(new Map())
  const seenRatings = useRef(new Set<string>())
  const profile = useLearningProfile()
  const { record } = profile
  const [busy, setBusy] = useState<Operation | null>(null)
  const [error, setError] = useState<UiError | null>(null)
  const [startedAt, setStartedAt] = useState<number | null>(null)
  const [endedAt, setEndedAt] = useState<number | null>(null)
  // Letzte fehlgeschlagene Runde, damit „Erneut versuchen“ denselben Beitrag sendet.
  const [lastTurnText, setLastTurnText] = useState<string | null>(null)

  const viewRef = useRef<SessionView | null>(null)
  const pendingRef = useRef<PendingAction | null>(null)

  // Neue SessionView übernehmen. Liegt erstmals ein fertiges Feedback vor, zählt die Übung für
  // Gesamtfeedback und (falls eingewilligt) Lernprofil, aber nur mit Kriterien und Stufen.
  const setView = useCallback((next: SessionView | null) => {
    viewRef.current = next
    setViewState(next)
    if (next?.status === 'completed' && next.feedback_status === 'ready'
      && next.feedback && next.feedback.snapshot_version === next.snapshot_version && next.feedback.criteria.length
      && !seenRatings.current.has(next.session_id)) {
      seenRatings.current.add(next.session_id)
      const exercise = {
        training_mode: next.training_mode,
        criteria: Object.fromEntries(next.feedback.criteria.map(({ criterion_id, level }) => [criterion_id, level])),
      }
      setRatedExercises((previous) => new Map(previous).set(next.session_id, exercise))
      record(exercise)
    }
    // Gesprächsdauer nur für die Anzeige: Ende merken, sobald der Orchestrator das Gespräch schließt.
    if (next && next.status !== 'active') setEndedAt((prev) => prev ?? Date.now())
  }, [record])

  // Auswahl und Anzeigenamen einmal laden (GET /options). Die Namen kommen unverändert aus dem
  // Backend (scenarios_v03), damit Web und Streamlit dieselben Bezeichnungen zeigen.
  const loadOptions = useCallback(async () => {
    try {
      setOptions(await api.getOptions())
      setError(null)
    } catch (e) {
      setError(toUiError('options', e))
    }
  }, [api])

  // Daten vom Backend holen ist ein externer Effekt; einmal beim Laden der Oberfläche.
  useEffect(() => { void loadOptions() }, [loadOptions])

  const resetSession = useCallback(() => {
    pendingRef.current = null
    setView(null)
    setSessionVariant(undefined)
    setStartedAt(null)
    setEndedAt(null)
    setLastTurnText(null)
    setBusy(null)
  }, [setView])

  /** Führt eine Aktion auf der aktuellen Sitzung aus; Fehler landen in `error`, nie als Ausnahme. */
  const act = useCallback(async (operation: Operation, fields: unknown,
    call: (session: SessionView, requestId: string) => Promise<SessionView>): Promise<SessionView | null> => {
    const current = viewRef.current
    if (!current) return null
    // Gleiche Aktion auf gleicher Version → gleiche request_id; so bleibt ein Neuversuch idempotent.
    const pending = requestIdFor(pendingRef.current, signatureOf(current.session_id, current.version, operation, fields))
    pendingRef.current = pending
    setBusy(operation)
    setError(null)
    try {
      const next = await call(current, pending.requestId)
      pendingRef.current = null
      setView(next)
      return next
    } catch (e) {
      const uiError = toUiError(operation, e)
      if (!keepPendingAfter(operation, uiError.code)) pendingRef.current = null
      if (e instanceof ApiError && e.current) setView(e.current)
      if (uiError.code === 'SESSION_NOT_FOUND') resetSession()
      setError(uiError)
      return null
    } finally {
      setBusy(null)
    }
  }, [resetSession, setView])

  /**
   * Szenario-Karte gewählt (Figma 06): Eine zufällige Persona-Variante der Karte wird der Fall
   * („Bei jedem Start erwartet dich ein neuer Fall“). Wer anruft, zeigt erst das Gespräch.
   */
  const chooseScenario = useCallback((scenarioId: string, focus?: string) => {
    const group = groupOf(options, scenarioId)
    // Karten mit `starts_with_main` beginnen immer mit dem Hauptfall (Claudia Meier, Figma 13).
    const chosen = !focus && group ? (group.main.starts_with_main ? group.main.scenario_id : pickVariant(group)) : scenarioId
    setSelection(({ mode, preset, modeLocked }) => ({ mode, preset, modeLocked, scenarioId: chosen, focus }))
    setError(null)
    setScreen('briefing')
  }, [options])

  /** Briefing „Anderer Fall“ (Figma 08): andere Variante derselben Karte. */
  const otherCase = useCallback(() => {
    setSelection((s) => {
      const group = groupOf(options, s.scenarioId)
      return group ? { ...s, scenarioId: pickVariant(group, s.scenarioId) } : s
    })
  }, [options])

  /** Startseite (Figma 05): Modus vorwählen, dann Fall wählen. */
  const chooseMode = useCallback((mode: TrainingMode) => {
    setSelection((s) => ({ ...s, mode, modeLocked: true }))
    setError(null)
    setScreen('select')
  }, [])

  const goHome = useCallback(() => {
    setError(null)
    setScreen('start')
  }, [])

  const setPreset = useCallback((preset: string) => setSelection((s) => ({ ...s, preset })), [])
  const setMode = useCallback((mode: TrainingMode) => setSelection((s) => ({ ...s, mode })), [])
  const setVariant = useCallback((variant?: ScenarioVariant) => {
    setSelection((s) => ({ ...s, variant }))
    setError(null)
  }, [])

  // --- Aktionen auf der Sitzung (alle über den Orchestrator) ---

  /** Startet eine neue Sitzung mit der aktuellen oder übergebenen Auswahl. */
  const start = useCallback(async (override?: Selection) => {
    const chosen = override ?? selection
    setBusy('start')
    setError(null)
    try {
      // Jeder neue Start bekommt eine neue request_id (API.md, „Bekannte Grenze“).
      const started = await api.startSession({
        request_id: newRequestId(), scenario_id: chosen.variant?.scenario_id ?? chosen.scenarioId,
        difficulty_preset: chosen.preset, training_mode: chosen.mode,
      })
      resetSession()
      setSessionVariant(chosen.variant)
      setView(started)
      setStartedAt(Date.now())
      setScreen('session')
    } catch (e) {
      setError(toUiError('start', e))
    } finally {
      setBusy(null)
    }
  }, [api, resetSession, selection, setView])

  /** Sendet einen Servicebeitrag; liefert `true`, wenn der Orchestrator die Runde bestätigt hat. */
  const sendTurn = useCallback(async (text: string) => {
    setLastTurnText(text)
    const next = await act('turn', text, (s, id) => api.submitTurn(s.session_id, s.version, id, text))
    if (next) setLastTurnText(null)
    return next !== null
  }, [act, api])

  /** Fordert das freiwillige Feedback an; bei verlorener Antwort wird der Status abgefragt. */
  const requestFeedback = useCallback(async () => {
    const next = await act('feedback', null, (s, id) => api.requestFeedback(s.session_id, s.version, id))
    if (next || !viewRef.current) return
    // Antwort verloren, Bewertung läuft aber womöglich weiter: Status abfragen statt neu anstoßen.
    let current = viewRef.current
    while (current && current.feedback_status === 'running') {
      await new Promise((r) => setTimeout(r, FEEDBACK_POLL_MS))
      try {
        current = await api.getSession(current.session_id)
        setView(current)
      } catch (e) {
        setError(toUiError('feedback', e))
        if (e instanceof ApiError && e.code === 'SESSION_NOT_FOUND') resetSession()
        return
      }
    }
    if (current?.feedback_status === 'ready') setError(null)
  }, [act, api, resetSession, setView])

  /** Beenden; mit `withFeedback` danach als eigener Aufruf das freiwillige Feedback (W5). */
  const finish = useCallback(async (withFeedback: boolean) => {
    const ended = await act('end', 'finish', (s, id) => api.endConversation(s.session_id, s.version, id, 'finish'))
    if (ended && withFeedback && ended.snapshot_version !== null) await requestFeedback()
  }, [act, api, requestFeedback])

  const abort = useCallback(async () => {
    await act('end', 'abort', (s, id) => api.endConversation(s.session_id, s.version, id, 'abort'))
  }, [act, api])

  /** „Erneut versuchen“ für die zuletzt fehlgeschlagene Aktion. */
  const retry = useCallback(async () => {
    if (!error) return
    if (error.operation === 'turn' && lastTurnText !== null) return sendTurn(lastTurnText)
    else if (error.operation === 'feedback') await requestFeedback()
    else if (error.operation === 'start') await start()
    else if (error.operation === 'options') await loadOptions()
  }, [error, lastTurnText, loadOptions, requestFeedback, sendTurn, start])

  // --- Sitzung verlassen: Der Verlauf wird im Backend gelöscht (keine Speicherung) ---

  /** Verwirft die Sitzung im Backend und leert den lokalen Gesprächszustand. */
  const discard = useCallback(async () => {
    const current = viewRef.current
    if (current) {
      // Verwerfen ist Aufräumen: Schlägt es fehl, läuft die Sitzung nach 30 min ohnehin ab.
      await api.discardSession(current.session_id).catch(() => undefined)
    }
    resetSession()
  }, [api, resetSession])

  /** „Neue Übung“: Sitzung verwerfen, zurück zur Fallwahl. */
  const newExercise = useCallback(async () => {
    await discard()
    setError(null)
    setScreen('select')
  }, [discard])

  /** „Erneut üben“: gleicher Fall mit gleichen Einstellungen, neue Sitzung. */
  const repeatExercise = useCallback(async () => {
    const current = viewRef.current
    const again: Selection = current
      ? { scenarioId: sessionVariant?.template_id ?? current.scenario_id, variant: sessionVariant,
          preset: current.difficulty.preset, mode: current.training_mode, modeLocked: selection.modeLocked }
      : selection
    await discard()
    setSelection(again)
    await start(again)
  }, [discard, selection, sessionVariant, start])

  /** Feedback „Neue Variante“ (Figma 19): neue Variante mit gleichen Einstellungen vorbereiten. */
  const newVariant = useCallback(async () => {
    const current = viewRef.current
    if (!current) return
    const scenarioId = sessionVariant?.template_id ?? current.scenario_id
    const group = groupOf(options, scenarioId)
    const template = group?.main ?? options?.scenarios.find((s) => s.scenario_id === scenarioId)
    const focus = sessionVariant?.criterion_id ?? selection.focus
    const next: Selection = {
      scenarioId: group ? pickVariant(group, scenarioId) : scenarioId,
      preset: current.difficulty.preset, mode: current.training_mode, focus, modeLocked: selection.modeLocked,
    }
    if (template?.supports_variants) {
      setBusy('variant')
      setError(null)
      try {
        next.variant = await api.getScenarioVariant(template.scenario_id, focus, sessionVariant?.scenario_id)
        await discard()
        setSelection(next)
        setScreen('briefing')
      } catch (e) {
        setError(toUiError('variant', e))
      } finally {
        setBusy(null)
      }
      return
    }
    await discard()
    setSelection(next)
    await start(next)
  }, [api, discard, options, selection.focus, selection.modeLocked, sessionVariant, start])

  /** Feedback „Zum Dashboard“ (Figma 19): Sitzung verwerfen, zurück zur Startseite. */
  const closeToStart = useCallback(async () => {
    await discard()
    setError(null)
    setScreen('start')
  }, [discard])

  /** „Abbrechen“ im Verbindungsaufbau (Figma 12): Sitzung verwerfen, zurück ins Briefing mit gleicher Auswahl. */
  const cancelConnect = useCallback(async () => {
    await discard()
    setError(null)
    setScreen('briefing')
  }, [discard])

  const backToSelect = useCallback(() => {
    setError(null)
    setScreen('select')
  }, [])

  /** Navigation „Szenarien“ (Figma 06): freie Fallwahl, im Briefing sind beide Modi wählbar (Figma 08/08b). */
  const openScenarios = useCallback(() => {
    setSelection((s) => ({ ...s, modeLocked: false }))
    setError(null)
    setScreen('select')
  }, [])

  const openOverall = () => setScreen('overall')
  const openProfile = () => setScreen('profile')
  const closeOverall = () => setScreen(viewRef.current?.feedback_status === 'ready' ? 'session' : 'select')
  // Pause im Training (Figma 16): Die angehaltene Zeit zählt nicht zur Gesprächsdauer. Reine Anzeige,
  // der Orchestrator kennt keine Uhr pro Runde.
  const excludePause = (ms: number) => setStartedAt((prev) => (prev === null ? prev : prev + ms))

  return {
    options, screen, selection, view, sessionVariant, busy, error, startedAt, endedAt, ratedExercises, profile,
    chooseScenario, otherCase, newVariant, closeToStart, chooseMode, goHome, setPreset, setMode, setVariant, start, sendTurn, finish, abort, requestFeedback,
    retry, newExercise, repeatExercise, cancelConnect, backToSelect, openScenarios, openOverall, openProfile, closeOverall, excludePause,
    dismissError: () => setError(null),
  }
}

export type Training = ReturnType<typeof useTraining>

/** Übersetzt jede Ausnahme in einen anzeigbaren Fehler; Unbekanntes wird `INTERNAL_ERROR`. */
function toUiError(operation: UiError['operation'], e: unknown): UiError {
  if (e instanceof ApiError) return { operation, code: e.code, message: e.message, retryable: e.retryable }
  return { operation, code: 'INTERNAL_ERROR', message: 'Unerwarteter Fehler in der Oberfläche.', retryable: false }
}
