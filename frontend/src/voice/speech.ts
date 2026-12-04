// Sprachmodus Stufe 1 (CLAUDE.md, entschieden 03.12.): Spracherkennung und Vorlesen über die
// Web Speech API des Browsers. Nur am Rand der Oberfläche – der Orchestrator bekommt weiter Text,
// Vertrag und Bewertung bleiben unverändert. Später kann ElevenLabs als Stufe 2 über die
// API-Schicht dazukommen; der Browser bleibt dann Rückfall.
//
// Tonlage: Der Kunden-Agent markiert sie im Text (*schluchzt*, *seufzt*, *zögert*, *laut*, *leise*,
// siehe customer_v03.MARKERS). Die Browser-Stimme kann nicht weinen; die Markierungen steuern
// deshalb Tempo, Tonhöhe, Lautstärke und Pausen des folgenden Abschnitts und werden nicht vorgelesen.

/** Rolle der Persona, bestimmt Grundtonhöhe und Stimmenwahl. */
export type Rolle = 'Kundin' | 'Kunde'

export interface SpeechSegment {
  text: string
  rate: number
  pitch: number
  volume: number
  /** Pause vor dem Abschnitt in Millisekunden (Zögern, Seufzen). */
  pauseMs: number
}

/** Wirkung je Markierung auf den folgenden Abschnitt. */
const MARKER_EFFECT: Record<string, Partial<SpeechSegment>> = {
  schluchzt: { rate: 0.8, pitch: 0.85, pauseMs: 500 },
  seufzt: { rate: 0.9, pauseMs: 400 },
  zögert: { rate: 0.85, pauseMs: 700 },
  laut: { rate: 1.15, pitch: 1.15, volume: 1 },
  leise: { rate: 0.9, volume: 0.55 },
}

const MARKER = /\*([^*\s]+)\*/g

/** Zerlegt eine Kundenantwort in vorlesbare Abschnitte; Markierungen werden zu Sprechweise. */
export function speechPlan(text: string, rolle: Rolle | null): SpeechSegment[] {
  const base: SpeechSegment = { text: '', rate: 1, pitch: rolle === 'Kunde' ? 0.9 : 1.05, volume: 1, pauseMs: 0 }
  const segments: SpeechSegment[] = []
  let current: SpeechSegment = { ...base }
  let last = 0
  const push = (part: string) => {
    const clean = part.replace(/\s+/g, ' ').trim()
    if (clean) segments.push({ ...current, text: clean })
  }
  for (const match of text.matchAll(MARKER)) {
    push(text.slice(last, match.index))
    const effect = MARKER_EFFECT[match[1]] ?? {}
    // Wirkung relativ zur Grundstimme, damit Kundin/Kunde ihre Tonhöhe behalten.
    current = { ...base, ...effect, pitch: base.pitch * (effect.pitch ?? 1) }
    last = (match.index ?? 0) + match[0].length
  }
  push(text.slice(last))
  return segments
}

// Namensbestandteile gängiger deutscher Systemstimmen (Windows, macOS, Chrome, Edge).
const FEMALE = ['katja', 'hedda', 'amala', 'seraphina', 'vicki', 'anna', 'petra', 'marlene', 'helena', 'female', 'frau']
const MALE = ['conrad', 'stefan', 'killian', 'florian', 'markus', 'hans', 'yannick', 'male', 'mann']

/** Wählt eine deutsche Stimme, möglichst passend zur Rolle; sonst die erste deutsche. */
export function pickVoice(voices: SpeechSynthesisVoice[], rolle: Rolle | null): SpeechSynthesisVoice | null {
  const german = voices.filter((v) => v.lang.toLowerCase().startsWith('de'))
  if (german.length === 0) return null
  const hints = rolle === 'Kunde' ? MALE : FEMALE
  const others = rolle === 'Kunde' ? FEMALE : MALE
  const name = (v: SpeechSynthesisVoice) => v.name.toLowerCase()
  return german.find((v) => hints.some((h) => name(v).includes(h)) && !others.some((o) => name(v).includes(` ${o}`)))
    ?? german[0]
}

// --- Browser-Anbindung -----------------------------------------------------------------------

interface RecognitionResultEvent {
  resultIndex: number
  results: ArrayLike<ArrayLike<{ transcript: string }> & { isFinal: boolean }>
}

