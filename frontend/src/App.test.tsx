// Ablauftests der Oberfläche gegen ein nachgebildetes Backend (kein Netz, kein Modell).
// Prüft: Fallwahl → Briefing → Start → Runde → Beenden mit Feedback → Auswertung,
// sowie Abbruch ohne Feedback und den Fehlerdialog mit „Erneut versuchen“ (gleiche request_id).

import medailleGold from './assets/figma/medaille-gold.svg'
import iconInfo from './assets/figma/icon-info.svg'
import { act, cleanup, render, screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import App from './App'
import { PAUSE_MS, resetPrivacyForTests } from './voice/useVoice'
import { LEARNING_PROFILE_KEY } from './state/useLearningProfile'
import { INTRO_SEEN_KEY } from './screens/IntroDialog'

const PERSONAS = [
  ['bereavement_payout', 'Auszahlung nach Todesfall', 'Claudia Meier'],
  ['bu_rejection', 'Abgelehnte BU-Leistung', 'Thomas Richter'],
  ['beneficiary_change', 'Begünstigten ändern', 'Heinrich Braun'],
  ['suspected_fraud', 'Unklarer Todesfall im Ausland', 'Markus Engel'],
  ['beneficiary_unmarried_partner', 'Unverheirateten Partner begünstigen', 'Laura Fischer'],
  ['beneficiary_children', 'Nach der Trennung die Kinder begünstigen', 'Julia Weber'],
  ['benefit_business_partner', 'Auszahlung für einen Geschäftspartner unter Zeitdruck', 'Andreas Schmitt'],
  ['benefit_bereavement_review', 'Todesfall prüfen und fehlende Nachweise klären', 'Sandra Keller'],
  ['benefit_identification', 'Auszahlung wartet auf Identifizierung', 'Bernd Krause'],
  ['benefit_inheritance', 'Erbnachweis und veraltete Anschrift klären', 'Daniel Hoffmann'],
  ['bu_rejection_assessment', 'BU-Ablehnung nach Gutachten besprechen', 'Julia Brandt'],
  ['bu_rejection_intermediary', 'BU-Ablehnung mit Einwand zum Vermittler klären', 'Martin Vogt'],
  ['household_cookie_jar', 'Keksdose nach Einbruch gestohlen', 'Karl Krümel'],
] as const

const OPTIONS = {
  contract_version: '0.3',
  scenarios: PERSONAS.map(([scenario_id, title], index) =>
    ({ scenario_id, title, critical_rule: null, turn_limit: 12, supports_variants: index < 4 })),
  // Wie GET /options des Backends: Die Figma-Namen kommen aus scenarios_v03 (keine Umbenennung im Frontend).
  difficulty_presets: { easy: 'Einsteiger', medium: 'Fortgeschritten', hard: 'Experte' },
  training_modes: { training: 'Training', testing: 'Simulation' },
  dimensions: { emotional_intensity: 'Emotionale Intensität' },
  criteria: { empathy: 'Empathie', next_step: 'Nächster Schritt' },
  practice_cases: {
    empathy: { scenario_id: 'bereavement_payout', reason: 'Übe, auf Trauer und den Druck durch die Wartezeit einzugehen.' },
    next_step: { scenario_id: 'suspected_fraud', reason: 'Übe, die nächsten Schritte der Prüfung verständlich zu vereinbaren.' },
  },
  critical_rules: {},
}

function sessionView(over: Record<string, unknown> = {}) {
  return {
    contract_version: '0.3', session_id: 's1', version: 1, usage_mode: 'anonymous', training_mode: 'training',
    scenario_id: 'bereavement_payout', scenario_version: '1', knowledge_version: '1',
    difficulty: { preset: 'medium', emotional_intensity: 2, technical_complexity: 2, ambiguity: 2, conversational_dynamics: 2, information_load: 2 },
    coach_enabled: false, profile_id: null, consent_to_store: false, status: 'active', end_reason: null,
    snapshot_version: null, feedback_status: 'not_requested', feedback: null,
    messages: [],
    ...over,
  }
}

const FEEDBACK = {
  rubric_version: 'r1', snapshot_version: 3, next_practice: 'Rückruftermin nennen.', coaching: null,
  criteria: [{ criterion_id: 'empathy', level: 'Gezeigt', rationale: 'Beileid ausgesprochen.',
    evidence: [{ message_id: 'm2', quote: 'Mein Beileid', assisted: false }] }],
  strengths: [], improvements: [], critical_findings: [],
}

type MockResponse = [number, unknown]
type Handler = (url: string, init: RequestInit) => MockResponse | Promise<MockResponse>
let handler: Handler
let calls: { url: string; body: Record<string, unknown> | null; visit: string | null }[]
let options: Record<string, unknown>

beforeEach(() => {
  calls = []
  options = OPTIONS
  localStorage.clear()
  // Die Einführung (Figma 02/03) gilt als gesehen, damit die Ablauftests direkt starten können;
  // die Tests der Einführung selbst entfernen den Eintrag wieder.
  sessionStorage.clear()
  sessionStorage.setItem(INTRO_SEEN_KEY, '1')
  vi.stubGlobal('fetch', vi.fn(async (url: string, init: RequestInit = {}) => {
    calls.push({ url, body: init.body ? JSON.parse(String(init.body)) : null,
      visit: new Headers(init.headers).get('X-ISE-Visit') })
    if (url.endsWith('/options')) return new Response(JSON.stringify(options), { status: 200 })
    const [status, body] = await handler(url, init)
    return new Response(body === undefined ? null : JSON.stringify(body), { status })
  }))
})
afterEach(() => { cleanup(); vi.unstubAllGlobals() })

/** Wartet, bis das Fenster „Verbindung wird aufgebaut …“ (Figma 12, 1,5 s) wieder geschlossen ist. */
async function waitConnected() {
  await waitFor(() => expect(screen.queryByRole('dialog', { name: 'Verbindung wird aufgebaut …' })).toBeNull(),
    { timeout: 3000 })
}

async function startConversation(mode: 'Training' | 'Simulation' = 'Training') {
  const user = userEvent.setup()
  render(<App />)
  await user.click(await screen.findByRole('button', { name: `${mode} starten` }))
  await user.click(await screen.findByRole('button', { name: 'Auszahlung nach Todesfall' }))
  await user.click(screen.getByRole('button', { name: 'Gespräch starten' }))
  await screen.findByText('Begrüße die Kundin oder den Kunden und stelle dich vor.')
  await waitConnected()
  return user
}

// Sichert den Ablauf der Oberfläche ab: Auswahl, Gespräch, Fehler- und Ladezustände, Feedback, Neue Übung.
describe('App', () => {
  it.each(['Training', 'Simulation'] as const)('ändert den Modellzugang im Overlay während %s', async (mode) => {
    let active = 'blablador'
    handler = (url, init) => {
      if (url.endsWith('/sessions')) return [201, sessionView({ training_mode: mode === 'Training' ? 'training' : 'testing' })]
      if (url.endsWith('/model-access')) {
        if (init.method === 'POST') {
          const input = JSON.parse(String(init.body))
          if (input.api_key === 'test-rejected') return [422, { error: { code: 'VALIDATION_ERROR', message: 'Zugriff abgelehnt' } }]
          active = input.provider
        }
        return [200, { provider: active, status: active === 'groq' ? 'verified' : 'configured' }]
      }
      if (url.endsWith('/turns')) return [200, sessionView({ training_mode: mode === 'Training' ? 'training' : 'testing',
        version: 2, messages: [
          { id: 'm1', role: 'trainee', turn: 1, text: 'Guten Tag', assisted: false },
          { id: 'm2', role: 'customer', turn: 1, text: 'Ich warte auf die Auszahlung.', assisted: false },
        ],
      })]
      return [500, undefined]
    }

    const user = await startConversation(mode)
    await user.type(screen.getByLabelText('Deine Antwort'), 'Guten Tag')
    await user.click(screen.getByRole('button', { name: /^Modellzugang$/ }))
    const dialog = within(screen.getByRole('dialog', { name: 'Modellzugang ändern' }))
    expect(await dialog.findByText('Aktiver Anbieter · Blablador')).toBeTruthy()
    const key = dialog.getByLabelText('Neuer API-Key') as HTMLInputElement
    expect(key.type).toBe('password')
    await user.selectOptions(dialog.getByLabelText('Anbieter'), 'groq')
    await user.type(key, 'test-rejected')
    await user.click(dialog.getByRole('button', { name: 'Prüfen und übernehmen' }))
    expect(await dialog.findByRole('alert')).toHaveProperty('textContent', 'Zugriff abgelehnt')
    expect(dialog.getByText('Aktiver Anbieter · Blablador')).toBeTruthy()
    await user.clear(key)
    await user.type(key, 'test-accepted')
    await user.click(dialog.getByRole('button', { name: 'Prüfen und übernehmen' }))
    expect(await dialog.findByText('Aktiver Anbieter · Groq')).toBeTruthy()
    expect(key.value).toBe('')
    await user.click(dialog.getByRole('button', { name: 'Modellzugang schließen' }))
    expect(screen.queryByRole('dialog')).toBeNull()
    expect((screen.getByLabelText('Deine Antwort') as HTMLTextAreaElement).value).toBe('Guten Tag')
    await user.click(screen.getByRole('button', { name: 'Senden' }))
    await waitFor(() => expect(calls.some(({ url }) => url.endsWith('/turns'))).toBe(true))
    const modelCalls = calls.filter(({ url }) => /\/model-access$|\/turns$|\/sessions$/.test(url))
    expect(modelCalls[0].visit).toMatch(/^[a-f0-9-]{36}$/)
    expect(new Set(modelCalls.map(({ visit }) => visit)).size).toBe(1)
    expect(calls.filter(({ url }) => url.endsWith('/sessions'))).toHaveLength(1)
  })

  it('führt vom Start über eine Runde bis zur Auswertung mit Belegen', async () => {
    const turnView = sessionView({ version: 2, messages: [
      ...sessionView().messages,
      { id: 'm2', role: 'trainee', turn: 1, text: 'Mein Beileid', assisted: false },
      { id: 'm3', role: 'customer', turn: 1, text: 'Danke.', assisted: false },
    ] })
    handler = (url) => {
      if (url.endsWith('/sessions')) return [201, sessionView()]
      if (url.endsWith('/sessions/s1')) return [204, undefined]
      if (url.includes('/scenario-variants/')) return [200, {
        template_id: 'bereavement_payout', criterion_id: 'empathy', scenario_id: 'bereavement_payout_variant_empathy_a',
      }]
      if (url.endsWith('/overall-feedback')) return [200, {
        total: 1, by_mode: { training: 1, testing: 0 },
        criteria: { empathy: { Gezeigt: 1, 'Teilweise gezeigt': 0, Übungsbedarf: 0 } },
        strengths: [], focus: null,
      }]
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
    await user.click(screen.getByRole('button', { name: 'Auflegen & zum Feedback' }))

    const heading = await screen.findByRole('heading', { name: 'Gut gemacht!' })
    // Figma 19: Medaille in der Ergebniskarte, wenn es keinen kritischen Befund gibt; alle Kriterien
    // „Gezeigt“ ergeben Gold (Entscheidung 04.12.), sichtbar auch als Name neben „Dein Feedback“.
    expect(heading.closest('.zusammenfassung')?.querySelector('.zusammenfassung__medaille')?.getAttribute('src'))
      .toBe(medailleGold)
    expect(screen.getByRole('img', { name: 'Gold-Medaille' })).toBeTruthy()
    expect(screen.getByText('Gold-Medaille', { selector: '.medaille-name' })).toBeTruthy()
    expect(screen.getAllByText('Mein Beileid').length).toBeGreaterThan(0)
    expect(screen.getByText('Runde 1')).toBeTruthy()
    const ops = calls.map((c) => c.url.split('/').pop())
    expect(ops).toEqual(['options', 'sessions', 'turns', 'end', 'feedback'])
    expect(calls[3].body).toMatchObject({ action: 'finish', expected_version: 2 })
    expect(localStorage.getItem(LEARNING_PROFILE_KEY)).toBeNull()

    await user.click(screen.getByRole('button', { name: 'Mein Fortschritt' }))
    expect(await screen.findByRole('heading', { name: '1 bewertete Übung' })).toBeTruthy()
    expect(screen.getByRole('rowheader', { name: 'Empathie' })).toBeTruthy()
    await user.click(screen.getByRole('button', { name: 'Zurück zur Auswertung' }))
    await user.click(screen.getByRole('button', { name: 'Neue Variante' }))
    expect(await screen.findByRole('heading', { name: 'Szenario: Auszahlung nach Todesfall' })).toBeTruthy()
    expect(screen.getByRole('button', { name: 'Neu generieren' })).toBeTruthy()
    expect(screen.getByText('Anderer Fall')).toBeTruthy()
    expect(calls.filter(({ url }) => url.endsWith('/sessions'))).toHaveLength(1)
    await user.click(screen.getByRole('button', { name: 'Zurück zu den Szenarien' }))
    await user.click(await screen.findByRole('button', { name: 'Gesamtfeedback' }))
    expect(await screen.findByRole('heading', { name: '1 bewertete Übung' })).toBeTruthy()
    expect(calls.filter(({ url }) => url.endsWith('/overall-feedback')).map(({ body }) => body))
      .toEqual(Array(2).fill({ exercises: [{ training_mode: 'training', criteria: { empathy: 'Gezeigt' } }] }))
  })

  it('zeigt bei einem kritischen Befund ein Hinweissymbol und das Originalzitat', async () => {
    const quote = 'Ich zahle morgen garantiert aus.'
    const turnView = sessionView({ version: 2, messages: [
      { id: 'm2', role: 'trainee', turn: 1, text: quote, assisted: false },
      { id: 'm3', role: 'customer', turn: 1, text: 'Ist die Auszahlung sicher?', assisted: false },
    ] })
    const completed = { ...turnView, version: 3, status: 'completed', end_reason: 'user_finished', snapshot_version: 3 }
    handler = (url) => {
      if (url.endsWith('/sessions')) return [201, sessionView()]
      if (url.endsWith('/turns')) return [200, turnView]
      if (url.endsWith('/end')) return [200, completed]
      if (url.endsWith('/feedback')) return [200, {
        ...completed, version: 4, feedback_status: 'ready',
        feedback: { ...FEEDBACK, critical_findings: [{
          rule_id: 'auszahlung_termin_offen', reason: 'Unbelegte Auszahlungszusage.',
          evidence: [{ message_id: 'm2', quote, assisted: false }],
        }] },
      }]
      return [500, undefined]
    }
    const user = await startConversation()
    await user.type(screen.getByLabelText('Deine Antwort'), quote)
    await user.click(screen.getByRole('button', { name: 'Senden' }))
    await screen.findByText('„Ist die Auszahlung sicher?“')
    await user.click(screen.getByRole('button', { name: 'Beenden' }))
    await user.click(screen.getByRole('button', { name: 'Auflegen & zum Feedback' }))

    const heading = await screen.findByRole('heading', { name: 'Hier lohnt sich Übung' })
    expect(heading.closest('.zusammenfassung')?.querySelector('.zusammenfassung__symbol--hinweis img')?.getAttribute('src'))
      .toBe(iconInfo)
    expect(screen.getByRole('region', { name: 'Kritische Befunde' }).textContent).toContain(quote)
  })

  it('bietet nach einem bestätigten Feedback-502 einen manuellen Neuversuch an', async () => {
    const completed = sessionView({ version: 3, status: 'completed', end_reason: 'user_finished', snapshot_version: 3 })
    handler = (url, init) => {
      if (url.endsWith('/sessions')) return [201, sessionView()]
      if (url.endsWith('/end')) return [200, completed]
      if (url.endsWith('/feedback')) {
        const { expected_version: version } = JSON.parse(String(init.body))
        if (version === 5) {
          return [200, { ...completed, version: 7, feedback_status: 'ready', feedback: FEEDBACK }]
        }
        return [502, { error: { code: 'MODEL_OUTPUT_INVALID', message: 'Feedback konnte nicht erstellt werden.', retryable: true },
          current: { ...completed, version: version + 2, feedback_status: 'failed' } }]
      }
      return [500, undefined]
    }
    const user = await startConversation()
    await user.click(screen.getByRole('button', { name: 'Beenden' }))
    await user.click(screen.getByRole('button', { name: 'Auflegen & zum Feedback' }))
    const retry = await screen.findByRole('button', { name: 'Feedback erneut anfordern' })
    expect(calls.filter(({ url }) => url.endsWith('/feedback'))).toHaveLength(1)
    await user.click(retry)
    expect(await screen.findByRole('heading', { name: 'Gut gemacht!' })).toBeTruthy()
    const feedbackCalls = calls.filter(({ url }) => url.endsWith('/feedback')).map(({ body }) => body)
    expect(feedbackCalls.map((body) => body?.expected_version)).toEqual([3, 5])
    expect(feedbackCalls[0]?.request_id).not.toEqual(feedbackCalls[1]?.request_id)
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
    await user.click(screen.getByRole('button', { name: 'Auflegen & zum Feedback' }))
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
    await user.click(screen.getByRole('button', { name: 'Neue Übung' }))
    await user.click(await screen.findByRole('button', { name: 'Gesamtfeedback' }))
    expect(screen.getByText('Noch keine bewertete Übung in diesem Besuch.')).toBeTruthy()
    expect(calls.some(({ url }) => url.endsWith('/overall-feedback'))).toBe(false)
  })

  it('speichert nach Zustimmung nur Kriterien, lädt das Profil neu und löscht es auf Wunsch', async () => {
    const endView = sessionView({ version: 3, status: 'completed', snapshot_version: 3, end_reason: 'user_finished' })
    handler = (url) => {
      if (url.endsWith('/sessions')) return [201, sessionView()]
      if (url.endsWith('/turns')) return [200, sessionView({ version: 2 })]
      if (url.endsWith('/end')) return [200, endView]
      if (url.endsWith('/feedback')) return [200, { ...endView, version: 4, feedback_status: 'ready', feedback: FEEDBACK }]
      if (url.endsWith('/overall-feedback')) return [200, {
        total: 1, by_mode: { training: 1, testing: 0 }, criteria: {}, strengths: [], focus: 'empathy',
      }]
      return [500, undefined]
    }
    const user = userEvent.setup()
    const first = render(<App />)
    await user.click(screen.getByRole('button', { name: 'Mein Profil' }))
    expect(localStorage.getItem(LEARNING_PROFILE_KEY)).toBeNull()
    await user.click(screen.getByRole('button', { name: 'Ja, Trainingsprofil anlegen' }))
    expect(localStorage.getItem(LEARNING_PROFILE_KEY)).toBe('[]')
    await user.click(screen.getByRole('button', { name: 'Zurück zu den Szenarien' }))
    await user.click(await screen.findByRole('button', { name: 'Auszahlung nach Todesfall' }))
    await user.click(screen.getByRole('button', { name: 'Gespräch starten' }))
    await screen.findByText('Begrüße die Kundin oder den Kunden und stelle dich vor.')
    await user.type(screen.getByLabelText('Deine Antwort'), 'Mein Beileid')
    await user.click(screen.getByRole('button', { name: 'Senden' }))
    await user.click(await screen.findByRole('button', { name: 'Beenden' }))
    await user.click(screen.getByRole('button', { name: 'Auflegen & zum Feedback' }))
    await screen.findByText('Gut gemacht!')
    const rated = [{ training_mode: 'training', criteria: { empathy: 'Gezeigt' } }]
    expect(JSON.parse(localStorage.getItem(LEARNING_PROFILE_KEY) ?? 'null')).toEqual(rated)
    first.unmount()

    render(<App />)
    await user.click(screen.getByRole('button', { name: 'Mein Profil' }))
    expect(await screen.findByRole('heading', { name: '1 bewertete Übung' })).toBeTruthy()
    expect(calls.at(-1)?.body).toEqual({ exercises: rated })
    await user.click(screen.getByRole('button', { name: 'Trainingsprofil löschen' }))
    expect(screen.getByRole('dialog', { name: 'Trainingsprofil löschen?' })).toBeTruthy()
    await user.click(screen.getByRole('button', { name: 'Abbrechen' }))
    expect(localStorage.getItem(LEARNING_PROFILE_KEY)).not.toBeNull()
    await user.click(screen.getByRole('button', { name: 'Trainingsprofil löschen' }))
    await user.click(screen.getByRole('button', { name: 'Profil und Daten löschen' }))
    expect(localStorage.getItem(LEARNING_PROFILE_KEY)).toBeNull()
    expect(screen.queryByRole('heading', { name: '1 bewertete Übung' })).toBeNull()
    expect(screen.getByRole('button', { name: 'Ja, Trainingsprofil anlegen' })).toBeTruthy()
  })

  it('zeigt die Entwicklung aus gespeicherten Trainings und Simulationen mit einem Übungstipp', async () => {
    const saved = [
      { training_mode: 'training', criteria: { empathy: 'Übungsbedarf' } },
      { training_mode: 'testing', criteria: { empathy: 'Gezeigt' } },
      { training_mode: 'training', criteria: { empathy: 'Gezeigt' } },
      { training_mode: 'testing', criteria: { empathy: 'Teilweise gezeigt' } },
    ]
    localStorage.setItem(LEARNING_PROFILE_KEY, JSON.stringify(saved))
    handler = (url) => {
      if (url.endsWith('/overall-feedback')) return [200, {
        total: 4, by_mode: { training: 2, testing: 2 }, strengths: [], focus: 'empathy',
        criteria: { empathy: { Gezeigt: 2, 'Teilweise gezeigt': 1, Übungsbedarf: 1 } },
        progress: {
          training: { empathy: { sample_size: 1, earlier: 0, recent: 2 } },
          testing: { empathy: { sample_size: 1, earlier: 2, recent: 1 } },
        },
        practice: ['empathy'],
      }]
      return [500, undefined]
    }
    const user = userEvent.setup()
    render(<App />)
    await user.click(screen.getByRole('button', { name: 'Mein Profil' }))
    expect(await screen.findByRole('heading', { name: 'Mein Fortschritt' })).toBeTruthy()
    expect(screen.getByText('Verbessert')).toBeTruthy()
    expect(screen.getByText('Gesunken')).toBeTruthy()
    expect(screen.getAllByRole('meter', { name: 'Empathie: Zuletzt' }).map((meter) => meter.getAttribute('value')))
      .toEqual(['2', '1'])
    expect(screen.getByText('Benenne, was die Kundin oder den Kunden belastet, und erkenne das Gefühl an.')).toBeTruthy()
    expect(calls.at(-1)?.body).toEqual({ exercises: saved })
    const suggested = screen.getByRole('button', { name: 'Fall üben: Auszahlung nach Todesfall' })
    expect(screen.getByText('Übe, auf Trauer und den Druck durch die Wartezeit einzugehen.')).toBeTruthy()
    expect(screen.queryByRole('button', { name: 'Fall üben: Unklarer Todesfall im Ausland' })).toBeNull()
    expect(screen.getByRole('button', { name: 'Szenario zum Üben auswählen' })).toBeTruthy()
    await user.click(suggested)
    expect(screen.getByRole('heading', { name: 'Szenario: Auszahlung nach Todesfall' })).toBeTruthy()
    expect(calls.some(({ url }) => url.endsWith('/sessions'))).toBe(false)
    await user.click(screen.getByRole('button', { name: 'Zurück zu den Szenarien' }))
    expect(await screen.findByRole('button', { name: 'Auszahlung nach Todesfall' })).toBeTruthy()
  })

  it('lässt den Übungsfokus im Gesamtfeedback ohne Profil oder Bewertungen frei wählen', async () => {
    const user = userEvent.setup()
    render(<App />)
    await user.click(await screen.findByRole('button', { name: 'Training starten' }))
    await user.click(await screen.findByRole('button', { name: 'Gesamtfeedback' }))
    expect(screen.queryByRole('button', { name: /^Fall üben/ })).toBeNull()
    await user.click(screen.getByRole('button', { name: 'Nächster Schritt' }))
    expect(screen.getByText('Markus Engel')).toBeTruthy()
    expect(screen.getByRole('button', { name: 'Fall üben: Unklarer Todesfall im Ausland' })).toBeTruthy()
    await user.click(screen.getByRole('button', { name: 'Szenario zum Üben auswählen' }))
    expect(await screen.findByRole('button', { name: 'Begünstigten ändern' })).toBeTruthy()
    await user.click(screen.getByRole('button', { name: 'Gesamtfeedback' }))
    await user.click(screen.getByRole('button', { name: 'Nächster Schritt' }))
    await user.click(screen.getByRole('button', { name: 'Fall üben: Unklarer Todesfall im Ausland' }))
    expect(screen.getByRole('heading', { name: 'Szenario: Unklarer Todesfall im Ausland' })).toBeTruthy()
    expect(calls.every(({ url }) => url.endsWith('/options'))).toBe(true)
    expect(localStorage.getItem(LEARNING_PROFILE_KEY)).toBeNull()
  })

  it('übernimmt Fokus, Schwierigkeit und Modus beim freiwilligen Variantenwechsel', async () => {
    const first = 'suspected_fraud_variant_next_step_a'
    const second = 'suspected_fraud_variant_next_step_b'
    handler = (url) => {
      if (url.includes('/scenario-variants/')) return [200, {
        template_id: 'suspected_fraud', criterion_id: 'next_step',
        scenario_id: url.includes('exclude=') ? second : first,
      }]
      if (url.endsWith('/sessions')) return [201, sessionView({ scenario_id: second, training_mode: 'testing',
        difficulty: { ...sessionView().difficulty, preset: 'hard' } })]
      return [500, undefined]
    }

    const user = userEvent.setup()
    render(<App />)
    await user.click(screen.getByRole('button', { name: 'Simulation starten' }))
    await user.click(await screen.findByRole('button', { name: /Schwierigkeit/ }))
    await user.click(screen.getByRole('button', { name: 'Experte' }))
    await user.click(screen.getByRole('button', { name: 'Gesamtfeedback' }))
    await user.click(screen.getByRole('button', { name: 'Nächster Schritt' }))
    await user.click(screen.getByRole('button', { name: 'Fall üben: Unklarer Todesfall im Ausland' }))
    await user.click(screen.getByRole('button', { name: 'Neu generieren' }))
    await screen.findByText('Anderer Fall')
    await user.click(screen.getByRole('button', { name: 'Leitfaden ansehen' }))
    expect(screen.getByText('Vorhandene Angaben im Gespräch abgleichen')).toBeTruthy()
    expect(screen.queryByText(/Personenakte öffnen/)).toBeNull()
    await user.click(screen.getByRole('button', { name: /^Schließen$/ }))
    expect(screen.queryByText('Markus Engel')).toBeNull()
    expect(screen.getByText('Experte')).toBeTruthy()
    expect(screen.getByText('Nächster Schritt')).toBeTruthy()
    // Modus kam von der Startseite (Figma 08g): nur „Simulation“, keine Auswahl mehr.
    expect(screen.getByRole('heading', { name: 'So übst du diesen Fall' })).toBeTruthy()
    expect(screen.queryByRole('radio')).toBeNull()

    await user.click(screen.getByRole('button', { name: 'Neu generieren' }))
    expect(calls.filter(({ url }) => url.includes('/scenario-variants/')).map(({ url }) => url.split('?')[1]))
      .toEqual(['focus=next_step', `focus=next_step&exclude=${first}`])
    expect(calls.some(({ url }) => url.endsWith('/sessions'))).toBe(false)

    await user.click(await screen.findByRole('button', { name: 'Gespräch starten' }))
    expect(await screen.findByText('Unklarer Todesfall im Ausland')).toBeTruthy()
    await user.click(screen.getByRole('button', { name: /^Akte$/ }))
    expect(screen.getByText('Für diesen Fall gibt es keine Personenakte.')).toBeTruthy()
    expect(calls.at(-1)?.body).toMatchObject({
      scenario_id: second, training_mode: 'testing', difficulty_preset: 'hard',
    })
  })

  it('ignoriert verspätete Varianten nach Abbruch und bietet bei Fehler einen Neuversuch an', async () => {
    const selection = { scenario_id: 'bereavement_payout_variant_empathy_a',
      template_id: 'bereavement_payout', criterion_id: 'empathy' }
    let respond!: (result: MockResponse) => void
    let variants = 0
    handler = (url) => {
      if (!url.includes('/scenario-variants/')) return [500, undefined]
      variants += 1
      if (variants === 1) return new Promise((resolve) => { respond = resolve })
      if (variants === 2) return [503, { error: { code: 'MODEL_UNAVAILABLE', message: 'Dienst nicht erreichbar' } }]
      return [200, selection]
    }

    const user = userEvent.setup()
    render(<App />)
    await user.click(screen.getByRole('button', { name: 'Training starten' }))
    await user.click(await screen.findByRole('button', { name: 'Auszahlung nach Todesfall' }))
    await user.click(screen.getByRole('button', { name: 'Neu generieren' }))
    const dialog = screen.getByRole('dialog', { name: 'Neue Variante wird vorbereitet' })
    expect((screen.getByRole('button', { name: 'Gespräch starten' }) as HTMLButtonElement).disabled).toBe(true)
    await user.click(within(dialog).getByRole('button', { name: 'Abbrechen' }))
    await act(async () => { respond([200, selection]) })
    expect(screen.queryByText('Anderer Fall')).toBeNull()
    expect(screen.queryByRole('dialog')).toBeNull()

    await user.click(screen.getByRole('button', { name: 'Neu generieren' }))
    expect(await screen.findByRole('alert')).toHaveProperty('textContent',
      expect.stringContaining('Dienst nicht erreichbar'))
    await user.click(screen.getByRole('button', { name: 'Erneut versuchen' }))
    expect(await screen.findByText('Anderer Fall')).toBeTruthy()
    expect(calls.some(({ url }) => url.endsWith('/sessions'))).toBe(false)
  })

  it('zeigt die Figma-Bezeichnungen und startet eine Simulation mit den API-IDs', async () => {
    handler = (url) => {
      if (url.endsWith('/sessions')) return [201, sessionView({ training_mode: 'testing',
        difficulty: { ...sessionView().difficulty, preset: 'hard' } })]
      return [500, undefined]
    }
    const user = userEvent.setup()
    render(<App />)
    // Startseite (Figma 05): „Simulation starten“ wählt den Modus vor.
    await user.click(await screen.findByRole('button', { name: 'Simulation starten' }))
    await screen.findByText('Fortgeschritten')
    expect(screen.getByText('Lebensversicherung · Trauer')).toBeTruthy()
    expect(screen.getByRole('button', { name: 'Auszahlung nach Todesfall' }).getAttribute('aria-describedby')).toBe('fallinfo-bereavement_payout')
    await user.click(screen.getByRole('button', { name: /Schwierigkeit/ }))
    await user.click(screen.getByRole('button', { name: 'Experte' }))
    await user.click(screen.getByRole('button', { name: 'Auszahlung nach Todesfall' }))
    expect(screen.getByRole('heading', { name: 'Szenario: Auszahlung nach Todesfall' })).toBeTruthy()
    expect(screen.getByText('Experte')).toBeTruthy()
    // Modus kam von der Startseite (Figma 08g): nur „Simulation“, keine Auswahl mehr.
    expect(screen.getByRole('heading', { name: 'So übst du diesen Fall' })).toBeTruthy()
    expect(screen.queryByRole('radio')).toBeNull()
    // Figma 08b/08h: Der Gesprächsleitfaden öffnet sich als Overlay, auch im Simulations-Briefing.
    await user.click(screen.getByRole('button', { name: 'Leitfaden ansehen' }))
    expect(within(screen.getByRole('dialog', { name: 'Gesprächsleitfaden' })).getByText('Daten abgleichen')).toBeTruthy()
    await user.click(screen.getByRole('button', { name: 'Schließen' }))
    await user.click(screen.getByRole('button', { name: 'Gespräch starten' }))
    await screen.findByText('Begrüße die Kundin oder den Kunden und stelle dich vor.')
    expect(screen.getByLabelText('Deine Antwort')).toBeTruthy()
    expect(screen.queryByRole('complementary', { name: 'Gesprächsverlauf' })).toBeNull()
    expect(screen.queryByAltText('Claudia Meier')).toBeNull()
    expect(calls.at(-1)?.body).toMatchObject({
      scenario_id: 'bereavement_payout', training_mode: 'testing', difficulty_preset: 'hard',
    })
  })

  it('lässt über „Szenarien“ beide Modi wählen und startet die Auszahlung immer mit dem Hauptfall (Figma 08)', async () => {
    options = { ...OPTIONS, scenarios: OPTIONS.scenarios.map((card) => ({ ...card, starts_with_main: true })) }
    handler = () => [500, undefined]
    vi.spyOn(Math, 'random').mockReturnValue(0.99)
    const user = userEvent.setup()
    render(<App />)
    await user.click(await screen.findByRole('button', { name: 'Training starten' }))
    await user.click(screen.getByRole('button', { name: 'Szenarien' }))
    await user.click(await screen.findByRole('button', { name: 'Auszahlung nach Todesfall' }))
    expect(screen.getByRole('heading', { name: 'Wie möchtest du diesen Fall üben?' })).toBeTruthy()
    expect(screen.getByRole('radio', { name: /Simulation/ })).toBeTruthy()
    vi.restoreAllMocks()
  })

  // Datenschutz: Mit Cloud-Stimme nennt das Briefing die Übermittlung an ElevenLabs.
  it.each([[true, 1], [false, 0]])('nennt ElevenLabs im Briefing nur mit Cloud-Stimme (%s)', async (cloud, count) => {
    options = { ...OPTIONS, cloud_voice: cloud }
    handler = () => [500, undefined]
    const user = userEvent.setup()
    render(<App />)
    await user.click(await screen.findByRole('button', { name: 'Training starten' }))
    await user.click(await screen.findByRole('button', { name: 'Auszahlung nach Todesfall' }))
    // Figma 08f: Vom Start aus gilt der gewählte Modus, Simulation ist nicht mehr wählbar.
    expect(screen.getByRole('heading', { name: 'So übst du diesen Fall' })).toBeTruthy()
    expect(screen.queryByRole('radio', { name: /Simulation/ })).toBeNull()
    expect(screen.queryAllByText(/an ElevenLabs übermittelt/)).toHaveLength(count)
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

  // Ohne Gruppen im Backend (älteres /options) ist jeder Fall eine eigene Karte; der Name der Persona
  // erscheint wie in Figma 08 nicht im Briefing, sondern erst im Gespräch.
  it.each(PERSONAS)('startet %s ohne Gruppierung direkt', async (scenarioId, title, persona) => {
    handler = (url) => url.endsWith('/sessions')
      ? [201, sessionView({ scenario_id: scenarioId })] : [500, undefined]
    const user = userEvent.setup()
    render(<App />)
    await user.click(await screen.findByRole('button', { name: 'Training starten' }))
    await user.click(await screen.findByRole('button', { name: title }))
    expect(screen.getByRole('heading', { name: `Szenario: ${title}` })).toBeTruthy()
    expect(screen.queryByText(persona)).toBeNull()
    await user.click(screen.getByRole('button', { name: 'Gespräch starten' }))
    expect(await screen.findByText(title)).toBeTruthy()
    expect(calls.at(-1)?.body?.scenario_id).toBe(scenarioId)
  })

  it('zeigt das Auflegen der Persona und bietet Feedback freiwillig an', async () => {
    handler = (url) => {
      if (url.endsWith('/sessions')) return [201, sessionView()]
      if (url.endsWith('/turns')) return [200, sessionView({
        version: 2, status: 'completed', end_reason: 'escalation', snapshot_version: 2,
      })]
      return [500, undefined]
    }
    const user = await startConversation()
    await user.type(screen.getByLabelText('Deine Antwort'), 'Die Bearbeitung läuft noch.')
    await user.click(screen.getByRole('button', { name: 'Senden' }))
    const hangup = await screen.findByRole('dialog', { name: 'Frau Meier hat aufgelegt' })
    // Figma 17c (Training).
    expect(within(hangup).getByText('Im Feedback erfährst du, woran es lag.')).toBeTruthy()
    expect(within(hangup).getByRole('button', { name: 'Zum Feedback' })).toBeTruthy()
    await user.click(within(hangup).getByRole('button', { name: 'Ohne Feedback schließen' }))
    expect(screen.queryByRole('dialog', { name: 'Frau Meier hat aufgelegt' })).toBeNull()
    expect(screen.getByRole('button', { name: 'Feedback ansehen' })).toBeTruthy()
    expect(calls.some(({ url }) => url.endsWith('/feedback'))).toBe(false)
  })

  it('wiederholt eine fehlgeschlagene Runde mit derselben request_id und leert das Feld nach Erfolg', async () => {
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
    expect((screen.getByLabelText('Deine Antwort') as HTMLTextAreaElement).value).toBe('Hallo')
    await user.click(screen.getByRole('button', { name: 'Erneut versuchen' }))
    await waitFor(() => expect((screen.getByLabelText('Deine Antwort') as HTMLTextAreaElement).value).toBe(''))
    await waitFor(() => expect(attempts).toBe(2))
    const turns = calls.filter((c) => c.url.endsWith('/turns'))
    expect(turns[1].body?.request_id).toBe(turns[0].body?.request_id)
  })

  // Figma 16: Pause im Training hält die Gesprächszeit an; „Gespräch beenden“ führt zum Beenden-Dialog (17).
  it('pausiert das Training mit angehaltener Zeit und führt aus der Pause zum Beenden', async () => {
    handler = (url) => (url.endsWith('/sessions') ? [201, sessionView()] : [500, undefined])
    const user = await startConversation()
    await user.click(screen.getByRole('button', { name: 'Pause' }))
    const pause = await screen.findByRole('dialog', { name: 'Gespräch pausiert' })
    expect(within(pause).getByText(/Frau Meier wartet auf dich/)).toBeTruthy()
    expect(within(pause).getByText(/Gesprächszeit angehalten bei \d\d:\d\d/)).toBeTruthy()
    await user.click(within(pause).getByRole('button', { name: 'Fortsetzen' }))
    expect(screen.queryByRole('dialog', { name: 'Gespräch pausiert' })).toBeNull()
    await user.click(screen.getByRole('button', { name: 'Pause' }))
    await user.click(within(await screen.findByRole('dialog', { name: 'Gespräch pausiert' }))
      .getByRole('button', { name: 'Gespräch beenden' }))
    const end = await screen.findByRole('dialog', { name: 'Gespräch beenden?' })
    expect(within(end).getByText(/Minuten mit Frau Meier gesprochen/)).toBeTruthy()
  })

  // Review-Befund 5b: Simulation „Nur Audio“ blendet den Kundentext aus; Text-Fallback bei
  // Audiofehler oder über „Zu Text wechseln“. Browser-Stimme nachgebildet (gelingt oder scheitert).
  async function simulationWithVoice(fails: boolean) {
    class FakeUtterance {
      onend: (() => void) | null = null
      onerror: (() => void) | null = null
      lang = ''; voice = null; rate = 1; pitch = 1; volume = 1
      text: string
      constructor(text: string) { this.text = text }
    }
    vi.stubGlobal('SpeechSynthesisUtterance', FakeUtterance)
    vi.stubGlobal('speechSynthesis', {
      getVoices: () => [], cancel() {},
      speak(u: FakeUtterance) { setTimeout(() => (fails ? u.onerror : u.onend)?.(), 0) },
    })
    const opened = sessionView({ training_mode: 'testing' })
    handler = (url) => {
      if (url.endsWith('/sessions')) return [201, opened]
      if (url.endsWith('/turns')) return [200, { ...opened, version: 2, messages: [
        { id: 'm2', role: 'trainee', turn: 1, text: 'Guten Tag', assisted: false },
        { id: 'm3', role: 'customer', turn: 1, text: 'Ich warte seit Wochen.', assisted: false },
      ] }]
      return [500, undefined]
    }
    const user = userEvent.setup()
    render(<App />)
    await user.click(await screen.findByRole('button', { name: 'Simulation starten' }))
    await user.click(await screen.findByRole('button', { name: 'Auszahlung nach Todesfall' }))
    await user.click(screen.getByRole('button', { name: 'Gespräch starten' }))
    await user.type(await screen.findByLabelText('Deine Antwort'), 'Guten Tag')
    await user.click(screen.getByRole('button', { name: 'Senden' }))
    return user
  }

  it('blendet in der Simulation mit funktionierender Stimme den Kundentext aus und zeigt ihn auf Wunsch', async () => {
    const user = await simulationWithVoice(false)
    expect(await screen.findByText('Frau Meier hat geantwortet')).toBeTruthy()
    expect(screen.queryByText('„Ich warte seit Wochen.“')).toBeNull()
    expect(screen.getByText('Nur Audio – hör aufmerksam zu')).toBeTruthy()
    await user.click(screen.getByRole('button', { name: 'Zu Text wechseln' }))
    expect(screen.getByText('„Ich warte seit Wochen.“')).toBeTruthy()
    expect(screen.queryByRole('button', { name: 'Zu Text wechseln' })).toBeNull()
  })

  // Entscheidung 04.12.: Auch im Training liest die Kundin bzw. der Kunde von Anfang an vor
  // (vorher nur in der Simulation); der Knopf „Vorlesen an/aus“ schaltet es ab.
  it('liest im Training von Anfang an vor und lässt sich ausschalten', async () => {
    vi.stubGlobal('SpeechSynthesisUtterance', class {
      onend = null; onerror = null; lang = ''; voice = null; rate = 1; pitch = 1; volume = 1
      text: string
      constructor(text: string) { this.text = text }
    })
    const spoken: string[] = []
    vi.stubGlobal('speechSynthesis', {
      getVoices: () => [], cancel() {},
      speak(u: { text: string }) { spoken.push(u.text) },
    })
    handler = (url) => {
      if (url.endsWith('/sessions')) return [201, sessionView()]
      if (url.endsWith('/turns')) return [200, sessionView({ version: 2, messages: [
        ...sessionView().messages,
        { id: 'm2', role: 'trainee', turn: 1, text: 'Guten Tag', assisted: false },
        { id: 'm3', role: 'customer', turn: 1, text: 'Danke.', assisted: false },
      ] })]
      return [500, undefined]
    }
    const user = await startConversation('Training')
    const toggle = screen.getByRole('button', { name: 'Vorlesen an' })
    expect(toggle.getAttribute('aria-pressed')).toBe('true')
    await user.type(screen.getByLabelText('Deine Antwort'), 'Guten Tag')
    await user.click(screen.getByRole('button', { name: 'Senden' }))
    // Kundenantwort wird vorgelesen (speak startet jeden Abschnitt per setTimeout) und bleibt lesbar.
    await waitFor(() => expect(spoken.join(' ')).toContain('Danke'))
    expect(screen.getByText('„Danke.“')).toBeTruthy()
    await user.click(screen.getByRole('button', { name: 'Vorlesen an' }))
    expect(screen.getByRole('button', { name: 'Vorlesen aus' })).toBeTruthy()
  })

  it('zeigt in der Simulation den Kundentext, wenn die Stimme ausfällt', async () => {
    await simulationWithVoice(true)
    expect(await screen.findByText('„Ich warte seit Wochen.“')).toBeTruthy()
    expect(screen.getByText('Stimme gerade nicht verfügbar – Text wird angezeigt')).toBeTruthy()
    expect(screen.queryByRole('button', { name: 'Zu Text wechseln' })).toBeNull()
  })

  // Figma 16b: In der Simulation heißt der Knopf „Halten“; Anrede im Dativ (Figma 17: „mit Herrn …“).
  it('hält in der Simulation in der Warteschleife und nennt Herrn Richter im Dativ', async () => {
    handler = (url) => (url.endsWith('/sessions')
      ? [201, sessionView({ scenario_id: 'bu_rejection', training_mode: 'testing' })] : [500, undefined])
    const user = userEvent.setup()
    render(<App />)
    await user.click(await screen.findByRole('button', { name: 'Simulation starten' }))
    await user.click(await screen.findByRole('button', { name: 'Abgelehnte BU-Leistung' }))
    await user.click(screen.getByRole('button', { name: 'Gespräch starten' }))
    await user.click(await screen.findByRole('button', { name: 'Halten' }))
    const hold = await screen.findByRole('dialog', { name: 'Kunde in der Warteschleife' })
    expect(within(hold).getByText(/Herr Richter hört Wartemusik/)).toBeTruthy()
    await user.click(within(hold).getByRole('button', { name: 'Gespräch beenden' }))
    const end = await screen.findByRole('dialog', { name: 'Gespräch beenden?' })
    expect(within(end).getByText(/Minuten mit Herrn Richter gesprochen/)).toBeTruthy()
  })
})

// Überarbeitetes Figma v6 (03.12.): Szenario-Karten mit Varianten, Personenakte, Stimmung, Ende-Overlays.
describe('Figma-Abgleich 03.12.', () => {
  const CASE_FILE = {
    kontakt: { name: 'Claudia Meier', geburtsdatum: '14.03.1968', mobil: '+49 171 234 5678', email: null,
      anschrift: 'Lindenweg 4, 70173 Stuttgart', rolle: 'Bezugsberechtigte' },
    vertrag: { nummer: 'LV 1004-5583', produkt: 'Kapitalbildende Lebensversicherung', summe: '120.000 €', versicherte_person: 'Werner Meier †' },
    vorgang: { titel: 'Leistungsfall Tod', status: 'In Prüfung', seit: 'vor 8 Wochen' },
    meine_allianz: false,
  }
  const GROUPED = {
    ...OPTIONS,
    scenarios: [
      { scenario_id: 'bereavement_payout', title: 'Auszahlung nach Todesfall', critical_rule: null, turn_limit: 12,
        group: 'bereavement_payout', focus: 'Mitgefühl bei Trauer zeigen.', minutes: 10, case_file: CASE_FILE },
      { scenario_id: 'benefit_inheritance', title: 'Erbnachweis und veraltete Anschrift klären', critical_rule: null,
        turn_limit: 12, group: 'bereavement_payout', focus: 'Mitgefühl bei Trauer zeigen.', minutes: 10, case_file: null },
    ],
  }

  it('zeigt eine Karte mit „+1 Persona“, wählt eine Variante und wechselt mit „Neu generieren“', async () => {
    options = GROUPED
    handler = (url) => (url.endsWith('/sessions') ? [201, sessionView({ scenario_id: 'benefit_inheritance' })] : [500, undefined])
    vi.spyOn(Math, 'random').mockReturnValue(0)
    const user = userEvent.setup()
    render(<App />)
    await user.click(await screen.findByRole('button', { name: 'Training starten' }))
    expect(screen.getAllByRole('button', { name: 'Auszahlung nach Todesfall' })).toHaveLength(1)
    expect(screen.getByText('+1 Persona')).toBeTruthy()
    expect(screen.getByText('10 Min')).toBeTruthy()
    await user.click(screen.getByRole('button', { name: 'Auszahlung nach Todesfall' }))
    expect(screen.getByText('Mitgefühl bei Trauer zeigen.')).toBeTruthy()
    expect(screen.getByText('ca. 10 Min')).toBeTruthy()
    await user.click(screen.getByRole('button', { name: 'Neu generieren' }))
    await user.click(screen.getByRole('button', { name: 'Gespräch starten' }))
    await screen.findByText('Begrüße die Kundin oder den Kunden und stelle dich vor.')
    // Erst Hauptfall (random = 0), „Neu generieren“ nimmt die einzige andere Variante.
    expect(calls.at(-1)?.body?.scenario_id).toBe('benefit_inheritance')
    // Kopfzeile nennt das Szenario der Karte (Figma 13), nicht den internen Variantentitel.
    expect(screen.getByText('Auszahlung nach Todesfall')).toBeTruthy()
    vi.restoreAllMocks()
  })

  it('startet eine Karte mit „starts_with_main“ immer mit dem Hauptfall (Claudia Meier)', async () => {
    options = { ...GROUPED, scenarios: GROUPED.scenarios.map((card) => ({ ...card, starts_with_main: true })) }
    handler = (url) => (url.endsWith('/sessions') ? [201, sessionView()] : [500, undefined])
    // Ohne die Regel würde random = 0.99 die zweite Persona wählen.
    vi.spyOn(Math, 'random').mockReturnValue(0.99)
    const user = userEvent.setup()
    render(<App />)
    await user.click(await screen.findByRole('button', { name: 'Training starten' }))
    await user.click(screen.getByRole('button', { name: 'Auszahlung nach Todesfall' }))
    await user.click(screen.getByRole('button', { name: 'Gespräch starten' }))
    await waitFor(() => expect(calls.at(-1)?.body?.scenario_id).toBe('bereavement_payout'))
    vi.restoreAllMocks()
  })

  it('zeigt im Briefing den Fokus-Chip und in der Akte das meineAllianz-Angebot der Karte (Figma 08, Szenario-Daten)', async () => {
    options = { ...GROUPED, scenarios: GROUPED.scenarios.map((card) => ({ ...card, focus_short: 'Empathie, Deeskalation',
      meine_allianz_offer: { label: 'Meine Verträge', benefit: 'Vertragsdetails selbst nachlesen' } })) }
    handler = (url) => (url.endsWith('/sessions') ? [201, sessionView()] : [500, undefined])
    vi.spyOn(Math, 'random').mockReturnValue(0)
    const user = await startConversation()
    const akte = screen.getByRole('complementary', { name: 'Personenakte' })
    await user.click(within(akte).getByRole('button', { name: 'Akte öffnen' }))
    await user.click(within(akte).getByRole('button', { name: 'Meine Verträge anbieten' }))
    expect(within(akte).getByRole('button', { name: 'Meine Verträge angeboten' })).toHaveProperty('disabled', true)
    vi.restoreAllMocks()

    cleanup()
    render(<App />)
    await user.click(await screen.findByRole('button', { name: 'Training starten' }))
    await user.click(await screen.findByRole('button', { name: 'Auszahlung nach Todesfall' }))
    expect(screen.getByText('Empathie, Deeskalation').closest('.chip')?.getAttribute('title')).toBe('Mitgefühl bei Trauer zeigen.')
  })

  it('zeigt „Verbindung wird aufgebaut …“ und kehrt bei „Abbrechen“ ins Briefing zurück (Figma 12)', async () => {
    options = GROUPED
    handler = (url) => (url.endsWith('/sessions') ? [201, sessionView()] : [200, undefined])
    const user = userEvent.setup()
    render(<App />)
    await user.click(await screen.findByRole('button', { name: 'Training starten' }))
    await user.click(await screen.findByRole('button', { name: 'Auszahlung nach Todesfall' }))
    await user.click(screen.getByRole('button', { name: 'Gespräch starten' }))
    const dialog = await screen.findByRole('dialog', { name: 'Verbindung wird aufgebaut …' })
    expect(within(dialog).getByText(/Gleich klingelt das Telefon/)).toBeTruthy()
    await user.click(within(dialog).getByRole('button', { name: 'Abbrechen' }))
    expect(await screen.findByRole('heading', { name: 'Szenario: Auszahlung nach Todesfall' })).toBeTruthy()
    // Die angelegte Sitzung wird verworfen (DELETE), nicht als Abbruch bewertet.
    expect(calls.some(({ url }) => /\/sessions\/[^/]+$/.test(url))).toBe(true)
    expect(calls.some(({ url }) => url.endsWith('/end'))).toBe(false)
  })

  it('öffnet die Personenakte, verlangt fehlende Angaben und zeigt Stimmung sowie Verlauf', async () => {
    options = GROUPED
    handler = (url) => {
      if (url.endsWith('/sessions')) return [201, sessionView()]
      if (url.endsWith('/turns')) return [200, sessionView({ version: 2, customer_mood: 'Besorgt',
        mood_history: [{ turn: 1, mood: 'Besorgt' }], messages: [
          { id: 'm2', role: 'trainee', turn: 1, text: 'Allianz, guten Tag.', assisted: false },
          { id: 'm3', role: 'customer', turn: 1, text: '*seufzt* Meier hier.', assisted: false },
        ] })]
      return [500, undefined]
    }
    vi.spyOn(Math, 'random').mockReturnValue(0)
    const user = await startConversation()
    const akte = screen.getByRole('complementary', { name: 'Personenakte' })
    expect(within(akte).getByText('Anruf von +49 171 234 5678')).toBeTruthy()
    await user.click(within(akte).getByRole('button', { name: 'Akte öffnen' }))
    const confirm = within(akte).getByRole('button', { name: 'Daten als aktuell bestätigen' }) as HTMLButtonElement
    expect(confirm.disabled).toBe(true)
    await user.type(within(akte).getByLabelText('E-Mail'), 'claudia.meier@beispiel.de')
    expect(confirm.disabled).toBe(false)
    await user.click(confirm)
    expect(within(akte).getByText('Geprüft')).toBeTruthy()

    await user.type(screen.getByLabelText('Deine Antwort'), 'Allianz, guten Tag.')
    await user.click(screen.getByRole('button', { name: 'Senden' }))
    expect(await screen.findByLabelText('Stimmung: Besorgt')).toBeTruthy()
    // Tonlage-Markierung grau und kursiv im Live-Untertitel.
    expect(screen.getByText('*seufzt*').tagName).toBe('EM')
    await user.click(within(akte).getByRole('tab', { name: 'Verlauf' }))
    expect(within(akte).getByText('Allianz, guten Tag.')).toBeTruthy()
    vi.restoreAllMocks()
  })

  // Figma 11 „Stimmungsfarbe im Hintergrund“: Im Training färbt die Stimmung die Gesprächsfläche
  // (vor der ersten Stimmung gilt die Farbe der Persona); die Simulation bleibt einheitlich.
  it.each([
    ['Training', 'rgb(249, 211, 211)', 'rgb(253, 226, 226)'],
    ['Simulation', '', ''],
  ] as const)('färbt im %s die Fläche nach der Stimmung', async (mode, before, after) => {
    const mode_id = mode === 'Training' ? 'training' : 'testing'
    handler = (url) => {
      if (url.endsWith('/sessions')) return [201, sessionView({ training_mode: mode_id })]
      if (url.endsWith('/turns')) return [200, sessionView({ training_mode: mode_id, version: 2,
        customer_mood: 'Wütend', mood_history: [{ turn: 1, mood: 'Wütend' }], messages: [
          { id: 'm2', role: 'trainee', turn: 1, text: 'Guten Tag', assisted: false },
          { id: 'm3', role: 'customer', turn: 1, text: 'Das ist eine Frechheit!', assisted: false },
        ] })]
      return [500, undefined]
    }
    const user = await startConversation(mode)
    const flaeche = document.querySelector('.gespraech__mitte') as HTMLElement
    expect(flaeche.style.backgroundColor).toBe(before)  // Persona Claudia Meier: #f9d3d3
    await user.type(screen.getByLabelText('Deine Antwort'), 'Guten Tag')
    await user.click(screen.getByRole('button', { name: 'Senden' }))
    await waitFor(() => expect(flaeche.style.backgroundColor).toBe(after))  // „Wütend“: #fde2e2
  })

  it('zeigt nach Einigung „hat sich verabschiedet“ mit „Zum Feedback“ (Figma 17d)', async () => {
    handler = (url) => {
      if (url.endsWith('/sessions')) return [201, sessionView()]
      if (url.endsWith('/turns')) return [200, sessionView({ version: 2, status: 'completed', end_reason: 'agreement', snapshot_version: 2 })]
      return [500, undefined]
    }
    const user = await startConversation()
    await user.type(screen.getByLabelText('Deine Antwort'), 'Ich rufe Sie Donnerstag um 10 Uhr zurück.')
    await user.click(screen.getByRole('button', { name: 'Senden' }))
    const dialog = await screen.findByRole('dialog', { name: 'Frau Meier hat sich verabschiedet' })
    expect(within(dialog).getByRole('button', { name: 'Zum Feedback' })).toBeTruthy()
    await user.click(within(dialog).getByRole('button', { name: 'Ohne Feedback schließen' }))
    expect(screen.getByRole('button', { name: 'Feedback ansehen' })).toBeTruthy()
  })

  it('fragt beim Klick aufs Logo während des Anrufs „Erst auflegen“ (Figma 13f)', async () => {
    handler = (url) => (url.endsWith('/sessions') ? [201, sessionView()] : [500, undefined])
    const user = await startConversation()
    await user.click(screen.getByRole('button', { name: 'Zur Startseite' }))
    const dialog = screen.getByRole('dialog', { name: 'Erst auflegen' })
    await user.click(within(dialog).getByRole('button', { name: 'Weiter telefonieren' }))
    expect(screen.queryByRole('dialog', { name: 'Erst auflegen' })).toBeNull()
    expect(calls.some(({ url }) => url.endsWith('/end'))).toBe(false)
  })

  it.each([
    ['bereavement_payout', 'Stimmung der Kundin'],
    ['bu_rejection_variant_next_step_a', 'Stimmungsverlauf'],
  ])('zeigt für %s den Stimmungsverlauf und das Originalzitat', async (scenarioId, title) => {
    const messages = [
      { id: 'm2', role: 'trainee', turn: 1, text: 'Mein Beileid', assisted: false },
      { id: 'm3', role: 'customer', turn: 1, text: 'Danke.', assisted: false },
    ]
    const history = [{ turn: 1, mood: 'Verzweifelt' }, { turn: 2, mood: 'Traurig' }, { turn: 3, mood: 'Gefasst' }]
    handler = (url) => {
      if (url.endsWith('/sessions')) return [201, sessionView({ scenario_id: scenarioId })]
      if (url.endsWith('/end')) return [200, sessionView({ scenario_id: scenarioId, version: 3, status: 'completed', end_reason: 'user_finished',
        snapshot_version: 3, messages, mood_history: history })]
      if (url.endsWith('/feedback')) return [200, sessionView({ scenario_id: scenarioId, version: 4, status: 'completed', end_reason: 'user_finished',
        snapshot_version: 3, feedback_status: 'ready', feedback: FEEDBACK, messages, mood_history: history })]
      return [500, undefined]
    }
    const user = await startConversation()
    await user.click(screen.getByRole('button', { name: 'Beenden' }))
    await user.click(screen.getByRole('button', { name: 'Auflegen & zum Feedback' }))
    await screen.findByRole('heading', { name: 'Gut gemacht!' })
    expect(screen.getByText(title)).toBeTruthy()
    expect(screen.getByText('Wende')).toBeTruthy()
    await user.click(screen.getByRole('button', { name: 'Im Gespräch ansehen' }))
    expect(screen.getByRole('button', { name: /Gesprächsverlauf/ }).getAttribute('aria-expanded')).toBe('true')
    expect(document.querySelector('.transkript li.fokus')?.textContent).toContain('Mein Beileid')
  })
})

// Einführung (Figma 02/03): erscheint einmal je Tab über der Startseite; „Ja“ ist die Einwilligung
// ins Trainingsprofil, „Vorerst ohne“ speichert nichts im localStorage.
describe('Einführung', () => {
  beforeEach(() => {
    sessionStorage.removeItem(INTRO_SEEN_KEY)
    handler = () => [500, undefined]
  })

  it('führt über „Weiter“ zur Profilfrage und speichert mit „Vorerst ohne“ nichts', async () => {
    const user = userEvent.setup()
    const first = render(<App />)
    expect(await screen.findByRole('dialog', { name: 'Willkommen im KI-Gesprächstraining' })).toBeTruthy()
    expect(screen.getByText('Das Feedback ist eine KI-Einschätzung und kann Fehler enthalten.')).toBeTruthy()
    await user.click(screen.getByRole('button', { name: 'Weiter' }))
    expect(screen.getByRole('dialog', { name: 'Üben ohne Risiko' })).toBeTruthy()
    // „Zurück“ führt wieder zum Willkommen.
    await user.click(screen.getByRole('button', { name: 'Zurück' }))
    await user.click(screen.getByRole('button', { name: 'Weiter' }))
    await user.click(screen.getByRole('button', { name: /^Vorerst ohne Trainingsprofil fortfahren/ }))
    expect(screen.queryByRole('dialog', { name: 'Üben ohne Risiko' })).toBeNull()
    expect(localStorage.getItem(LEARNING_PROFILE_KEY)).toBeNull()
    expect(sessionStorage.getItem(INTRO_SEEN_KEY)).toBe('1')
    first.unmount()

    // Im selben Tab erscheint sie nicht noch einmal.
    render(<App />)
    await screen.findByRole('button', { name: 'Training starten' })
    expect(screen.queryByRole('dialog', { name: 'Willkommen im KI-Gesprächstraining' })).toBeNull()
  })

  it('legt mit „Ja, Trainingsprofil anlegen“ das Trainingsprofil an', async () => {
    const user = userEvent.setup()
    render(<App />)
    await user.click(await screen.findByRole('button', { name: 'Weiter' }))
    await user.click(screen.getByRole('button', { name: /^Ja, Trainingsprofil anlegen/ }))
    expect(localStorage.getItem(LEARNING_PROFILE_KEY)).toBe('[]')
    expect(screen.queryByRole('dialog', { name: 'Üben ohne Risiko' })).toBeNull()
    await user.click(screen.getByRole('button', { name: 'Mein Profil' }))
    expect(screen.getByRole('heading', { name: 'Profil & Einstellungen' })).toBeTruthy()
    expect(screen.getByText('Trainingsprofil aktiv')).toBeTruthy()
  })

  it('überspringt die Profilfrage, wenn das Trainingsprofil schon besteht', async () => {
    localStorage.setItem(LEARNING_PROFILE_KEY, '[]')
    const user = userEvent.setup()
    render(<App />)
    await screen.findByRole('dialog', { name: 'Willkommen im KI-Gesprächstraining' })
    expect(screen.queryByRole('button', { name: 'Weiter' })).toBeNull()
    await user.click(screen.getByRole('button', { name: "Los geht's" }))
    expect(screen.queryByRole('dialog', { name: 'Willkommen im KI-Gesprächstraining' })).toBeNull()
  })
})
