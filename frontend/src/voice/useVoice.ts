// Zustand des Sprachmodus im Gespräch (Stufe 1): Mikrofon füllt das Textfeld (W9), neue
// Kundenantworten werden auf Wunsch vorgelesen. Reine Oberfläche; gesendet wird weiter per Klick.

import { useCallback, useEffect, useRef, useState } from 'react'
import type { Message } from '../api/types'
import { recognitionCtor, speak, startRecognition, synthesisAvailable, type BrowserRecognition, type Rolle } from './speech'

export type MicState = 'idle' | 'listening' | 'unavailable' | 'denied'

/** Hinweis zur Audioverarbeitung einmal je Browser-Tab bestätigen (nicht dauerhaft gespeichert). */
let privacyAcknowledged = false
export function resetPrivacyForTests() { privacyAcknowledged = false }

export function useVoice({ messages, rolle, speakByDefault, onTranscript }: {
  messages: Message[]
  rolle: Rolle | null
  /** Testing/Simulation ist „nur Stimme“ (Figma 14): dort ist Vorlesen standardmäßig an. */
  speakByDefault: boolean
  /** Erkannter Text der laufenden Aufnahme (ersetzt jeweils den vorherigen Zwischenstand). */
  onTranscript: (text: string) => void
}) {
  const canListen = recognitionCtor() !== null
  const canSpeak = synthesisAvailable()
  const [mic, setMic] = useState<MicState>(canListen ? 'idle' : 'unavailable')
  const [speaking, setSpeaking] = useState(false)
  const [speakOn, setSpeakOn] = useState(speakByDefault && canSpeak)
  const [privacyOpen, setPrivacyOpen] = useState(false)
  const recognition = useRef<BrowserRecognition | null>(null)
  const stopSpeaking = useRef<(() => void) | null>(null)
  const spokenId = useRef<string | null>(null)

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
    stopSpeaking.current = speak(lastCustomer.text, rolle, () => setSpeaking(false))
  }, [lastCustomer, speakOn, rolle, cancelSpeech])

  // Beim Verlassen des Gesprächs nichts weiterlaufen lassen.
  useEffect(() => () => { recognition.current?.abort(); cancelSpeech() }, [cancelSpeech])

  const record = useCallback(() => {
    const ctor = recognitionCtor()
    if (!ctor) return
    cancelSpeech()  // Nicht gleichzeitig sprechen und zuhören.
    setMic('listening')
    recognition.current = startRecognition(ctor, onTranscript, (error) => {
      recognition.current = null
      setMic(error === 'not-allowed' || error === 'service-not-allowed' ? 'denied' : 'idle')
    })
  }, [cancelSpeech, onTranscript])

  /** Mikrofon-Knopf: beim ersten Mal Datenschutzhinweis, sonst Aufnahme starten bzw. beenden. */
  const toggleMic = useCallback(() => {
    if (mic === 'listening') { recognition.current?.stop(); return }
    if (mic !== 'idle') return
    if (!privacyAcknowledged) { setPrivacyOpen(true); return }
    record()
  }, [mic, record])

  const acceptPrivacy = useCallback(() => {
    privacyAcknowledged = true
    setPrivacyOpen(false)
    record()
  }, [record])

  const toggleSpeak = useCallback(() => {
    if (speakOn) { cancelSpeech(); setSpeakOn(false); return }
    // Beim Einschalten nur künftige Antworten vorlesen, nicht die schon gelesene noch einmal.
    spokenId.current = lastCustomer?.id ?? null
    setSpeakOn(true)
  }, [speakOn, cancelSpeech, lastCustomer])

  const stopListening = useCallback(() => recognition.current?.stop(), [])

  return {
    mic, speaking, speakOn, canSpeak, privacyOpen,
    toggleMic, stopListening, toggleSpeak, acceptPrivacy, cancelPrivacy: () => setPrivacyOpen(false),
  }
}
