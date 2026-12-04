// Screen „Gespräch“ nach dem überarbeiteten Figma v6 (Stand 03.12.): Training (Figma 13, 278:3488) mit
// Leitfaden links, Avatar mit Stimmung in der Mitte und Personenakte/Verlauf rechts; Simulation (Figma 14,
// 278:3154) mit Atem-Kreis und Akte-Leiste. Beenden-Dialog (17/17b), Ende-Overlays „hat aufgelegt“ (17c/17f),
// „hat sich verabschiedet“ (17d), „automatisch beendet“ (17e), „Erst auflegen“ (13f), Fehlerdialog (15)
// und Abschlusskarte. Alle Zustände (status, end_reason, feedback_status) kommen aus der SessionView;
// die Oberfläche entscheidet nur, wie sie angezeigt werden.
// Sprachmodus Stufe 1 (src/voice): Mikrofon füllt das Textfeld (W9, Figma 13/13c), Kundenantworten
// werden auf Wunsch vorgelesen; Zustände „hört zu“, „denkt nach“, „spricht“. Text bleibt immer möglich.
// Die Texteingabe bleibt zusätzlich zum Mikrofon (MUST, Text-Fallback), auch wenn Figma nur Sprache zeigt.

import { useCallback, useEffect, useEffectEvent, useRef, useState, type FormEvent, type KeyboardEvent } from 'react'
import atemKreis from '../assets/figma/atem-kreis.svg'
import glow from '../assets/figma/buehne-glow.svg'
import dotRed from '../assets/figma/dot-red.svg'
import iconCheckGreen from '../assets/figma/icon-check-green.svg'
import iconClock from '../assets/figma/icon-clock.svg'
import iconHome from '../assets/figma/icon-home.svg'
import iconMicRed from '../assets/figma/icon-mic-red.svg'
import iconMic from '../assets/figma/icon-mic.svg'
import iconPhoneOffRed28 from '../assets/figma/icon-phone-off-red-28.svg'
import iconPhoneOffRed from '../assets/figma/icon-phone-off-red.svg'
import iconPhoneOff from '../assets/figma/icon-phone-off.svg'
import iconPause from '../assets/figma/icon-pause.svg'
import iconPlayWhite from '../assets/figma/icon-play-white.svg'
import iconRefreshWhite from '../assets/figma/icon-refresh-white.svg'
import logo from '../assets/figma/logo-allianz.svg'
import mitarbeiter from '../assets/figma/person-mitarbeiter-leer.png'
import type { Message, SessionView } from '../api/types'
import { END_REASON_TEXT, formatDuration } from '../format'
import { Button, Dialog } from '../components/ui'
import { anredeDativ, kundeText, personaFor, personaImage, personaInitials, type Persona } from '../personas'
import { groupOf } from '../scenarios'
import type { Training } from '../state/useTraining'
import { recognitionCtor } from '../voice/speech'
import { useVoice, type MicState } from '../voice/useVoice'
import { speechUrl, type ApiClient } from '../api/client'
import { FeedbackLoading, FeedbackScreen } from './FeedbackScreen'
import { moodBackground } from './mood'
import { GuidePanel, MoodChip, RightPanel } from './SessionPanels'
import { ModelAccessDialog } from './ModelAccessDialog'
import './session.css'

/** Sekunden bis zum einzigen automatischen Neuversuch nach einem Modellfehler (W6). */
const AUTO_RETRY_SECONDS = 10
const GREETING_HINT = 'Begrüße die Kundin oder den Kunden und stelle dich vor.'

/**
 * Gesprächs-Screen: wählt nach `status` und `feedback_status` der SessionView zwischen
 * laufendem Gespräch, Ladekarte und Auswertung. Die Zustände setzt allein der Orchestrator.
 */
export function SessionScreen({ api, t }: { api: ApiClient; t: Training }) {
  const view = t.view
  // Sitzung nicht mehr vorhanden (abgelaufen oder Server neu gestartet): nur noch „Neue Übung“.
  if (!view) {
    return (
      <Dialog open title="Übung nicht mehr verfügbar" image={mitarbeiter}
        actions={<Button onClick={() => void t.newExercise()}>Neue Übung</Button>}>
        {t.error?.message ?? 'Die Sitzung wurde nicht gefunden.'} Gespräche werden nach 30 Minuten ohne Aktion gelöscht.
      </Dialog>
    )
  }
  if (view.status !== 'active' && view.feedback_status === 'ready' && view.feedback) {
    return <FeedbackScreen t={t} view={view} feedback={view.feedback} />
  }
  if (view.status !== 'active' && (t.busy === 'feedback' || view.feedback_status === 'running')) {
    return <FeedbackLoading view={view} />
  }
  return <Conversation api={api} t={t} view={view} />
}

