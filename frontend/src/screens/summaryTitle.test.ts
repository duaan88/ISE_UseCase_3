// Überschrift der Auswertung (Figma 19) richtet sich nach den Stufen des Bewertungs-Agenten.
import { describe, expect, it } from 'vitest'
import type { Level } from '../api/types'
import { medalTier, summaryTitle } from './summaryTitle'

const crit = (...levels: Level[]) => levels.map((level) => ({ level }))

// Sichert ab, dass die Überschrift den Stufen folgt und kritische Befunde Lob ausschließen.
describe('summaryTitle', () => {
  it('lobt nur, wenn alle bewertbaren Kriterien gezeigt wurden', () => {
    expect(summaryTitle(crit('Gezeigt', 'Gezeigt', 'Keine Gelegenheit'))).toBe('Gut gemacht!')
  })

  it('nennt Ansätze, wenn etwas gezeigt oder teilweise gezeigt wurde', () => {
    expect(summaryTitle(crit('Gezeigt', 'Übungsbedarf', 'Übungsbedarf'))).toBe('Gute Ansätze')
    expect(summaryTitle(crit('Teilweise gezeigt', 'Übungsbedarf'))).toBe('Gute Ansätze')
  })

  it('lobt nicht bei 0 von 3 Kriterien (Live-Test 03.12.: Eskalation nach Beleidigungen)', () => {
    expect(summaryTitle(crit('Übungsbedarf', 'Übungsbedarf', 'Übungsbedarf'))).toBe('Hier lohnt sich Übung')
  })

  it('lobt nicht bei kritischem Befund (Gegenprobe 03.12.: „Ihr Testament reicht garantiert.“)', () => {
    expect(summaryTitle(crit('Teilweise gezeigt', 'Übungsbedarf', 'Übungsbedarf'), 1)).toBe('Hier lohnt sich Übung')
    expect(summaryTitle(crit('Gezeigt', 'Gezeigt'), 1)).toBe('Hier lohnt sich Übung')
    expect(summaryTitle(crit('Keine Gelegenheit'), 1)).toBe('Hier lohnt sich Übung')
  })

  it('bleibt neutral, wenn kein Kriterium bewertbar war', () => {
    expect(summaryTitle(crit('Keine Gelegenheit'))).toBe('Deine Auswertung')
  })
})

// Medaille (Entscheidung 04.12.): Anteil an der Höchstpunktzahl (Gezeigt 2, Teilweise 1, Übungsbedarf 0).
describe('medalTier', () => {
  it('vergibt Gold nur, wenn alle bewerteten Kriterien gezeigt wurden', () => {
    expect(medalTier(crit('Gezeigt', 'Gezeigt', 'Keine Gelegenheit'))).toBe('gold')
    expect(medalTier(crit('Gezeigt', 'Teilweise gezeigt'))).not.toBe('gold')
  })

  it('vergibt Silber ab der Hälfte der Punkte, auch genau an der Grenze', () => {
    expect(medalTier(crit('Gezeigt', 'Teilweise gezeigt'))).toBe('silber')             // 3 von 4
    expect(medalTier(crit('Teilweise gezeigt', 'Teilweise gezeigt'))).toBe('silber')   // genau 2 von 4
    expect(medalTier(crit('Gezeigt', 'Übungsbedarf'))).toBe('silber')                  // genau 2 von 4
  })

  it('vergibt Bronze unter der Hälfte der Punkte', () => {
    expect(medalTier(crit('Teilweise gezeigt', 'Übungsbedarf'))).toBe('bronze')        // 1 von 4
    expect(medalTier(crit('Übungsbedarf', 'Übungsbedarf', 'Übungsbedarf'))).toBe('bronze')
  })

  it('vergibt keine Medaille bei kritischem Befund oder ohne bewertbares Kriterium', () => {
    expect(medalTier(crit('Gezeigt', 'Gezeigt'), 1)).toBeNull()
    expect(medalTier(crit('Keine Gelegenheit', 'Keine Gelegenheit'))).toBeNull()
    expect(medalTier([])).toBeNull()
  })
})
