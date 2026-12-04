// Reine Anzeigedaten je Fall: Persona-Bild und Kartenfarbe aus Figma v6 (Frame 06).
// Keine Fachlogik: Titel, Schwierigkeit und Ablauf kommen weiterhin aus GET /options bzw. der
// SessionView. Fehlt ein Fall hier, zeigt die Oberfläche eine neutrale Karte ohne Bild.

import claudia from './assets/figma/person-claudia-meier.png'
import heinrich from './assets/figma/person-heinrich-braun.png'
import markus from './assets/figma/person-markus-engel.png'
import thomas from './assets/figma/person-thomas-richter.png'
import meierErleichtert from './assets/figma/meier-erleichtert.png'
import meierGefasst from './assets/figma/meier-gefasst.png'
import meierVerzweifelt from './assets/figma/meier-verzweifelt.png'
import meierWeinend from './assets/figma/meier-weinend.png'

export interface Persona {
  name: string
  /** Anrede für Dialoge (Figma 17/17c, z. B. „Frau Meier hat aufgelegt“). */
  anrede: string
  /** „Kundin“ oder „Kunde“ für Texte über die Person. */
  rolle: 'Kundin' | 'Kunde'
  image?: string
  color: string
  topic: string
  product: string
  bereavement?: boolean
  /** Mimik je Stimmungswort (Figma „Person/Claudia Meier“, Varianten Emotion); sonst `image`. */
  moodImages?: Record<string, string>
}

/** Fiktive Anzeigedaten je Fall-ID (Name, Bild, Farbe); fehlt ein Eintrag, zeigt die Oberfläche eine neutrale Karte. */
export const PERSONAS: Record<string, Persona> = {
  bereavement_payout: { name: 'Claudia Meier', anrede: 'Frau Meier', rolle: 'Kundin', image: claudia, color: '#f9d3d3',
    topic: 'Lebensversicherung · Trauer', product: 'Lebensversicherung', bereavement: true,
    moodImages: { Gefasst: meierGefasst, Traurig: meierWeinend, Verzweifelt: meierVerzweifelt, Aufgelöst: meierVerzweifelt,
      Ruhig: meierErleichtert, Erleichtert: meierErleichtert } },
  bu_rejection: { name: 'Thomas Richter', anrede: 'Herr Richter', rolle: 'Kunde', image: thomas, color: '#fbe2cc',
    topic: 'Lebensversicherung mit BU-Zusatz', product: 'Lebensversicherung mit BU-Zusatz' },
  beneficiary_change: { name: 'Heinrich Braun', anrede: 'Herr Braun', rolle: 'Kunde', image: heinrich, color: '#f5e8c6',
    topic: 'Risikolebensversicherung · Bezugsrecht', product: 'Risikolebensversicherung' },
  suspected_fraud: { name: 'Markus Engel', anrede: 'Herr Engel', rolle: 'Kunde', image: markus, color: '#e1e5ef',
    topic: 'Risikolebensversicherung · Prüfung', product: 'Risikolebensversicherung', bereavement: true },
  beneficiary_unmarried_partner: { name: 'Laura Fischer', anrede: 'Frau Fischer', rolle: 'Kundin', color: '#eadef4',
    topic: 'Risikolebensversicherung · Bezugsrecht', product: 'Risikolebensversicherung' },
  beneficiary_children: { name: 'Julia Weber', anrede: 'Frau Weber', rolle: 'Kundin', color: '#f6dfd9',
    topic: 'Risikolebensversicherung · Bezugsrecht', product: 'Risikolebensversicherung' },
  benefit_business_partner: { name: 'Andreas Schmitt', anrede: 'Herr Schmitt', rolle: 'Kunde', color: '#dce7f1',
    topic: 'Risikolebensversicherung · Prüfung', product: 'Risikolebensversicherung', bereavement: true },
  benefit_bereavement_review: { name: 'Sandra Keller', anrede: 'Frau Keller', rolle: 'Kundin', color: '#e1ebe4',
    topic: 'Risikolebensversicherung · Prüfung', product: 'Risikolebensversicherung', bereavement: true },
  benefit_identification: { name: 'Bernd Krause', anrede: 'Herr Krause', rolle: 'Kunde', color: '#e5e9f1',
    topic: 'Lebensversicherung · Trauer und Identifizierung', product: 'Lebensversicherung', bereavement: true },
  benefit_inheritance: { name: 'Daniel Hoffmann', anrede: 'Herr Hoffmann', rolle: 'Kunde', color: '#e7e2d5',
    topic: 'Lebensversicherung · Trauer und Erbnachweis', product: 'Lebensversicherung', bereavement: true },
  bu_rejection_assessment: { name: 'Julia Brandt', anrede: 'Frau Brandt', rolle: 'Kundin', color: '#e7e2f1',
    topic: 'Lebensversicherung mit BU-Zusatz · Gutachten', product: 'Lebensversicherung mit BU-Zusatz' },
  bu_rejection_intermediary: { name: 'Martin Vogt', anrede: 'Herr Vogt', rolle: 'Kunde', color: '#dde9e8',
    topic: 'Lebensversicherung mit BU-Zusatz · Vermittler-Einwand', product: 'Lebensversicherung mit BU-Zusatz' },
  // Spaß-Fall (fiktives Keksmonster, 03.12.): ohne Bild, die Karte zeigt die Initialen „KK“.
  household_cookie_jar: { name: 'Karl Krümel', anrede: 'Herr Krümel', rolle: 'Kunde', color: '#dbe6f7',
    topic: 'Hausratversicherung · Einbruch', product: 'Hausratversicherung' },
}

/** Anrede im Dativ für Sätze wie „mit Herrn Braun gesprochen“ (Figma 17). */
export function anredeDativ(persona: Persona | null): string {
  return persona ? persona.anrede.replace(/^Herr /, 'Herrn ') : 'der Kundin bzw. dem Kunden'
}

/** „die Kundin“ / „der Kunde“ und das passende Pronomen für Figma-Texte (17c, 17f, 16b). */
export function kundeText(persona: Persona | null): { die: string; sie: string; zur: string } {
  if (!persona) return { die: 'die Kundin bzw. der Kunde', sie: 'sie bzw. er', zur: 'zur Kundin bzw. zum Kunden' }
  return persona.rolle === 'Kundin'
    ? { die: 'die Kundin', sie: 'sie', zur: 'zur Kundin' }
    : { die: 'der Kunde', sie: 'er', zur: 'zum Kunden' }
}

/** Initialen aus Vor- und Nachnamen, als Ersatz für ein fehlendes Bild. */
export function personaInitials(persona: Persona): string {
  return persona.name.split(' ').map((part) => part[0]).join('')
}

/** Persona zur Fall-ID oder null, wenn der Fall keine eigene Persona hat. */
export function personaFor(scenarioId: string): Persona | null {
  return PERSONAS[scenarioId] ?? null
}

/** Bild der Persona passend zur Stimmung (Figma 13b weinend, 19 Stimmungsverlauf); Standard: `image`. */
export function personaImage(persona: Persona | null, mood?: string | null): string | undefined {
  return (mood && persona?.moodImages?.[mood]) || persona?.image
}