/** Laufendes bzw. gerade beendetes Gespräch mit Bühne, Verlauf, Eingabe und allen Dialogen. */
function Conversation({ api, t, view }: { api: ApiClient; t: Training; view: SessionView }) {
  const options = t.options
  const persona = personaFor(view.scenario_id)
  const scenarioId = t.sessionVariant?.template_id ?? view.scenario_id
  // Kopfzeile zeigt das Szenario der Karte (Figma 13), die Persona-Variante nennt erst das Gespräch.
  const scenario = options?.scenarios.find((s) => s.scenario_id === view.scenario_id)
  const title = groupOf(options, scenarioId)?.main.title ?? scenario?.title ?? scenarioId
  const active = view.status === 'active'
  const thinking = t.busy === 'turn'
  const lastCustomer = [...view.messages].reverse().find((m) => m.role === 'customer')
  const [draft, setDraft] = useState('')
  const [endOpen, setEndOpen] = useState(false)
  const [modelAccessOpen, setModelAccessOpen] = useState(false)
  const modelAccessButton = useRef<HTMLButtonElement>(null)
  // 17c–17f: Ende-Overlay einmal zeigen, danach Abschlusskarte.
  const [endedSeen, setEndedSeen] = useState(false)
  // 13f: Klick auf das Logo während des Anrufs.
  const [leaveOpen, setLeaveOpen] = useState(false)
  const simulation = view.training_mode === 'testing'
  // Version, für die der automatische Neuversuch schon lief (W6: genau einer je Runde).
  const [autoRetriedAt, setAutoRetriedAt] = useState<number | null>(null)
  const now = useNow(active)
  // Pause (Figma 16, Training) bzw. Halten (Figma 16b, Simulation): reine Anzeige im Frontend.
  // Im Training steht die Gesprächszeit still, in der Simulation läuft sie weiter.
  const [pausedAt, setPausedAt] = useState<number | null>(null)
  const runningElapsed = (t.endedAt ?? now) - (t.startedAt ?? now)
  const elapsed = pausedAt !== null && !simulation ? pausedAt - (t.startedAt ?? pausedAt) : runningElapsed
  const resume = () => {
    if (pausedAt !== null && !simulation) t.excludePause(Date.now() - pausedAt)
    setPausedAt(null)
  }

  // Figma 12/12b „Verbindung wird aufgebaut …“: kurzer Übergang vor dem ersten Beitrag jeder neuen
  // Sitzung. Reine Anzeige; die Gesprächszeit beginnt erst danach (Zeit wird wie eine Pause abgezogen).
  const [connectedSession, setConnectedSession] = useState<string | null>(null)
  const connecting = active && view.messages.length === 0 && connectedSession !== view.session_id
  const connected = useEffectEvent((waited: number) => {
    t.excludePause(waited)
    setConnectedSession(view.session_id)
  })
  useEffect(() => {
    if (!connecting) return
    const begin = Date.now()
    const timer = window.setTimeout(() => connected(Date.now() - begin), CONNECT_MS)
    return () => window.clearTimeout(timer)
  }, [connecting])

  // --- Fehler nach Darstellung einordnen ---
  // Eingabefehler erscheinen am Antwortfeld, Modellfehler (z. B. MODEL_UNAVAILABLE) als Dialog
  // mit „Erneut versuchen“, Versions- und Zustandskonflikte nur als Hinweis (Ansicht ist schon aktuell).
  const turnError = t.error?.operation === 'turn' ? t.error : null
  const validation = turnError?.code === 'VALIDATION_ERROR' ? turnError : null
  const modelError = turnError && turnError.code !== 'VALIDATION_ERROR' && active
    && !['VERSION_CONFLICT', 'INVALID_STATE'].includes(turnError.code) ? turnError : null
  const toast = t.error && ['VERSION_CONFLICT', 'INVALID_STATE'].includes(t.error.code) ? t.error : null
  const endError = t.error?.operation === 'end' && !toast ? t.error : null

  // Sprachmodus (Dauerbetrieb): Erkannter Text erscheint live im Antwortfeld, angehängt an bereits
  // Getipptes, und wird nach einer Sprechpause automatisch gesendet.
  // setDraft ist ein stabiler State-Setter; er steht trotzdem in den Abhängigkeiten, damit der
  // React Compiler die Gesprächsansicht weiter optimiert (sonst Lint „preserve-manual-memoization“).
  const micBase = useRef('')
  const onTranscript = useCallback((text: string) => {
    setDraft(micBase.current ? `${micBase.current} ${text}` : text)
  }, [setDraft])
  const onUtterance = useCallback(async (text: string) => {
    const full = micBase.current ? `${micBase.current} ${text}` : text
    micBase.current = ''
    setDraft(full)
    if (await t.sendTurn(full)) setDraft('')
  }, [t, setDraft])
  // Sprachmodus Stufe 2: Hat das Backend eine ElevenLabs-Stimme, spricht sie; sonst die Browser-Stimme.
  // Vorlesen ist in Training und Simulation von Anfang an an (Entscheidung 04.12.); im Training
  // lässt es sich über „Vorlesen an/aus“ abschalten.
  const sessionId = view.session_id
  const cloudUrl = useCallback((messageId: string) => speechUrl(sessionId, messageId), [sessionId])
  const voice = useVoice({
    messages: view.messages, rolle: persona?.rolle ?? null, speakByDefault: true,
    cloudUrl: options?.cloud_voice ? cloudUrl : null,
    // Nicht zuhören, solange die Antwort entsteht, ein Dialog offen ist oder das Gespräch vorbei ist.
    hold: !active || connecting || t.busy !== null || modelError !== null || endOpen || leaveOpen || pausedAt !== null || modelAccessOpen,
    onTranscript, onUtterance: (text) => void onUtterance(text),
  })
  const listening = voice.mic === 'listening'
  // Simulation „Nur Audio“ (Figma 14, Review-Befund 5b): Solange vorgelesen wird und die Stimme
  // funktioniert, bleibt der Kundentext ausgeblendet. Bei einem Audiofehler oder über
  // „Zu Text wechseln“ wird die letzte Kundenäußerung wieder sichtbar (Text-Fallback).
  const [textChosen, setTextChosen] = useState(false)
  const audioOnly = simulation && voice.speakOn && !voice.audioFailed && !textChosen
  const [micUsed, setMicUsed] = useState(false)
  useEffect(() => { if (voice.mic === 'listening') setMicUsed(true) }, [voice.mic])
  const { turnOff } = voice
  useEffect(() => { if (!active) turnOff() }, [active, turnOff])

  async function send(e?: FormEvent) {
    e?.preventDefault()
    const text = draft.trim()
    if (!text || thinking || !active) return
    micBase.current = ''
    if (await t.sendTurn(text)) setDraft('')
  }

  async function retryTurn() {
    // Der Entwurf bleibt bei einem weiteren Fehler erhalten.
    if (await t.retry()) setDraft('')
  }

  function onKey(e: KeyboardEvent<HTMLTextAreaElement>) {
    // Enter sendet, Umschalt+Enter macht einen Zeilenumbruch.
    if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); void send() }
  }

  return (
    <div className={`gespraech${simulation ? ' gespraech--simulation' : ''}`}>
      <header className="leiste">
        <div className="leiste__links">
          {/* Figma 13f: Während des Anrufs führt das Logo nicht weg, sondern fragt „Erst auflegen“. */}
          <button type="button" className="leiste__logo" aria-label="Zur Startseite"
            onClick={() => (active ? setLeaveOpen(true) : void t.closeToStart())}>
            <img src={logo} alt="Allianz" width={93.5385} height={24} />
          </button>
          <span className="leiste__trenner" />
          <div>
            <p className="leiste__titel">
              {title}
              <span className="leiste__modus">{options?.training_modes[view.training_mode] ?? (simulation ? 'Simulation' : 'Training')}</span>
            </p>
            <p className="leiste__sub">Fiktiver Fall · KI-{persona?.rolle ?? 'Kundin bzw. KI-Kunde'}</p>
          </div>
        </div>
        <div className="leiste__rechts">
          {voice.canSpeak && (
            <button type="button" className={`vorlesen${voice.speakOn ? ' vorlesen--an' : ''}`} aria-pressed={voice.speakOn}
              onClick={voice.toggleSpeak} title="Kundenantworten vorlesen">
              Vorlesen {voice.speakOn ? 'an' : 'aus'}
            </button>
          )}
          <span className="timer" aria-label="Gesprächsdauer">
            {active && <img src={dotRed} alt="" width={8} height={8} />}
            {formatDuration(elapsed)}
          </span>
          {(active || view.snapshot_version !== null) && (
            <button ref={modelAccessButton} type="button" className="leiste__modellzugang" aria-label="Modellzugang"
              title="Modellzugang" aria-haspopup="dialog" disabled={t.busy !== null}
              onClick={() => setModelAccessOpen(true)}>
              <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor"
                strokeWidth="1.7" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
                <circle cx="8" cy="15.5" r="4.5" />
                <path d="m11.2 12.3 8-8 2.5 2.5-2.6 2.6-1.6-1.6-1.7 1.7 1.6 1.6-1.5 1.5" />
              </svg>
            </button>
          )}
        </div>
      </header>

      {/* Training: Pastellfarbe der aktuellen Stimmung hinter Leitfaden, Avatar und Akte (Figma 13
          „Bühne“, Figma 11 „Stimmungsfarbe im Hintergrund“) als Hilfe für die Servicekraft. Solange
          noch keine Stimmung vorliegt, gilt die Farbe der Persona. Die Simulation bleibt einheitlich. */}
      <div className={`gespraech__mitte${simulation ? '' : ' gespraech__mitte--training'}`}
        style={simulation ? undefined : {
          backgroundColor: view.customer_mood ? moodBackground(view.customer_mood) : persona?.color ?? '#e1e5ef',
        }}>
        {simulation ? (
          <SimulationStage persona={persona} lastCustomer={lastCustomer?.text ?? null} thinking={thinking}
            speaking={voice.speaking} listening={listening} active={active}
            audioOnly={audioOnly} audioFailed={voice.audioFailed} onShowText={() => setTextChosen(true)} />
        ) : (
          <>
            <GuidePanel hasCaseFile={Boolean(scenario?.case_file)} />
            <section className="buehne" aria-label="Kunde">
              <img className="buehne__glow" src={glow} alt="" width={412} height={412} />
              {personaImage(persona, view.customer_mood)
                ? <img className="buehne__person" src={personaImage(persona, view.customer_mood)} alt={persona?.name ?? ''} />
                : persona && <span className="buehne__initialen" aria-hidden="true">{personaInitials(persona)}</span>}
              <div className="buehne__oben">
                {view.customer_mood && <MoodChip mood={view.customer_mood} />}
                <VoiceBadge thinking={thinking} speaking={voice.speaking} listening={listening} name={persona?.anrede ?? 'Kunde'} />
              </div>
              <div className="untertitel-karte">
                <p className="untertitel-karte__label">Live-Untertitel</p>
                <p className="untertitel-karte__text">
                  {lastCustomer ? <Subtitle text={lastCustomer.text} /> : active && !thinking ? GREETING_HINT : '…'}
                </p>
              </div>
            </section>
          </>
        )}
        {/* Figma 13/14: Personenakte rechts (Simulation eingeklappt); im Training zusätzlich der Verlauf. */}
        <RightPanel key={view.session_id} file={scenario?.case_file ?? null}
          offer={scenario?.meine_allianz_offer ?? null} initiallyOpen={!simulation}
          history={simulation ? null : (
            <div className="verlauf">
              {options && (
                <details className="verlauf__schwierigkeit">
                  <summary>Szenarioschwierigkeit · {options.difficulty_presets[view.difficulty.preset] ?? view.difficulty.preset}</summary>
                  <ul>
                    {Object.entries(options.dimensions).map(([key, label]) => (
                      <li key={key}>{label} · {String(view.difficulty[key as keyof typeof view.difficulty])} von 3</li>
                    ))}
                  </ul>
                </details>
              )}
              <History messages={view.messages} pending={thinking ? draft.trim() : null} />
            </div>
          )} />
      </div>

      {/* Steuerleiste: Pause, Mikrofon, Antwortfeld, Senden, Beenden; nach dem Ende die Abschlusskarte. */}
      {active ? (
        <form className="steuerung" onSubmit={(e) => void send(e)}>
          {micUsed && voice.mic === 'idle' && (
            <p className="mikro-stumm" role="status">
              {/* Figma 13c/14b */}
              <strong>Dein Mikrofon ist stumm. {persona?.anrede ?? 'Die Kundin bzw. der Kunde'} hört dich nicht.</strong>
              <span>Zum Sprechen Mikrofon antippen</span>
            </p>
          )}
          <button type="button" className="rundknopf rundknopf--pause" onClick={() => setPausedAt(Date.now())}
            disabled={t.busy !== null}>
            <span className="rundknopf__kreis"><img src={iconPause} alt="" width={20.8} height={20.8} /></span>
            <span className="rundknopf__label">{simulation ? 'Halten' : 'Pause'}</span>
          </button>
          <MicButton state={voice.mic}
            onClick={() => { if (voice.mic === 'idle') micBase.current = draft.trim(); voice.toggleMic() }} />
          <div className="steuerung__feld">
            <label htmlFor="antwort" className="sr-only">Deine Antwort</label>
            <textarea id="antwort" rows={2} value={draft} placeholder={view.messages.length ? 'Deine Antwort an die Kundin bzw. den Kunden …' : 'Guten Tag, mein Name ist …'}
              disabled={thinking} onChange={(e) => setDraft(e.target.value)} onKeyDown={onKey}
              aria-invalid={validation ? true : undefined} aria-describedby={validation ? 'antwort-fehler' : undefined} />
            {validation && <p id="antwort-fehler" className="steuerung__fehler" role="alert">{validation.message}</p>}
          </div>
          <Button type="submit" disabled={thinking || !draft.trim()}>{thinking ? 'Wird gesendet …' : 'Senden'}</Button>
          <button type="button" className="rundknopf" onClick={() => setEndOpen(true)} disabled={t.busy !== null}>
            <span className="rundknopf__kreis"><img src={iconPhoneOff} alt="" width={20.8} height={20.8} /></span>
            <span className="rundknopf__label">Beenden</span>
          </button>
        </form>
      ) : (
        <ClosingCard t={t} view={view} elapsed={elapsed} />
      )}

      {/* Dialoge: Datenschutzhinweis Sprache, Beenden, Pause, Gesprächsende, Verlassen, Modellfehler, Modellzugang. */}
      <Dialog open={voice.privacyOpen} title="Spracheingabe" onClose={voice.cancelPrivacy} actions={<>
        <Button onClick={voice.acceptPrivacy}>Verstanden, Aufnahme starten</Button>
        <Button variant="text" onClick={voice.cancelPrivacy}>Lieber tippen</Button>
      </>}>
        Das Mikrofon bleibt an, bis du es wieder anklickst. Nach einer kurzen Sprechpause wird deine
        Antwort automatisch gesendet; den erkannten Text siehst du dabei im Antwortfeld. Die Erkennung
        übernimmt dein Browser – Chrome und Edge senden die Aufnahme dafür an Google bzw. Microsoft; das
        Training speichert sie nicht. Bitte nur fiktive Angaben sprechen.
      </Dialog>

      <ConnectDialog open={connecting} simulation={simulation} onCancel={() => void t.cancelConnect()} />
      <EndDialog open={endOpen && active} busy={t.busy === 'end'} error={endError?.message ?? null}
        elapsed={formatDuration(elapsed)} persona={persona}
        onFeedback={async () => { await t.finish(true); setEndOpen(false) }}
        onNoFeedback={async () => { await t.finish(false); setEndOpen(false) }}
        onAbort={async () => { await t.abort(); setEndOpen(false) }}
        onContinue={() => { setEndOpen(false); t.dismissError() }} />

      <PauseDialog open={pausedAt !== null && active} simulation={simulation} persona={persona}
        stoppedAt={formatDuration(elapsed)} waiting={formatDuration(pausedAt === null ? 0 : now - pausedAt)}
        onResume={resume} onEnd={() => { resume(); setEndOpen(true) }} />

      <EndedDialog reason={endedSeen ? null : view.end_reason} persona={persona}
        feedbackPossible={view.snapshot_version !== null}
        onFeedback={() => { setEndedSeen(true); void t.requestFeedback() }}
        onClose={() => setEndedSeen(true)} />

      <LeaveDialog open={leaveOpen && active} busy={t.busy === 'end'}
        onContinue={() => setLeaveOpen(false)}
        onHangUp={async () => { await t.finish(true); setLeaveOpen(false) }} />

      {modelError && !modelAccessOpen && (
        <ModelErrorDialog key={`${view.version}-${modelError.code}`} retryable={modelError.retryable}
          autoRetry={autoRetriedAt !== view.version}
          onAutoRetry={() => { setAutoRetriedAt(view.version); void retryTurn() }}
          message={modelError.message} elapsed={formatDuration(elapsed)} busy={thinking}
          onRetry={() => void retryTurn()} onEnd={() => { t.dismissError(); setEndOpen(true) }}
          onModelAccess={modelError.code === 'MODEL_UNAVAILABLE' ? () => setModelAccessOpen(true) : undefined} />
      )}

      {modelAccessOpen && <ModelAccessDialog api={api} onClose={() => {
        setModelAccessOpen(false)
        if (!modelError) requestAnimationFrame(() => modelAccessButton.current?.focus())
      }}
        onApplied={() => { if (modelError || t.error?.operation === 'feedback') t.dismissError() }} />}

      {toast && (
        <div className="toast" role="status">
          <span>{toast.message} Die Ansicht wurde aktualisiert.</span>
          <button type="button" onClick={t.dismissError} aria-label="Hinweis schließen">×</button>
        </div>
      )}
    </div>
  )
}

