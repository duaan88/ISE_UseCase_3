// Überschrift der Auswertung (Figma 19). Figma zeigt fest „Gut gemacht!“; im Live-Test vom 03.12.
// stand das auch über „0 von 3 Kriterien gezeigt“ nach einer Eskalation. Reine Anzeige aus den
// Stufen des Bewertungs-Agenten, keine eigene Bewertung. „Keine Gelegenheit“ zählt nicht mit.
// Kritische Befunde (z. B. ungeprüfte Zusage) schließen Lob aus: Bei der Gegenprobe am 03.12.
// stand sonst „Gute Ansätze“ über „Ihr Testament reicht garantiert.“
import type { Level } from '../api/types'

/** Überschrift der Auswertung aus den Kriterienstufen und der Zahl kritischer Befunde. */
export function summaryTitle(criteria: { level: Level }[], criticalCount = 0): string {
  if (criticalCount > 0) return 'Hier lohnt sich Übung'
  const rated = criteria.filter((c) => c.level !== 'Keine Gelegenheit')
  if (rated.length === 0) return 'Deine Auswertung'
  if (rated.every((c) => c.level === 'Gezeigt')) return 'Gut gemacht!'
  if (rated.some((c) => c.level === 'Gezeigt' || c.level === 'Teilweise gezeigt')) return 'Gute Ansätze'
  return 'Hier lohnt sich Übung'
}
