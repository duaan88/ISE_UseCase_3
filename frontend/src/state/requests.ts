// Vergabe der request_id je Nutzeraktion nach den Regeln in docs/API.md, „Versionen und request_id“.
// Dieselbe Aktion (gleiche Sitzung, Version, Operation und Inhalte) nach einem Netz- oder
// wiederholbaren Modellfehler → dieselbe ID. Nach Erfolg, bestätigtem Feedbackfehler,
// Versionskonflikt oder fehlender Sitzung → ID verwerfen, die nächste Aktion bekommt eine neue.

import type { ErrorCode } from '../api/types'

export interface PendingAction {
  signature: string
  requestId: string
}

/** Neue, zufällige request_id (UUID) für eine Nutzeraktion. */
export function newRequestId(): string {
  return crypto.randomUUID()
}

/** Liefert die ID für eine Aktion: wiederverwendet, wenn genau diese Aktion noch offen ist. */
export function requestIdFor(pending: PendingAction | null, signature: string): PendingAction {
  if (pending && pending.signature === signature) return pending
  return { signature, requestId: newRequestId() }
}

/** Eindeutiger Schlüssel einer Aktion: Sitzung, Version, Operation und Inhalte. */
export function signatureOf(sessionId: string, version: number, operation: string, fields: unknown = null): string {
  return JSON.stringify([sessionId, version, operation, fields])
}

/** Ob die offene ID nach diesem Fehler erhalten bleibt (Wiederholung) oder verworfen wird. */
export function keepPendingAfter(operation: string, code: ErrorCode): boolean {
  if (code === 'SESSION_NOT_FOUND' || code === 'VERSION_CONFLICT') return false
  // Bestätigter Feedbackfehler: neuer Bewertungsversuch braucht eine neue ID (API.md).
  if (operation === 'feedback' && code !== 'NETWORK') return false
  return true
}