/** Verlauf im Trainingsmodus; der gerade gesendete Beitrag erscheint sofort als „wird gesendet“. */
function History({ messages, pending }: { messages: Message[]; pending: string | null }) {
  const end = useRef<HTMLDivElement>(null)
  useEffect(() => { end.current?.scrollIntoView?.({ block: 'end' }) }, [messages.length, pending])
  return (
    <ol className="verlauf__liste">
      {messages.map((m) => (
        <li key={m.id} className={`nachricht nachricht--${m.role}`}>
          <span className="nachricht__wer">{m.role === 'customer' ? 'Kunde' : 'Du'} · Runde {m.turn}</span>
          <span className="nachricht__text">{m.text}</span>
        </li>
      ))}
      {pending && (
        <li className="nachricht nachricht--trainee nachricht--pending">
          <span className="nachricht__wer">Du · wird gesendet</span>
          <span className="nachricht__text">{pending}</span>
        </li>
      )}
      <div ref={end} />
    </ol>
  )
}

/** Zustand auf der Bühne (Figma 13 „… spricht“): hört zu / denkt nach / spricht. */
function VoiceBadge({ thinking, speaking, listening, name }: { thinking: boolean; speaking: boolean; listening: boolean; name: string }) {
  const text = listening ? 'Hört zu …' : thinking ? `${name} denkt nach …` : speaking ? `${name} spricht` : null
  if (!text) return null
  return <span className="badge-spricht" role="status"><Pegel /> {text}</span>
}

