import type { Options } from './api/types'

// Figma v6, W2–W4: Nur die Darstellung der bekannten IDs ändert sich.
// Neue Fälle, Presets und sonstige Metadaten kommen weiterhin aus /options.
const SCENARIOS: Record<string, string> = {
  bereavement_payout: 'Auszahlung nach Todesfall',
  bu_rejection: 'Abgelehnte BU-Leistung',
  beneficiary_change: 'Begünstigten ändern',
  suspected_fraud: 'Unklarer Todesfall im Ausland',
}

const DIFFICULTIES: Record<string, string> = {
  easy: 'Einsteiger',
  medium: 'Fortgeschritten',
  hard: 'Experte',
}

export function withFigmaLabels(options: Options): Options {
  return {
    ...options,
    scenarios: options.scenarios.map((scenario) => ({
      ...scenario,
      title: Object.hasOwn(SCENARIOS, scenario.scenario_id) ? SCENARIOS[scenario.scenario_id] : scenario.title,
    })),
    difficulty_presets: Object.fromEntries(Object.entries(options.difficulty_presets).map(([id, label]) => [
      id, Object.hasOwn(DIFFICULTIES, id) ? DIFFICULTIES[id] : label,
    ])),
    training_modes: { ...options.training_modes, testing: 'Simulation' },
  }
}
