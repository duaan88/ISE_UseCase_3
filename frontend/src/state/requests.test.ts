// Regeln für request_id aus docs/API.md.
import { describe, expect, it } from 'vitest'
import { keepPendingAfter, requestIdFor, signatureOf } from './requests'

// Sichert ab, wann eine request_id wiederverwendet und wann sie verworfen wird.
describe('request_id', () => {
  it('verwendet die ID für dieselbe Aktion wieder und erzeugt für eine andere eine neue', () => {
    const turn = signatureOf('s1', 3, 'turn', 'Hallo')
    const first = requestIdFor(null, turn)
    expect(requestIdFor(first, turn).requestId).toBe(first.requestId)
    expect(requestIdFor(first, signatureOf('s1', 3, 'turn', 'Anders')).requestId).not.toBe(first.requestId)
    expect(requestIdFor(first, signatureOf('s1', 4, 'turn', 'Hallo')).requestId).not.toBe(first.requestId)
  })

  it('behält die ID nach Netz- oder Modellfehler einer Runde', () => {
    expect(keepPendingAfter('turn', 'NETWORK')).toBe(true)
    expect(keepPendingAfter('turn', 'MODEL_UNAVAILABLE')).toBe(true)
    expect(keepPendingAfter('turn', 'MODEL_OUTPUT_INVALID')).toBe(true)
  })

  it('verwirft die ID nach Konflikt, fehlender Sitzung und bestätigtem Feedbackfehler', () => {
    expect(keepPendingAfter('turn', 'VERSION_CONFLICT')).toBe(false)
    expect(keepPendingAfter('end', 'SESSION_NOT_FOUND')).toBe(false)
    expect(keepPendingAfter('feedback', 'MODEL_UNAVAILABLE')).toBe(false)
    expect(keepPendingAfter('feedback', 'NETWORK')).toBe(true)
  })
})
