// Reine Anzeigedaten je Fall: Persona-Bild und Kartenfarbe aus Figma v6 (Frame 06).
// Keine Fachlogik: Titel, Schwierigkeit und Ablauf kommen weiterhin aus GET /options bzw. der
// SessionView. Fehlt ein Fall hier, zeigt die Oberfläche eine neutrale Karte ohne Bild.

import claudia from './assets/figma/person-claudia-meier.png'
import heinrich from './assets/figma/person-heinrich-braun.png'
import markus from './assets/figma/person-markus-engel.png'
import thomas from './assets/figma/person-thomas-richter.png'

export interface Persona {
  name: string
  image: string
  color: string
}

export const PERSONAS: Record<string, Persona> = {
  bereavement_payout: { name: 'Claudia Meier', image: claudia, color: '#f9d3d3' },
  bu_rejection: { name: 'Thomas Richter', image: thomas, color: '#fbe2cc' },
  beneficiary_change: { name: 'Heinrich Braun', image: heinrich, color: '#f5e8c6' },
  suspected_fraud: { name: 'Markus Engel', image: markus, color: '#e1e5ef' },
}

export function personaFor(scenarioId: string): Persona | null {
  return PERSONAS[scenarioId] ?? null
}
