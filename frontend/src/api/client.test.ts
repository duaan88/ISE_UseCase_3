// Tests des API-Clients mit nachgebildetem fetch (ohne Backend).
import { describe, expect, it, vi } from 'vitest'
import { ApiClient, ApiError } from './client'

function reply(status: number, body?: unknown) {
  return vi.fn().mockResolvedValue(new Response(body === undefined ? null : JSON.stringify(body), { status }))
}

// Sichert die Aufrufe des Clients und die Übersetzung von Fehlern in ApiError ab.
describe('ApiClient', () => {
  it('startet eine Sitzung mit den festen Feldern des anonymen Textablaufs', async () => {
    const fetchMock = reply(201, { session_id: 's1', version: 0 })
    const client = new ApiClient('/api/v03', fetchMock)
    const view = await client.startSession({
      request_id: 'r1', scenario_id: 'bereavement_payout', difficulty_preset: 'medium', training_mode: 'training',
    })
    expect(view.session_id).toBe('s1')
    const [url, init] = fetchMock.mock.calls[0]
    expect(url).toBe('/api/v03/sessions')
    expect(init.method).toBe('POST')
    expect(JSON.parse(init.body)).toEqual({
      contract_version: '0.3', usage_mode: 'anonymous', coach_enabled: false, profile_id: null,
      consent_to_store: false, request_id: 'r1', scenario_id: 'bereavement_payout',
      difficulty_preset: 'medium', training_mode: 'training',
    })
  })

  it('sendet Runde, Abschluss und Feedback mit Version und request_id', async () => {
    const fetchMock = reply(200, { version: 2 })
    const client = new ApiClient('/api/v03/', fetchMock)
    await client.submitTurn('s 1', 1, 'r2', 'Hallo')
    await client.endConversation('s1', 2, 'r3', 'abort')
    await client.requestFeedback('s1', 3, 'r4')
    const bodies = fetchMock.mock.calls.map(([url, init]) => [url, JSON.parse(init.body)])
    expect(bodies).toEqual([
      ['/api/v03/sessions/s%201/turns', { expected_version: 1, request_id: 'r2', text: 'Hallo' }],
      ['/api/v03/sessions/s1/end', { expected_version: 2, request_id: 'r3', action: 'abort' }],
      ['/api/v03/sessions/s1/feedback', { expected_version: 3, request_id: 'r4' }],
    ])
  })

  it('übersetzt Fehler mit code, retryable und current', async () => {
    const current = { session_id: 's1', version: 4 }
    const client = new ApiClient('/api/v03', reply(503, {
      error: { code: 'MODEL_UNAVAILABLE', message: 'Modell weg', retryable: true }, current,
    }))
    const error = await client.submitTurn('s1', 4, 'r', 'x').catch((e) => e)
    expect(error).toBeInstanceOf(ApiError)
    expect([error.code, error.message, error.retryable, error.status]).toEqual(['MODEL_UNAVAILABLE', 'Modell weg', true, 503])
    expect(error.current).toEqual(current)
  })

  it('meldet fehlende Antwort als wiederholbaren NETWORK-Fehler', async () => {
    const client = new ApiClient('/api/v03', vi.fn().mockRejectedValue(new TypeError('offline')))
    const error = await client.getOptions().catch((e) => e)
    expect([error.code, error.retryable, error.current]).toEqual(['NETWORK', true, null])
  })

  it('liefert bei 204 nichts und bei unlesbarem Fehler INTERNAL_ERROR', async () => {
    await expect(new ApiClient('/a', reply(204)).discardSession('s1')).resolves.toBeUndefined()
    const error = await new ApiClient('/a', vi.fn().mockResolvedValue(new Response('kaputt', { status: 500 })))
      .getOptions().catch((e) => e)
    expect([error.code, error.retryable]).toEqual(['INTERNAL_ERROR', false])
  })
})
