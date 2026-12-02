// Anzeigehilfen ohne Fachlogik: Texte je Endgrund und Dauerformat mm:ss.

import type { EndReason } from './api/types'

/** Anzeige je Endgrund; die Gründe selbst setzt der Orchestrator. */
export const END_REASON_TEXT: Record<EndReason, { title: string; text: string }> = {
  agreement: { title: 'Einigung erzielt', text: 'Die Kundin bzw. der Kunde ist mit dem vereinbarten Weg einverstanden.' },
  user_finished: { title: 'Gespräch beendet', text: 'Du hast das Gespräch beendet.' },
  turn_limit: { title: 'Rundenlimit erreicht', text: 'Das Gespräch endet nach der maximalen Zahl an Runden.' },
  escalation: { title: 'Gespräch eskaliert', text: 'Das Gespräch ist eskaliert und wurde beendet.' },
  user_aborted: { title: 'Übung abgebrochen', text: 'Für abgebrochene Übungen gibt es kein Feedback.' },
}

export function formatDuration(ms: number): string {
  const s = Math.max(0, Math.floor(ms / 1000))
  return `${String(Math.floor(s / 60)).padStart(2, '0')}:${String(s % 60).padStart(2, '0')}`
}
