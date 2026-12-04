// Einziger Zugriff des Web-Frontends auf das Backend (docs/API.md, Basis-Pfad /api/v03).
// Keine Fachlogik: Der Client schickt Aktionen, liefert die SessionView zurück und übersetzt
// Fehler in ApiError. Wann eine request_id wiederverwendet wird, regelt src/state/requests.ts.

import type {
  ErrorCode, ModelAccessStatus, ModelProvider, Options, OverallFeedback, RatedExercise, ScenarioVariant, SessionView,
  TrainingMode,
} from './types'

/** Basis-URL der API; im Dev-Server leitet Vite /api an das Backend weiter (vite.config.ts). */
export const API_BASE: string = import.meta.env.VITE_API_BASE_URL ?? '/api/v03'

// Zeitlimits je Aufruf. Kundenantwort bis ca. 38 s, Feedback (inklusive eines Bewertungsneuversuchs) bis 390 s
// (API.md, „Zeitverhalten“). Der Client darf nicht früher abbrechen als das Backend.
export const TIMEOUT_MS = { default: 15_000, turn: 60_000, feedback: 400_000 }

/** Audio-Adresse einer Kundennachricht (Sprachmodus Stufe 2); das Audio-Element lädt sie selbst. */
export function speechUrl(sessionId: string, messageId: string, base: string = API_BASE): string {
  return `${base.replace(/\/$/, '')}/sessions/${encodeURIComponent(sessionId)}/messages/${encodeURIComponent(messageId)}/speech`
}

/**
 * Fehler eines API-Aufrufs im Vertragsformat: `code` (z. B. `MODEL_UNAVAILABLE`), Meldung,
 * `retryable` für „Erneut versuchen“ und `current` (unveränderte SessionView, falls geliefert).
 * `NETWORK` steht für „keine Antwort vom Server“ (Status 0).
 */
export class ApiError extends Error {
  readonly code: ErrorCode
  readonly retryable: boolean
  readonly current: SessionView | null
  readonly status: number

  constructor(code: ErrorCode, message: string, retryable: boolean, current: SessionView | null, status: number) {
    super(message)
    this.code = code
    this.retryable = retryable
    this.current = current
    this.status = status
  }
}

export interface StartInput {
  request_id: string
  scenario_id: string
  difficulty_preset: string
  training_mode: TrainingMode
}

type Fetch = typeof fetch

/**
 * Zentraler API-Client: eine Methode je Endpunkt aus docs/API.md.
 * Jede Methode liefert die Antwort des Backends unverändert oder wirft `ApiError`.
 */
export class ApiClient {
  private readonly base: string
  private readonly fetchImpl: Fetch
  // Nur im Arbeitsspeicher. Ein Neuladen beginnt einen neuen Modellzugang.
  private visitId?: string

  constructor(base: string = API_BASE, fetchImpl: Fetch = (...args) => fetch(...args)) {
    this.base = base.replace(/\/$/, '')
    this.fetchImpl = fetchImpl
  }

  getOptions(): Promise<Options> {
    return this.request('GET', '/options')
  }

  getOverallFeedback(exercises: RatedExercise[]): Promise<OverallFeedback> {
    return this.request('POST', '/overall-feedback', { exercises })
  }

  getScenarioVariant(scenarioId: string, focus?: string, exclude?: string): Promise<ScenarioVariant> {
    const query = new URLSearchParams()
    if (focus) query.set('focus', focus)
    if (exclude) query.set('exclude', exclude)
    return this.request('GET', `/scenario-variants/${encodeURIComponent(scenarioId)}${query.size ? `?${query}` : ''}`)
  }

  getModelAccess(): Promise<ModelAccessStatus> {
    return this.request('GET', '/model-access', undefined, TIMEOUT_MS.default, true)
  }

  updateModelAccess(provider: ModelProvider, apiKey: string): Promise<ModelAccessStatus> {
    return this.request('POST', '/model-access', {
      provider, api_key: apiKey || null,
    }, TIMEOUT_MS.default, true)
  }

  /** Anonymer Textablauf: Nutzungsmodus, Coach, Profil und Einwilligung sind im Vertrag fest. */
  startSession(input: StartInput): Promise<SessionView> {
    return this.request('POST', '/sessions', {
      contract_version: '0.3',
      usage_mode: 'anonymous',
      coach_enabled: false,
      profile_id: null,
      consent_to_store: false,
      ...input,
    }, TIMEOUT_MS.default, true)
  }

  getSession(sessionId: string): Promise<SessionView> {
    return this.request('GET', `/sessions/${encodeURIComponent(sessionId)}`)
  }

  submitTurn(sessionId: string, expectedVersion: number, requestId: string, text: string): Promise<SessionView> {
    return this.request('POST', `/sessions/${encodeURIComponent(sessionId)}/turns`,
      { expected_version: expectedVersion, request_id: requestId, text }, TIMEOUT_MS.turn, true)
  }

  endConversation(sessionId: string, expectedVersion: number, requestId: string,
    action: 'finish' | 'abort'): Promise<SessionView> {
    return this.request('POST', `/sessions/${encodeURIComponent(sessionId)}/end`,
      { expected_version: expectedVersion, request_id: requestId, action })
  }

  requestFeedback(sessionId: string, expectedVersion: number, requestId: string): Promise<SessionView> {
    return this.request('POST', `/sessions/${encodeURIComponent(sessionId)}/feedback`,
      { expected_version: expectedVersion, request_id: requestId }, TIMEOUT_MS.feedback, true)
  }

  async discardSession(sessionId: string): Promise<void> {
    await this.request('DELETE', `/sessions/${encodeURIComponent(sessionId)}`)
  }

  /**
   * Gemeinsamer HTTP-Aufruf mit Zeitlimit. `withVisit` sendet die Besuchs-ID, an der das
   * Backend den Modellzugang dieses Besuchs erkennt (nur Aufrufe mit Modellbedarf).
   */
  private async request<T>(method: string, path: string, body?: unknown,
    timeout = TIMEOUT_MS.default, withVisit = false): Promise<T> {
    const headers: Record<string, string> = {}
    if (body !== undefined) headers['Content-Type'] = 'application/json'
    if (withVisit) headers['X-ISE-Visit'] = this.visitId ??= crypto.randomUUID()
    const controller = new AbortController()
    const timer = setTimeout(() => controller.abort(), timeout)
    let response: Response
    try {
      response = await this.fetchImpl(this.base + path, {
        method,
        headers,
        body: body === undefined ? undefined : JSON.stringify(body),
        signal: controller.signal,
      })
    } catch {
      // Keine verwertbare Antwort: laut API.md denselben Request (gleiche request_id) wiederholen.
      throw new ApiError('NETWORK', 'Keine Verbindung zum Server. Bitte erneut versuchen.', true, null, 0)
    } finally {
      clearTimeout(timer)
    }
    if (response.status === 204) return undefined as T
    const data = await response.json().catch(() => null)
    if (response.ok) return data as T
    const error = data?.error
    throw new ApiError(
      (error?.code as ErrorCode) ?? 'INTERNAL_ERROR',
      error?.message ?? 'Die Aktion konnte nicht ausgeführt werden.',
      Boolean(error?.retryable),
      (data?.current as SessionView | null) ?? null,
      response.status,
    )
  }
}
