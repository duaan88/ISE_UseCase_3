// Überschrift der Auswertung (Figma 19) richtet sich nach den Stufen des Bewertungs-Agenten.
import { describe, expect, it } from 'vitest'
import type { Level } from '../api/types'
import { summaryTitle } from './summaryTitle'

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
