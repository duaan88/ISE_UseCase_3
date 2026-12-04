// Skalierung der Oberfläche je Fenstergröße (Bezug: Figma 1440 × 900).
import { describe, expect, it } from 'vitest'
import { uiScaleFor } from './uiScale'

// Sichert die Skalierung und ihre Grenzen für verschiedene Fenstergrößen ab.
describe('uiScaleFor', () => {
  it('nimmt das kleinere Verhältnis von Breite und Höhe', () => {
    expect(uiScaleFor(1440, 900)).toBe(1)
    expect(uiScaleFor(1920, 1080)).toBeCloseTo(1.2)
    expect(uiScaleFor(2560, 1440)).toBeCloseTo(1.6)
    expect(uiScaleFor(1366, 768)).toBeCloseTo(0.8533, 3)
  })

  it('begrenzt die Skalierung nach unten und oben', () => {
    expect(uiScaleFor(800, 600)).toBe(0.75)
    expect(uiScaleFor(5000, 3000)).toBe(2)
  })
})