/**
 * Mikrofon im Dauerbetrieb: an = Figma 13 (68 px, blau; pulsiert, solange es zuhört),
 * aus bzw. nicht verfügbar = Figma 13c „stumm“ (weiß, rot, durchgestrichen).
 */
const MIC_TEXT: Record<MicState, [label: string, hint: string]> = {
  idle: ['Mikrofon aus', 'Mikrofon einschalten – es hört dann durchgehend zu und sendet nach einer Sprechpause'],
  listening: ['Hört zu …', 'Mikrofon ausschalten'],
  paused: ['Mikrofon an', 'Wartet, bis die Antwort da ist – Klick schaltet das Mikrofon aus'],
  unavailable: ['Nicht verfügbar', 'Spracheingabe gibt es in diesem Browser nicht (z. B. Chrome oder Edge nutzen). Bitte die Antwort tippen.'],
  denied: ['Kein Zugriff', 'Der Browser hat den Mikrofonzugriff verweigert. Bitte die Antwort tippen.'],
}

function MicButton({ state, onClick }: { state: MicState; onClick: () => void }) {
  const on = state === 'listening' || state === 'paused'
  const unusable = state === 'unavailable' || state === 'denied'
  const [label, hint] = MIC_TEXT[state]
  return (
    <button type="button" className={`mikro mikro--${on ? state : 'aus'}`} onClick={onClick}
      disabled={unusable} aria-pressed={on} title={hint} aria-label={`Mikrofon: ${label}`}>
      <span className="mikro__kreis">
        <img src={on ? iconMic : iconMicRed} alt="" width={27.2} height={27.2} />
        {!on && <i className="mikro__strich" aria-hidden />}
      </span>
      <span className="mikro__label">{label}</span>
    </button>
  )
}

