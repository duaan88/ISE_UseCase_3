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
  topic: string
  product: string
  bereavement?: boolean
}

export const PERSONAS: Record<string, Persona> = {
  bereavement_payout: { name: 'Claudia Meier', image: claudia, color: '#f9d3d3',
    topic: 'Lebensversicherung · Trauer', product: 'Lebensversicherung', bereavement: true },
  bu_rejection: { name: 'Thomas Richter', image: thomas, color: '#fbe2cc',
    topic: 'Lebensversicherung mit BU-Zusatz', product: 'Lebensversicherung mit BU-Zusatz' },
  beneficiary_change: { name: 'Heinrich Braun', image: heinrich, color: '#f5e8c6',
    topic: 'Risikolebensversicherung · Bezugsrecht', product: 'Risikolebensversicherung' },
  suspected_fraud: { name: 'Markus Engel', image: markus, color: '#e1e5ef',
    topic: 'Risikolebensversicherung · Prüfung', product: 'Risikolebensversicherung', bereavement: true },
}

export function personaFor(scenarioId: string): Persona | null {
  return PERSONAS[scenarioId] ?? null
}
