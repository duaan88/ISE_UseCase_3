// Zustand des Sprachmodus im Gespräch (Stufe 1, Browser).
// Mikrofon im Dauerbetrieb (Entscheidung vom 03.12., ersetzt W9 „Mikrofon füllt nur das Textfeld“):
// Ein Klick schaltet es ein; es hört durchgehend zu und sendet die Antwort nach einer kurzen
// Sprechpause automatisch. Während die Kundin bzw. der Kunde antwortet oder vorgelesen wird, ruht die
// Erkennung (sonst würde sie die Vorlese-Stimme mitschreiben) und läuft danach von selbst weiter.
// Nur ein erneuter Klick schaltet es aus. Reine Oberfläche: Gesendet wird über denselben Weg wie Text.

import { useCallback, useEffect, useRef, useState } from 'react'
import type { Message } from '../api/types'
import { recognitionCtor, speak, speakCloud, startRecognition, synthesisAvailable, type BrowserRecognition, type Rolle } from './speech'

/** Sprechpause in Millisekunden, nach der die erkannte Antwort automatisch gesendet wird. */
export const PAUSE_MS = 1500

/**
 * idle: aus · listening: an und hört zu · paused: an, ruht gerade (Kunde antwortet/spricht) ·
 * unavailable: Browser ohne Spracherkennung · denied: Mikrofonzugriff verweigert.
 */
export type MicState = 'idle' | 'listening' | 'paused' | 'unavailable' | 'denied'

/** Hinweis zur Audioverarbeitung einmal je Browser-Tab bestätigen (nicht dauerhaft gespeichert). */
let privacyAcknowledged = false
/** Nur für Tests: setzt die Bestätigung des Datenschutzhinweises zurück. */
export function resetPrivacyForTests() { privacyAcknowledged = false }

/**
 * Sprachmodus im Gespräch: liest neue Kundennachrichten vor und steuert das Mikrofon.
 * Erkannter Text geht über `onTranscript`/`onUtterance` denselben Weg wie getippter Text.
 */
