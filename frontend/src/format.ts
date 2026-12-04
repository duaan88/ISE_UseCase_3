// Anzeigehilfen ohne Fachlogik: Texte je Endgrund und Dauerformat mm:ss.

import type { EndReason } from './api/types'

/** Anzeige je Endgrund; die Gründe selbst setzt der Orchestrator. */
export const END_REASON_TEXT: Record<EndReason, { title: string; text: string }> = {
  agreement: { title: 'Ziel erreicht', text: 'Das Gespräch wurde automatisch beendet.' },
  user_finished: { title: 'Gespräch beendet', text: 'Du hast das Gespräch beendet.' },
  turn_limit: { title: 'Gesprächslimit erreicht', text: 'Das Gespräch wurde nach der maximalen Zahl an Runden automatisch beendet. Dein Feedback zeigt, wo du schneller zum Punkt kommen kannst.' },
  escalation: { title: 'Gespräch eskaliert', text: 'Das Gespräch ist eskaliert und wurde beendet.' },
  user_aborted: { title: 'Übung abgebrochen', text: 'Für abgebrochene Übungen gibt es kein Feedback.' },
}

/** Formatiert eine Dauer in Millisekunden als mm:ss (negative Werte als 00:00). */
export function formatDuration(ms: number): string {
  const s = Math.max(0, Math.floor(ms / 1000))
  return `${String(Math.floor(s / 60)).padStart(2, '0')}:${String(s % 60).padStart(2, '0')}`
}
