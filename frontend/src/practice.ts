// Kurze Übungshinweise je Rubrikkriterium für Briefing und Übungsvorschläge (reine Anzeige).
/** Übungshinweise zu den Kriterien. Die Fallauswahl selbst kommt vom Backend. */
export const PRACTICE_TIPS: Record<string, string> = {
  empathy: 'Benenne, was die Kundin oder den Kunden belastet, und erkenne das Gefühl an.',
  clarification: 'Fasse das Anliegen in eigenen Worten zusammen und kläre einen offenen Punkt gezielt.',
  next_step: 'Fasse kurz zusammen, vereinbare einen konkreten nächsten Schritt und sage, wer ihn bis wann übernimmt.',
  deescalation: 'Nimm den Ärger ruhig auf, ohne dich zu rechtfertigen, und lenke dann auf eine Lösung.',
  waiting: 'Kündige an, wenn du etwas nachsehen musst, nenne die Dauer und melde dich danach zurück.',
}

/**
 * Platzhalter „Passendes Lernvideo“ (Figma 19, Titel aus Figma 09 „Lernen“). Lernvideos gibt es im
 * Prototyp nicht; die Zuordnung zum Kriterium ist reine Anzeige.
 */
export const LEARNING_VIDEOS: Record<string, { title: string; minutes: number }> = {
  next_step: { title: 'Gespräche strukturiert abschließen', minutes: 3 },
  empathy: { title: 'Empathie bei Trauerfällen', minutes: 5 },
  deescalation: { title: 'Deeskalation in 3 Schritten', minutes: 4 },
  clarification: { title: 'Schwierige Nachrichten überbringen', minutes: 4 },
  waiting: { title: 'Ruhig bleiben unter Druck', minutes: 3 },
}
