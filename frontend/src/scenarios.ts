// Szenario-Karten und Leitfaden nach dem überarbeiteten Figma v6 (Autor: Lucas (A), 03.12.2026).
// Reine Anzeige- und Auswahlhilfen: Welche Varianten zu einer Karte gehören, liefert das Backend
// (GET /options, Feld `group`); das Frontend wählt nur zufällig eine davon für den nächsten Start
// („Bei jedem Start erwartet dich ein neuer Fall“, Figma 06/08 „Anderer Fall“, 19 „Neue Variante“).

import type { Options, ScenarioOption } from './api/types'

export interface ScenarioGroup {
  /** Hauptfall der Karte (Titel, Bild, Trainingsfokus). */
  main: ScenarioOption
  /** Alle Varianten einschließlich des Hauptfalls. */
  variants: ScenarioOption[]
}

/** Gruppiert die Fälle zu Karten; ohne `group` (älteres Backend) ist jeder Fall eine eigene Karte. */
export function scenarioGroups(options: Options): ScenarioGroup[] {
  const groups = new Map<string, ScenarioOption[]>()
  for (const scenario of options.scenarios) {
    const key = scenario.group ?? scenario.scenario_id
    groups.set(key, [...(groups.get(key) ?? []), scenario])
  }
  return [...groups.entries()].map(([key, variants]) => ({
    main: variants.find((v) => v.scenario_id === key) ?? variants[0],
    variants,
  }))
}

/** Karte, zu der ein Fall gehört. */
export function groupOf(options: Options | null, scenarioId: string): ScenarioGroup | null {
  if (!options) return null
  return scenarioGroups(options).find((g) => g.variants.some((v) => v.scenario_id === scenarioId)) ?? null
}

/** Zufällige Variante der Karte; `exclude` wird vermieden, solange es eine andere gibt. */
export function pickVariant(group: ScenarioGroup, exclude?: string, random: () => number = Math.random): string {
  const pool = group.variants.length > 1 ? group.variants.filter((v) => v.scenario_id !== exclude) : group.variants
  return pool[Math.floor(random() * pool.length)].scenario_id
}

/** Gesprächsleitfaden „Schritt für Schritt“ (Figma 08h, 13; Allianz-Vorgabe). */
export function guideSteps(hasCaseFile: boolean) {
  return LEITFADEN.map(([title, detail, withoutFile]) => [title, hasCaseFile ? detail : withoutFile ?? detail] as const)
}

const LEITFADEN: [title: string, detail: string, withoutFile?: string][] = [
  ['Begrüßen', 'Allianz, dein Name, Tagesgruß'],
  ['Zuhören, wer anruft', 'Name und ggf. Vertragsnummer merken'],
  ['Daten abgleichen', 'Personenakte öffnen, Mobilnummer und E-Mail prüfen', 'Vorhandene Angaben im Gespräch abgleichen'],
  ['Anliegen klären', 'Zuhören, nachfragen, Lösung anbieten'],
  ['meineAllianz anbieten', 'Passend zum Anliegen und ohne Druck'],
  ['Zusammenfassen', 'Lösung und nächste Schritte, dann Kundenbefragung'],
]
