// Farbton je Stimmungswort aus dem Backend (customer_mood/mood_history).
// Gemeinsam genutzt von Stimmungs-Chip (Figma 13) und Stimmungsverlauf (Figma 19).

/** Farbton je Stimmungswort (Figma „Stimmung“: Besorgt orange; weitere Töne aus der Figma-Palette). */
export function moodTone(mood: string): 'rot' | 'orange' | 'grau' | 'blau' | 'gruen' {
  if (['Wütend', 'Aufgebracht', 'Aufgelöst', 'Verzweifelt'].includes(mood)) return 'rot'
  if (mood === 'Besorgt') return 'orange'
  if (mood === 'Traurig') return 'grau'
  if (mood === 'Gefasst') return 'blau'
  return 'gruen'
}

/**
 * Pastellfarbe der Gesprächsfläche im Training je Farbton (Figma 11: „Stimmungsfarbe im Hintergrund –
 * Pastellfarbe zeigt die Stimmung der Kundin“). Gleiche Töne wie die Chip-Flächen in session.css;
 * „grau“ bekommt ein kühles Grau statt des halbtransparenten Chip-Weiß, damit die Fläche sichtbar bleibt.
 */
const MOOD_BACKGROUND: Record<ReturnType<typeof moodTone>, string> = {
  rot: '#fde2e2',
  orange: '#fbe2cc',
  grau: '#e1e5ef',
  blau: '#e3ecf8',
  gruen: '#e3f4ea',
}

/** Hintergrundfarbe der Gesprächsfläche für ein Stimmungswort aus dem Backend. */
export function moodBackground(mood: string): string {
  return MOOD_BACKGROUND[moodTone(mood)]
}
