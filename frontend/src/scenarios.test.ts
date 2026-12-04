// Einheitstests für Szenario-Karten und Variantenwahl (Figma 06/08).
import { describe, expect, it } from 'vitest'
import type { Options } from './api/types'
import { groupOf, pickVariant, scenarioGroups } from './scenarios'

const options = {
  scenarios: [
    { scenario_id: 'a', title: 'A', critical_rule: null, group: 'a' },
    { scenario_id: 'b', title: 'B', critical_rule: null, group: 'c' },
    { scenario_id: 'c', title: 'C', critical_rule: null, group: 'c' },
    { scenario_id: 'd', title: 'D', critical_rule: null, group: 'c' },
  ],
} as unknown as Options

// Sichert die Gruppierung der Szenario-Karten und die Wahl einer anderen Variante ab.
describe('scenarios', () => {
  it('gruppiert nach group und nimmt den Hauptfall als Karte', () => {
    const groups = scenarioGroups(options)
    expect(groups.map((g) => [g.main.scenario_id, g.variants.length])).toEqual([['a', 1], ['c', 3]])
    expect(groupOf(options, 'd')?.main.title).toBe('C')
  })

  it('wählt eine andere Variante als die bisherige, solange es eine gibt', () => {
    const group = groupOf(options, 'c')!
    expect(pickVariant(group, 'c', () => 0)).toBe('b')
    expect(pickVariant(group, 'c', () => 0.99)).toBe('d')
    expect(pickVariant(groupOf(options, 'a')!, 'a', () => 0.5)).toBe('a')
  })
})