export function useVoice({ messages, rolle, speakByDefault, hold, onTranscript, onUtterance, cloudUrl = null }: {
  messages: Message[]
  rolle: Rolle | null
  /** Vorlesen beim Start an? Die Gesprächsansicht setzt es in Training und Simulation (seit 04.12.). */
  speakByDefault: boolean
  /** Erkennung ruhen lassen, z. B. während die Kundenantwort entsteht oder ein Fehlerdialog offen ist. */
  hold: boolean
  /** Laufender Zwischenstand der Erkennung (zur Anzeige im Antwortfeld). */
  onTranscript: (text: string) => void
  /** Fertige Antwort nach der Sprechpause – der Aufrufer sendet sie. */
  onUtterance: (text: string) => void
  /** Stufe 2: Audio-Adresse je Kundennachricht, wenn das Backend eine Cloud-Stimme hat; sonst null. */
  cloudUrl?: ((messageId: string) => string) | null
}) {
  const canListen = recognitionCtor() !== null
  const canSynth = synthesisAvailable()
  const canSpeak = canSynth || cloudUrl !== null
  const [micOn, setMicOn] = useState(false)
  const [hearing, setHearing] = useState(false)
  const [denied, setDenied] = useState(false)
  const [speaking, setSpeaking] = useState(false)
  const [speakOn, setSpeakOn] = useState(speakByDefault && canSpeak)
  const [privacyOpen, setPrivacyOpen] = useState(false)
  // Eine Kundenäußerung konnte nicht hörbar gemacht werden (weder Cloud- noch Browser-Stimme).
  // Bleibt für die Sitzung gesetzt: Die Simulation zeigt ab dann den Text (Text-Fallback, Befund 5b).
  const [audioFailed, setAudioFailed] = useState(false)

  const recognition = useRef<BrowserRecognition | null>(null)
  const heard = useRef('')
  const pauseTimer = useRef<ReturnType<typeof setTimeout> | null>(null)
  const stopSpeaking = useRef<(() => void) | null>(null)
  const spokenId = useRef<string | null>(null)
  // Aktuelle Werte für Rückrufe der Erkennung (die über mehrere Renderings laufen).
  const micOnRef = useRef(false)
  const holdRef = useRef(false)
  const callbacks = useRef({ onTranscript, onUtterance })
  // Verweis auf `listen` für Timer-Rückrufe (Neustart nach Ende oder nach dem Senden).
  const listenRef = useRef<() => void>(() => {})
  useEffect(() => { callbacks.current = { onTranscript, onUtterance } }, [onTranscript, onUtterance])

  const clearPauseTimer = () => {
    if (pauseTimer.current) clearTimeout(pauseTimer.current)
    pauseTimer.current = null
  }

  /** Laufende Aufnahme ohne Ergebnis beenden (Pause, Ausschalten, Verlassen). */
  const halt = useCallback(() => {
    clearPauseTimer()
    heard.current = ''
    const rec = recognition.current
    recognition.current = null
    rec?.abort()
    setHearing(false)
  }, [])

  /** Startet eine Aufnahme, falls das Mikrofon an ist und gerade nichts ruht. */
  const listen = useCallback(() => {
    const ctor = recognitionCtor()
    if (!ctor || !micOnRef.current || holdRef.current || recognition.current) return
    heard.current = ''
    setHearing(true)
    const rec = startRecognition(ctor, (text) => {
      heard.current = text
      callbacks.current.onTranscript(text)
      // Jede neue Erkennung verschiebt das Senden; erst nach PAUSE_MS Stille geht es los.
      clearPauseTimer()
      pauseTimer.current = setTimeout(() => {
        const utterance = heard.current.trim()
        halt()
        if (utterance) callbacks.current.onUtterance(utterance)
        // Falls das Senden nichts auslöst (z. B. Eingabefehler), nach kurzer Zeit weiter zuhören.
        setTimeout(() => listenRef.current(), 300)
      }, PAUSE_MS)
    }, (error) => {
      if (recognition.current !== rec) return  // bereits bewusst beendet
      recognition.current = null
      setHearing(false)
      if (error === 'not-allowed' || error === 'service-not-allowed') {
        micOnRef.current = false
        setMicOn(false)
        setDenied(true)
        return
      }
      // Der Browser beendet Aufnahmen nach Stille oder Zeitlimit von selbst: weiter zuhören.
      if (micOnRef.current && !holdRef.current && !pauseTimer.current) setTimeout(() => listenRef.current(), 250)
    })
    recognition.current = rec
  }, [halt])
  useEffect(() => { listenRef.current = listen }, [listen])

  // Ruhen lassen, solange die Kundenantwort entsteht oder vorgelesen wird; danach weiter zuhören.
  const resting = hold || speaking
  useEffect(() => {
    holdRef.current = resting
    if (resting) halt()
    else listen()
  }, [resting, halt, listen])

  const cancelSpeech = useCallback(() => {
    stopSpeaking.current?.()
    stopSpeaking.current = null
  }, [])

  // Neueste Kundenäußerung genau einmal vorlesen (auch die Eröffnung).
  const lastCustomer = [...messages].reverse().find((m) => m.role === 'customer')
  useEffect(() => {
    if (!lastCustomer || !speakOn || spokenId.current === lastCustomer.id) return
    spokenId.current = lastCustomer.id
    cancelSpeech()
    setSpeaking(true)
    const done = (failed?: boolean) => {
      setSpeaking(false)
      if (failed) setAudioFailed(true)
    }
    // Rückfall auf die Browser-Stimme (Stufe 1); ohne sie bleibt nur der Text.
    const browser = () => {
      if (canSynth) stopSpeaking.current = speak(lastCustomer.text, rolle, done)
      else done(true)
    }
    if (cloudUrl) stopSpeaking.current = speakCloud(cloudUrl(lastCustomer.id), done, browser)
    else browser()
  }, [lastCustomer, speakOn, rolle, cancelSpeech, cloudUrl, canSynth])

  // Beim Verlassen des Gesprächs nichts weiterlaufen lassen.
  useEffect(() => () => { micOnRef.current = false; halt(); cancelSpeech() }, [halt, cancelSpeech])

  const turnOn = useCallback(() => {
    micOnRef.current = true
    setMicOn(true)
    listen()
  }, [listen])

  const turnOff = useCallback(() => {
    micOnRef.current = false
    setMicOn(false)
    halt()
  }, [halt])

  /** Mikrofon-Knopf: an (beim ersten Mal nach dem Datenschutzhinweis) bzw. aus. */
  const toggleMic = useCallback(() => {
    if (!canListen || denied) return
    if (micOnRef.current) { turnOff(); return }
    if (!privacyAcknowledged) { setPrivacyOpen(true); return }
    turnOn()
  }, [canListen, denied, turnOff, turnOn])

  const acceptPrivacy = useCallback(() => {
    privacyAcknowledged = true
    setPrivacyOpen(false)
    turnOn()
  }, [turnOn])

  const toggleSpeak = useCallback(() => {
    if (speakOn) { cancelSpeech(); setSpeakOn(false); return }
    // Beim Einschalten nur künftige Antworten vorlesen, nicht die schon gelesene noch einmal.
    spokenId.current = lastCustomer?.id ?? null
    setSpeakOn(true)
  }, [speakOn, cancelSpeech, lastCustomer])

  const mic: MicState = !canListen ? 'unavailable' : denied ? 'denied'
    : !micOn ? 'idle' : hearing ? 'listening' : 'paused'

  return {
    mic, speaking, speakOn, canSpeak, privacyOpen, audioFailed,
    toggleMic, turnOff, toggleSpeak, acceptPrivacy, cancelPrivacy: () => setPrivacyOpen(false),
  }
}