function Pegel() {
  return <span className="pegel" aria-hidden>{[6, 12, 18, 10, 14, 6].map((h, i) => <i key={i} style={{ height: h }} />)}</span>
}

/**
 * Figma 17/17b „Gespräch beenden?“ mit „Auflegen & zum Feedback“ / „Weiter telefonieren“. Zusätzlich
 * (W5, MUST): „Ohne Feedback auflegen“ (Feedback bleibt freiwillig) und „Übung abbrechen“.
 */
function EndDialog({ open, busy, error, elapsed, persona, onFeedback, onNoFeedback, onAbort, onContinue }: {
  open: boolean; busy: boolean; error: string | null; elapsed: string; persona: Persona | null
  onFeedback: () => void; onNoFeedback: () => void; onAbort: () => void; onContinue: () => void
}) {
  const wer = anredeDativ(persona)
  return (
    <Dialog open={open} title="Gespräch beenden?" icon={iconPhoneOffRed28} onClose={onContinue} actions={<>
      <Button disabled={busy} onClick={onFeedback}>Auflegen &amp; zum Feedback</Button>
      <Button variant="text" disabled={busy} onClick={onContinue}>Weiter telefonieren</Button>
      <div className="dialog__neben">
        <Button variant="text" disabled={busy} onClick={onNoFeedback}>Ohne Feedback auflegen</Button>
        <Button variant="text" disabled={busy} onClick={onAbort}>Übung abbrechen</Button>
      </div>
    </>}>
      Du hast {elapsed} Minuten mit {wer} gesprochen. Danach bekommst du dein persönliches Feedback.
      {error && <p className="dialog__fehler" role="alert">{error}</p>}
    </Dialog>
  )
}

