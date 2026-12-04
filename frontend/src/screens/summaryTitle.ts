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

/** Medaille der Auswertung (Entscheidung 04.12.): Gold, Silber, Bronze oder keine. */
export type MedalTier = 'gold' | 'silber' | 'bronze'

/** Punkte je Stufe für die Medaille; „Keine Gelegenheit“ wird vorher herausgefiltert. */
const POINTS: Record<Exclude<Level, 'Keine Gelegenheit'>, number> = {
  Gezeigt: 2,
  'Teilweise gezeigt': 1,
  Übungsbedarf: 0,
}

/**
 * Medaille aus den Kriterienstufen, gleich für Training und Simulation. Gold: alle bewerteten
 * Kriterien „Gezeigt“ (passt zu „Gut gemacht!“); Silber: mindestens die Hälfte der möglichen Punkte;
 * Bronze: darunter. Keine Medaille (null) bei kritischem Befund – dort zeigt die Auswertung wie bisher
 * den Hinweis statt Lob – oder wenn kein Kriterium bewertbar war. Die Schwierigkeit des Falls zählt
 * bewusst nicht (Leitplanke: Schwierigkeit und Gesprächsleistung getrennt).
 */
export function medalTier(criteria: { level: Level }[], criticalCount = 0): MedalTier | null {
  if (criticalCount > 0) return null
  const rated = criteria.flatMap((c) => (c.level === 'Keine Gelegenheit' ? [] : [POINTS[c.level]]))
  if (rated.length === 0) return null
  const share = rated.reduce((sum, points) => sum + points, 0) / (2 * rated.length)
  if (share === 1) return 'gold'
  return share >= 0.5 ? 'silber' : 'bronze'
}
