// Ablauftests der Oberfläche gegen ein nachgebildetes Backend (kein Netz, kein Modell).
// Prüft: Fallwahl → Briefing → Start → Runde → Beenden mit Feedback → Auswertung,
// sowie Abbruch ohne Feedback und den Fehlerdialog mit „Erneut versuchen“ (gleiche request_id).

import { act, cleanup, render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import App from './App'
import { PAUSE_MS, resetPrivacyForTests } from './voice/useVoice'

const OPTIONS = {
  contract_version: '0.3',
  scenarios: [{ scenario_id: 'bereavement_payout', title: 'Auszahlungsverzögerung nach Todesfall', critical_rule: null }],
  difficulty_presets: { easy: 'Leicht', medium: 'Mittel', hard: 'Schwer' },
  training_modes: { training: 'Training', testing: 'Testing' },
  dimensions: { emotional_intensity: 'Emotionale Intensität' },
  criteria: { empathy: 'Empathie' },
  critical_rules: {},
}

function sessionView(over: Record<string, unknown> = {}) {
  return {
    contract_version: '0.3', session_id: 's1', version: 1, usage_mode: 'anonymous', training_mode: 'training',
    scenario_id: 'bereavement_payout', scenario_version: '1', knowledge_version: '1',
    difficulty: { preset: 'medium', emotional_intensity: 2, technical_complexity: 2, ambiguity: 2, conversational_dynamics: 2, information_load: 2 },
    coach_enabled: false, profile_id: null, consent_to_store: false, status: 'active', end_reason: null,
    snapshot_version: null, feedback_status: 'not_requested', feedback: null,
    messages: [{ id: 'm1', role: 'customer', turn: 0, text: 'Meier hier.', assisted: false }],
    ...over,
  }
}

const FEEDBACK = {
  rubric_version: 'r1', snapshot_version: 3, next_practice: 'Rückruftermin nennen.', coaching: null,
  criteria: [{ criterion_id: 'empathy', level: 'Gezeigt', rationale: 'Beileid ausgesprochen.',
    evidence: [{ message_id: 'm2', quote: 'Mein Beileid', assisted: false }] }],
  strengths: [], improvements: [], critical_findings: [],
}

type Handler = (url: string, init: RequestInit) => [number, unknown]
let handler: Handler
let calls: { url: string; body: Record<string, unknown> | null }[]

beforeEach(() => {
  calls = []
  vi.stubGlobal('fetch', vi.fn(async (url: string, init: RequestInit = {}) => {
    calls.push({ url, body: init.body ? JSON.parse(String(init.body)) : null })
    if (url.endsWith('/options')) return new Response(JSON.stringify(OPTIONS), { status: 200 })
    const [status, body] = handler(url, init)
    return new Response(body === undefined ? null : JSON.stringify(body), { status })
  }))
})
afterEach(() => { cleanup(); vi.unstubAllGlobals() })

async function startConversation() {
  const user = userEvent.setup()
  render(<App />)
  await user.click(await screen.findByRole('button', { name: 'Training starten' }))
  await user.click(await screen.findByRole('button', { name: /Auszahlungsverzögerung/ }))
  await user.click(screen.getByRole('button', { name: 'Gespräch starten' }))
  await screen.findByText('„Meier hier.“')
  return user
}

describe('App', () => {
  it('führt vom Start über eine Runde bis zur Auswertung mit Belegen', async () => {
    const turnView = sessionView({ version: 2, messages: [
      ...sessionView().messages,
      { id: 'm2', role: 'trainee', turn: 1, text: 'Mein Beileid', assisted: false },
      { id: 'm3', role: 'customer', turn: 1, text: 'Danke.', assisted: false },
    ] })
    handler = (url) => {
      if (url.endsWith('/sessions')) return [201, sessionView()]
      if (url.endsWith('/turns')) return [200, turnView]
      if (url.endsWith('/end')) return [200, { ...turnView, version: 3, status: 'completed', end_reason: 'user_finished', snapshot_version: 3 }]
      if (url.endsWith('/feedback')) return [200, { ...turnView, version: 4, status: 'completed', end_reason: 'user_finished',
        snapshot_version: 3, feedback_status: 'ready', feedback: FEEDBACK }]
      return [500, undefined]
    }
    const user = await startConversation()
    await user.type(screen.getByLabelText('Deine Antwort'), 'Mein Beileid')
    await user.click(screen.getByRole('button', { name: 'Senden' }))
    await screen.findByText('„Danke.“')

    await user.click(screen.getByRole('button', { name: 'Beenden' }))
    await user.click(screen.getByRole('button', { name: 'Beenden & Feedback erhalten' }))

    expect(await screen.findByText('Gut gemacht!')).toBeTruthy()
    expect(screen.getAllByText('Mein Beileid').length).toBeGreaterThan(0)
    expect(screen.getByText('Runde 1')).toBeTruthy()
    const ops = calls.map((c) => c.url.split('/').pop())
    expect(ops).toEqual(['options', 'sessions', 'turns', 'end', 'feedback'])
    expect(calls[3].body).toMatchObject({ action: 'finish', expected_version: 2 })
  })

  it('zeigt bei fehlendem Modell-Key den Grund und keinen sinnlosen Neuversuch', async () => {
    handler = (url) => {
      if (url.endsWith('/sessions')) return [201, sessionView()]
      if (url.endsWith('/end')) return [200, sessionView({ version: 2, status: 'completed', end_reason: 'user_finished', snapshot_version: 2 })]
      if (url.endsWith('/feedback')) return [503, { error: { code: 'MODEL_UNAVAILABLE',
        message: 'Feedback nicht verfügbar: BLABLADOR_API_KEY ist im Backend nicht eingerichtet.', retryable: false }, current: null }]
      return [500, undefined]
    }
    const user = await startConversation()
    await user.click(screen.getByRole('button', { name: 'Beenden' }))
    await user.click(screen.getByRole('button', { name: 'Beenden & Feedback erhalten' }))
    expect(await screen.findByText(/BLABLADOR_API_KEY ist im Backend nicht eingerichtet/)).toBeTruthy()
    expect(screen.queryByRole('button', { name: /Feedback erneut anfordern|Feedback ansehen/ })).toBeNull()
    expect(screen.getByRole('button', { name: 'Neue Übung' })).toBeTruthy()
  })

  it('bricht ohne Feedback ab und zeigt „Übung abgebrochen“', async () => {
    handler = (url) => {
      if (url.endsWith('/sessions')) return [201, sessionView()]
      if (url.endsWith('/end')) return [200, sessionView({ version: 2, status: 'aborted', end_reason: 'user_aborted' })]
      return [500, undefined]
    }
    const user = await startConversation()
    await user.click(screen.getByRole('button', { name: 'Beenden' }))
    await user.click(screen.getByRole('button', { name: 'Übung abbrechen' }))
    expect(await screen.findByText('Übung abgebrochen')).toBeTruthy()
    expect(screen.queryByRole('button', { name: 'Feedback ansehen' })).toBeNull()
    expect(calls.at(-1)?.body).toMatchObject({ action: 'abort' })
  })

  it('zeigt bei Eskalation „hat aufgelegt“ (Figma 17c) und lässt das Feedback freiwillig', async () => {
    handler = (url) => {
      if (url.endsWith('/sessions')) return [201, sessionView()]
      if (url.endsWith('/turns')) return [200, sessionView({ version: 2, status: 'completed', end_reason: 'escalation', snapshot_version: 2 })]
      return [500, undefined]
    }
    const user = await startConversation()
    await user.type(screen.getByLabelText('Deine Antwort'), 'Das ist nicht mein Problem.')
    await user.click(screen.getByRole('button', { name: 'Senden' }))
    expect(await screen.findByText('Frau Meier hat aufgelegt')).toBeTruthy()
    await user.click(screen.getByRole('button', { name: 'Ohne Feedback schließen' }))
    expect(screen.getByText('Gespräch eskaliert')).toBeTruthy()
    expect(calls.some((c) => c.url.endsWith('/feedback'))).toBe(false)
  })

  it('blendet im Testing-Modus Verlauf und Avatar aus (Figma 14)', async () => {
    handler = (url) => {
      if (url.endsWith('/sessions')) return [201, sessionView({ training_mode: 'testing' })]
      return [500, undefined]
    }
    const user = userEvent.setup()
    render(<App />)
    // Startseite (Figma 05): „Testing starten“ wählt den Modus vor.
    await user.click(await screen.findByRole('button', { name: 'Testing starten' }))
    await user.click(await screen.findByRole('button', { name: /Auszahlungsverzögerung/ }))
    expect(screen.getByRole('radio', { name: /Testing/ }).getAttribute('aria-checked')).toBe('true')
    await user.click(screen.getByRole('button', { name: 'Gespräch starten' }))
    expect(await screen.findByText('„Meier hier.“')).toBeTruthy()
    expect(screen.queryByText('Gesprächsverlauf')).toBeNull()
    expect(screen.queryByAltText('Claudia Meier')).toBeNull()
    expect(calls[1].body).toMatchObject({ training_mode: 'testing' })
  })

  it('Mikrofon im Dauerbetrieb: zeigt Text live, sendet nach der Sprechpause und hört danach weiter zu', async () => {
    resetPrivacyForTests()
    const instances: { onresult: ((e: unknown) => void) | null; onend: (() => void) | null }[] = []
    class FakeRecognition {
      lang = ''; continuous = false; interimResults = false
      onresult: ((e: unknown) => void) | null = null
      onerror = null
      onend: (() => void) | null = null
      start() {}
      stop() { this.onend?.() }
      abort() { this.onend?.() }
      constructor() { instances.push(this) }
    }
    vi.stubGlobal('webkitSpeechRecognition', FakeRecognition)
    handler = (url) => {
      if (url.endsWith('/sessions')) return [201, sessionView()]
      if (url.endsWith('/turns')) return [200, sessionView({ version: 2, messages: [
        ...sessionView().messages,
        { id: 'm2', role: 'trainee', turn: 1, text: 'Guten Tag, mein Beileid', assisted: false },
        { id: 'm3', role: 'customer', turn: 1, text: 'Danke.', assisted: false },
      ] })]
      return [500, undefined]
    }
    const user = await startConversation()
    await user.type(screen.getByLabelText('Deine Antwort'), 'Guten Tag,')
    await user.click(screen.getByRole('button', { name: 'Mikrofon: Mikrofon aus' }))
    expect(screen.getByText('Spracheingabe')).toBeTruthy()
    expect(instances).toHaveLength(0)
    await user.click(screen.getByRole('button', { name: 'Verstanden, Aufnahme starten' }))
    expect(instances).toHaveLength(1)

    const result = Object.assign([{ transcript: 'mein Beileid' }], { isFinal: true })
    act(() => instances[0].onresult?.({ resultIndex: 0, results: [result] }))
    expect((screen.getByLabelText('Deine Antwort') as HTMLTextAreaElement).value).toBe('Guten Tag, mein Beileid')

    // Nach der Sprechpause (PAUSE_MS) wird automatisch gesendet – ohne Klick auf „Senden“.
    await waitFor(() => expect(calls.some((c) => c.url.endsWith('/turns'))).toBe(true), { timeout: PAUSE_MS + 1500 })
    expect(calls.find((c) => c.url.endsWith('/turns'))?.body).toMatchObject({ text: 'Guten Tag, mein Beileid' })
    expect(await screen.findByText('„Danke.“')).toBeTruthy()

    // Danach hört es von selbst weiter zu; nur ein Klick schaltet es aus.
    await waitFor(() => expect(instances.length).toBeGreaterThanOrEqual(2))
    await user.click(screen.getByRole('button', { name: /^Mikrofon: (Hört zu …|Mikrofon an)$/ }))
    expect(screen.getByRole('button', { name: 'Mikrofon: Mikrofon aus' })).toBeTruthy()
  })

  it('zeigt ohne Spracherkennung im Browser das stumme Mikrofon, Text bleibt nutzbar', async () => {
    handler = (url) => (url.endsWith('/sessions') ? [201, sessionView()] : [500, undefined])
    await startConversation()
    const mic = screen.getByRole('button', { name: 'Mikrofon: Nicht verfügbar' }) as HTMLButtonElement
    expect(mic.disabled).toBe(true)
    expect((screen.getByLabelText('Deine Antwort') as HTMLTextAreaElement).disabled).toBe(false)
  })

  it('wiederholt eine fehlgeschlagene Runde mit derselben request_id', async () => {
    let attempts = 0
    handler = (url) => {
      if (url.endsWith('/sessions')) return [201, sessionView()]
      if (url.endsWith('/turns')) {
        attempts += 1
        if (attempts === 1) return [503, { error: { code: 'MODEL_UNAVAILABLE', message: 'weg', retryable: true }, current: sessionView() }]
        return [200, sessionView({ version: 2 })]
      }
      return [500, undefined]
    }
    const user = await startConversation()
    await user.type(screen.getByLabelText('Deine Antwort'), 'Hallo')
    await user.click(screen.getByRole('button', { name: 'Senden' }))
    expect(await screen.findByText('Verbindung unterbrochen')).toBeTruthy()
    await user.click(screen.getByRole('button', { name: 'Erneut versuchen' }))
    await waitFor(() => expect(attempts).toBe(2))
    const turns = calls.filter((c) => c.url.endsWith('/turns'))
    expect(turns[1].body?.request_id).toBe(turns[0].body?.request_id)
  })
})