/** Dauer des Übergangs „Verbindung wird aufgebaut …“ (Figma 12/12b) in Millisekunden. */
const CONNECT_MS = 1500

/**
 * Figma 12/12b „Verbindung wird aufgebaut …“ mit Stand der Spracheingabe. Statt des Gerätenamens
 * („MacBook Pro-Mikrofon erkannt“) nennt die App nur, ob der Browser Spracheingabe kann, denn der
 * Gerätename wäre erst nach einer Mikrofonfreigabe bekannt. „Abbrechen“ führt zurück ins Briefing.
 */
function ConnectDialog({ open, simulation, onCancel }: { open: boolean; simulation: boolean; onCancel: () => void }) {
  const micReady = recognitionCtor() !== null
  return (
    <Dialog open={open} title="Verbindung wird aufgebaut …" image={mitarbeiter} className="dialog--verbindung"
      onClose={onCancel} actions={<Button variant="text" onClick={onCancel}>Abbrechen</Button>}>
      <p>
        Gleich klingelt das Telefon.{' '}
        {simulation ? 'In der Simulation hörst du nur die Stimme.'
          : micReady ? 'Dein Mikrofon ist bereit.' : 'Du tippst deine Antworten.'}
      </p>
      <p className="verbindung__mikro">
        {micReady && <img src={iconMic} alt="" width={12} height={12} />}
        {micReady ? 'Spracheingabe bereit' : 'Spracheingabe in diesem Browser nicht verfügbar'}
      </p>
    </Dialog>
  )
}

/** Figma 13f „Erst auflegen“: Das Hauptmenü erreicht man erst nach dem Gespräch. */
function LeaveDialog({ open, busy, onContinue, onHangUp }: {
  open: boolean; busy: boolean; onContinue: () => void; onHangUp: () => void
}) {
  return (
    <Dialog open={open} title="Erst auflegen" icon={iconHome} className="dialog--klein dialog--blau" onClose={onContinue} actions={<>
      <Button disabled={busy} onClick={onContinue}>Weiter telefonieren</Button>
      <Button variant="danger-soft" disabled={busy} onClick={onHangUp}>Auflegen &amp; zum Feedback</Button>
    </>}>
      Zum Hauptmenü kommst du nach dem Gespräch über dein Feedback.
    </Dialog>
  )
}

/**
 * Figma 16 „Gespräch pausiert“ (Training, Zeit steht) bzw. 16b „in der Warteschleife“ (Simulation,
 * Zeit läuft). Abweichung von 16b: kein Satz über wachsende Ungeduld, weil der Kern die Wartezeit
 * nicht kennt (Gruppe C19).
 */
