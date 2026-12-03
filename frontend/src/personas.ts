// Reine Anzeigedaten je Fall: Persona-Bild und Kartenfarbe aus Figma v6 (Frame 06).
// Keine Fachlogik: Titel, Schwierigkeit und Ablauf kommen weiterhin aus GET /options bzw. der
// SessionView. Fehlt ein Fall hier, zeigt die Oberfläche eine neutrale Karte ohne Bild.

import claudia from './assets/figma/person-claudia-meier.png'
import heinrich from './assets/figma/person-heinrich-braun.png'
import markus from './assets/figma/person-markus-engel.png'
import thomas from './assets/figma/person-thomas-richter.png'

export interface Persona {
  name: string
  /** Anrede für Dialoge (Figma 17/17c, z. B. „Frau Meier hat aufgelegt“). */
  anrede: string
  /** „Kundin“ oder „Kunde“ für Texte über die Person. */
  rolle: 'Kundin' | 'Kunde'
  image: string
  color: string
}

export const PERSONAS: Record<string, Persona> = {
  bereavement_payout: { name: 'Claudia Meier', anrede: 'Frau Meier', rolle: 'Kundin', image: claudia, color: '#f9d3d3' },
  bu_rejection: { name: 'Thomas Richter', anrede: 'Herr Richter', rolle: 'Kunde', image: thomas, color: '#fbe2cc' },
  beneficiary_change: { name: 'Heinrich Braun', anrede: 'Herr Braun', rolle: 'Kunde', image: heinrich, color: '#f5e8c6' },
  suspected_fraud: { name: 'Markus Engel', anrede: 'Herr Engel', rolle: 'Kunde', image: markus, color: '#e1e5ef' },
}

export function personaFor(scenarioId: string): Persona | null {
  return PERSONAS[scenarioId] ?? null
}
