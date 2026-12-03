// Farbton je Stimmungswort aus dem Backend (customer_mood/mood_history), Autor: Lucas (A).
// Gemeinsam genutzt von Stimmungs-Chip (Figma 13) und Stimmungsverlauf (Figma 19).

/** Farbton je Stimmungswort (Figma „Stimmung“: Besorgt orange; weitere Töne aus der Figma-Palette). */
export function moodTone(mood: string): 'rot' | 'orange' | 'grau' | 'blau' | 'gruen' {
  if (['Wütend', 'Aufgebracht', 'Aufgelöst', 'Verzweifelt'].includes(mood)) return 'rot'
  if (mood === 'Besorgt') return 'orange'
  if (mood === 'Traurig') return 'grau'
  if (mood === 'Gefasst') return 'blau'
  return 'gruen'
}