function PauseDialog({ open, simulation, persona, stoppedAt, waiting, onResume, onEnd }: {
  open: boolean; simulation: boolean; persona: Persona | null; stoppedAt: string; waiting: string
  onResume: () => void; onEnd: () => void
}) {
  const k = kundeText(persona)
  const wer = persona?.anrede ?? 'Die Kundin bzw. der Kunde'
  const rolle = persona?.rolle ?? 'Kundin bzw. Kunde'
  return (
    <Dialog open={open} title={simulation ? `${rolle} in der Warteschleife` : 'Gespräch pausiert'} image={mitarbeiter}
      onClose={onResume} actions={<>
        <Button icon={simulation ? iconMic : iconPlayWhite} onClick={onResume}>
          {simulation ? `Zurück ${k.zur}` : 'Fortsetzen'}
        </Button>
        <Button variant="danger-soft" icon={iconPhoneOffRed} onClick={onEnd}>Gespräch beenden</Button>
      </>}>
      {simulation
        ? `${wer} hört Wartemusik. Die Gesprächszeit läuft weiter.`
        : `${wer} wartet auf dich. Nutz die Pause, um kurz durchzuatmen – das Gespräch geht genau hier weiter.`}
      <p className="dialog__auto">
        {simulation ? `In der Warteschleife seit ${waiting}` : `Gesprächszeit angehalten bei ${stoppedAt}`}
      </p>
    </Dialog>
  )
}

/**
 * Ende-Overlays, wenn der Orchestrator das Gespräch beendet hat: 17d Ziel erreicht (agreement),
 * 17e Limit erreicht (turn_limit), 17c/17f aufgelegt (escalation). „Zum Feedback“ wie in Figma;
 * „Ohne Feedback schließen“ zusätzlich, weil Feedback freiwillig bleibt.
 */
function EndedDialog({ reason, persona, feedbackPossible, onFeedback, onClose }: {
  reason: SessionView['end_reason']; persona: Persona | null; feedbackPossible: boolean
  onFeedback: () => void; onClose: () => void
}) {
  const wer = persona?.anrede ?? 'Die Kundin bzw. der Kunde'
  const content = reason === 'agreement'
    ? { title: `${wer} hat sich verabschiedet`, text: 'Im Feedback siehst du, was gut lief.', icon: iconCheckGreen, tone: 'dialog--gruen' }
    : reason === 'turn_limit'
      ? { title: 'Gespräch automatisch beendet', text: 'Die maximale Gesprächslänge ist erreicht.', icon: iconClock, tone: 'dialog--grau' }
      : reason === 'escalation'
        ? { title: `${wer} hat aufgelegt`, text: 'Im Feedback erfährst du, woran es lag.', icon: iconPhoneOffRed28, tone: '' }
        : null
  if (!content) return null
  return (
    <Dialog open title={content.title} icon={content.icon} className={`dialog--klein ${content.tone}`} onClose={onClose} actions={<>
      {feedbackPossible && <Button onClick={onFeedback}>Zum Feedback</Button>}
      <Button variant="text" onClick={onClose}>{feedbackPossible ? 'Ohne Feedback schließen' : 'Schließen'}</Button>
    </>}>
      {feedbackPossible ? content.text : 'Für dieses Gespräch ist kein Feedback möglich.'}
    </Dialog>
  )
}

/** Live-Untertitel: Tonlage-Markierungen (*schluchzt*) grau und kursiv (Figma-Lesehilfe „Tonlage“). */
function Subtitle({ text }: { text: string }) {
  return <>„{text.split(/(\*[^*\s]+\*)/).map((part, i) => (
    /^\*[^*\s]+\*$/.test(part) ? <em key={i} className="tonlage">{part}</em> : part
  ))}“</>
}

/**
 * Simulation (Figma 14): kein Avatar, kein Verlauf, keine Hilfen. Im Textmodus steht unter dem
 * Atem-Kreis die letzte Kundenäußerung (W3); der Kreis pulsiert, solange die Antwort entsteht.
 * Im Audiomodus (`audioOnly`) ist der Kundentext ausgeblendet; „Zu Text wechseln“ blendet ihn ein.
 */
function SimulationStage({ persona, lastCustomer, thinking, speaking, listening, active, audioOnly,
  audioFailed, onShowText }: {
  persona: Persona | null; lastCustomer: string | null; thinking: boolean; speaking: boolean
  listening: boolean; active: boolean; audioOnly: boolean; audioFailed: boolean; onShowText: () => void
}) {
  const wer = persona?.anrede ?? 'Kunde'
  // Vor der ersten Kundenäußerung steht immer der Begrüßungshinweis (kein Kundentext).
  const customerText = !lastCustomer ? (active ? GREETING_HINT : '…')
    : audioOnly ? (speaking ? `${wer} spricht …` : `${wer} hat geantwortet`) : `„${lastCustomer}“`
  const zustand = listening ? 'hört zu …' : audioFailed ? 'Stimme gerade nicht verfügbar – Text wird angezeigt'
    : audioOnly ? 'Nur Audio – hör aufmerksam zu' : speaking ? `${wer} spricht …`
    : `${wer} · nur die letzte Äußerung, keine Hilfen`
  return (
    <section className="sim-buehne" aria-label="Kunde">
      <img className={`sim-buehne__kreis${thinking || speaking ? ' sim-buehne__kreis--aktiv' : ''}`} src={atemKreis} alt=""
        width={520} height={520} />
      <div className="sim-buehne__status" role="status" aria-live="polite">
        {thinking ? (
          <>
            <p className="sim-buehne__titel">{wer} denkt nach …</p>
            <p className="sim-buehne__sub">Gleich kommt die Antwort</p>
          </>
        ) : (
          <>
            <p className="sim-buehne__titel">{customerText}</p>
            <p className="sim-buehne__sub">{zustand}</p>
          </>
        )}
        {audioOnly && lastCustomer && (
          <Button variant="text" onClick={onShowText}>Zu Text wechseln</Button>
        )}
      </div>
    </section>
  )
}