export interface BrowserRecognition {
  lang: string
  continuous: boolean
  interimResults: boolean
  onresult: ((e: RecognitionResultEvent) => void) | null
  onerror: ((e: { error: string }) => void) | null
  onend: (() => void) | null
  start(): void
  stop(): void
  abort(): void
}

type RecognitionCtor = new () => BrowserRecognition

/** Konstruktor der Spracherkennung (Chrome/Edge: webkitSpeechRecognition), sonst null. */
export function recognitionCtor(win: Window = window): RecognitionCtor | null {
  const w = win as unknown as { SpeechRecognition?: RecognitionCtor; webkitSpeechRecognition?: RecognitionCtor }
  return w.SpeechRecognition ?? w.webkitSpeechRecognition ?? null
}

/** Fenster mit Sprachausgabe (in TypeScript nicht an `Window` typisiert). */
type SpeechWindow = Window & { SpeechSynthesisUtterance: typeof SpeechSynthesisUtterance }

/** Wahr, wenn der Browser Text vorlesen kann (Web Speech API). */
export function synthesisAvailable(win: Window = window): boolean {
  return 'speechSynthesis' in win && typeof (win as SpeechWindow).SpeechSynthesisUtterance === 'function'
}

/**
 * Startet eine Aufnahme. `onText` bekommt laufend den bisher erkannten Gesamttext (vorläufig und
 * endgültig), `onEnd` den Abschluss oder einen Fehlercode (`not-allowed`, `no-speech`, …).
 */
export function startRecognition(ctor: RecognitionCtor, onText: (text: string) => void,
  onEnd: (error: string | null) => void): BrowserRecognition {
  const rec = new ctor()
  rec.lang = 'de-DE'
  rec.continuous = true
  rec.interimResults = true
  let finalText = ''
  let error: string | null = null
  rec.onresult = (e) => {
    let interim = ''
    for (let i = e.resultIndex; i < e.results.length; i++) {
      const result = e.results[i]
      if (result.isFinal) finalText += result[0].transcript
      else interim += result[0].transcript
    }
    onText((finalText + interim).replace(/\s+/g, ' ').trim())
  }
  rec.onerror = (e) => { error = e.error }
  rec.onend = () => onEnd(error)
  rec.start()
  return rec
}

/**
 * Liest Text vor; `onDone` folgt nach dem letzten Abschnitt oder nach `cancel`. `failed` ist true,
 * wenn kein Abschnitt hörbar war (Audiofehler) – die Simulation zeigt dann den Text (Text-Fallback).
 */
export function speak(text: string, rolle: Rolle | null, onDone: (failed?: boolean) => void,
  win: Window = window): () => void {
  const synth = win.speechSynthesis
  const segments = speechPlan(text, rolle)
  const voice = pickVoice(synth.getVoices(), rolle)
  let cancelled = false
  let spoken = 0
  let timer: ReturnType<typeof setTimeout> | null = null
  const next = (i: number) => {
    if (cancelled) return
    if (i >= segments.length) { onDone(segments.length > 0 && spoken === 0); return }
    const seg = segments[i]
    timer = setTimeout(() => {
      const u = new (win as SpeechWindow).SpeechSynthesisUtterance(seg.text)
      u.lang = 'de-DE'
      if (voice) u.voice = voice
      u.rate = seg.rate
      u.pitch = seg.pitch
      u.volume = seg.volume
      u.onend = () => { spoken += 1; next(i + 1) }
      u.onerror = () => next(i + 1)
      synth.speak(u)
    }, seg.pauseMs)
  }
  synth.cancel()
  next(0)
  return () => {
    cancelled = true
    if (timer) clearTimeout(timer)
    synth.cancel()
    onDone()
  }
}

/**
 * Sprachmodus Stufe 2: spielt die ElevenLabs-Stimme ab, die die API-Schicht je Kundennachricht
 * liefert (GET …/messages/{id}/speech). Der Key bleibt im Backend. Kann die Stimme nicht geladen
 * oder abgespielt werden, ruft `onFail` genau einmal den Rückfall auf (Browser-Stimme, Stufe 1).
 */
export function speakCloud(url: string, onDone: () => void, onFail: () => void, win: Window = window): () => void {
  const audio = new (win as Window & { Audio: typeof Audio }).Audio(url)
  let finished = false
  const finish = (next: () => void) => { if (!finished) { finished = true; next() } }
  audio.onended = () => finish(onDone)
  audio.onerror = () => finish(onFail)
  audio.play().catch(() => finish(onFail))
  return () => { audio.pause(); finish(onDone) }
}