/** Figma 15: Kundenantwort fehlgeschlagen. Ein automatischer Neuversuch nach 10 s (W6). */
function ModelErrorDialog({ retryable, autoRetry, message, elapsed, busy, onRetry, onAutoRetry, onEnd, onModelAccess }: {
  retryable: boolean; autoRetry: boolean; message: string; elapsed: string; busy: boolean
  onRetry: () => void; onAutoRetry: () => void; onEnd: () => void; onModelAccess?: () => void
}) {
  const [left, setLeft] = useState(retryable && autoRetry ? AUTO_RETRY_SECONDS : 0)
  // Aktualisierungen der Gesprächsuhr dürfen den laufenden Countdown nicht neu starten.
  const retryAutomatically = useEffectEvent(onAutoRetry)
  useEffect(() => {
    if (left <= 0) return
    const id = setTimeout(() => { if (left === 1) retryAutomatically(); setLeft(left - 1) }, 1000)
    return () => clearTimeout(id)
  }, [left])
  return (
    <Dialog open title="Verbindung unterbrochen" image={mitarbeiter} actions={<>
      {retryable && <Button icon={iconRefreshWhite} disabled={busy} onClick={onRetry}>{busy ? 'Wird erneut versucht …' : 'Erneut versuchen'}</Button>}
      {onModelAccess && <Button variant="secondary" disabled={busy} onClick={onModelAccess}>Modellzugang ändern</Button>}
      <Button variant="danger-soft" icon={iconPhoneOffRed} disabled={busy} onClick={onEnd}>Gespräch beenden</Button>
    </>}>
      {retryable
        ? `Die Kundenantwort kam nicht an. Dein Gespräch bis ${elapsed} ist gesichert – du kannst direkt weitermachen.`
        : message}
      {retryable && left > 0 && !busy && <p className="dialog__auto">Automatischer Neuversuch in {left} Sekunden</p>}
    </Dialog>
  )
}

/** Abschlusskarte je end_reason, mit freiwilligem Feedback, Ladezustand und Fehlerfall. */
function ClosingCard({ t, view, elapsed }: { t: Training; view: SessionView; elapsed: number }) {
  const reason = view.end_reason ? END_REASON_TEXT[view.end_reason] : { title: 'Gespräch beendet', text: '' }
  const persona = personaFor(view.scenario_id)
  const feedbackPossible = view.snapshot_version !== null
  const feedbackError = t.error?.operation === 'feedback' ? t.error : null
  return (
    <section className="abschluss" aria-live="polite">
      <div className="abschluss__text">
        <h2>{persona && view.end_reason === 'escalation' ? `${persona.anrede} hat aufgelegt`
          : persona && view.end_reason === 'agreement' ? `Ziel erreicht – ${persona.anrede} hat sich verabschiedet`
          : reason.title}</h2>
        <p>{reason.text} Dauer {formatDuration(elapsed)}.</p>
        {(view.feedback_status === 'failed' || feedbackError) && (
          <p className="abschluss__fehler" role="alert">
            {feedbackError && !feedbackError.message.startsWith('Feedback konnte nicht')
              ? `Das Feedback konnte nicht erstellt werden. ${feedbackError.message}`
              : 'Das Feedback konnte nicht erstellt werden.'}
          </p>
        )}
        {!feedbackPossible && view.end_reason !== 'user_aborted' && (
          <p className="abschluss__hinweis">Für dieses Gespräch ist kein Feedback möglich.</p>
        )}
      </div>
      <div className="abschluss__aktionen">
        {/* Kein Knopf, wenn ein Neuversuch nicht helfen kann (z. B. kein Modell-Key im Backend). */}
        {feedbackPossible && (!feedbackError || feedbackError.retryable) && (
          <Button onClick={() => void t.requestFeedback()}>
            {view.feedback_status === 'failed' || feedbackError ? 'Feedback erneut anfordern' : 'Feedback ansehen'}
          </Button>
        )}
        <Button variant="secondary" onClick={() => void t.repeatExercise()}>Erneut üben</Button>
        <Button variant="secondary" onClick={() => void t.newExercise()}>Neue Übung</Button>
      </div>
    </section>
  )
}

/** Aktuelle Zeit, sekündlich aktualisiert, solange `running` gilt (für den Timer). */
function useNow(running: boolean) {
  const [now, setNow] = useState(() => Date.now())
  useEffect(() => {
    if (!running) return
    const id = setInterval(() => setNow(Date.now()), 1000)
    return () => clearInterval(id)
  }, [running])
  return now
}
