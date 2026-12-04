// Freiwilliges Lernprofil (SHOULD; in der Oberfläche wie in Figma „Trainingsprofil“): speichert nach Einwilligung nur Übungsmodus und Kriterienstufen
// im localStorage dieses Browsers, nie Gesprächstexte. Löschen entfernt den Eintrag vollständig.
import { useCallback, useEffect, useState } from 'react'
import type { Level, RatedExercise } from '../api/types'

const LEVELS: readonly Level[] = ['Gezeigt', 'Teilweise gezeigt', 'Übungsbedarf', 'Keine Gelegenheit']

/** Schlüssel im localStorage; die Versionsendung erlaubt spätere Formatwechsel. */
export const LEARNING_PROFILE_KEY = 'ise-learning-profile-v1'

/** Liest und prüft das gespeicherte Profil; null = nicht aktiviert, ungültige Daten werfen einen Fehler. */
function readProfile(): RatedExercise[] | null {
  const saved = localStorage.getItem(LEARNING_PROFILE_KEY)
  if (saved === null) return null
  const exercises: unknown = JSON.parse(saved)
  if (!Array.isArray(exercises) || exercises.some((exercise) =>
    !exercise || !['training', 'testing'].includes(exercise.training_mode)
    || !exercise.criteria || typeof exercise.criteria !== 'object'
    || Array.isArray(exercise.criteria) || !Object.values(exercise.criteria).length
    || Object.values(exercise.criteria).some((level) =>
      !LEVELS.some((valid) => valid === level),
    ))) {
    throw new Error('Ungültiges Lernprofil')
  }
  return exercises.map(({ training_mode, criteria }) => ({ training_mode, criteria }))
}

/** Profilzustand mit Aktivieren, Löschen und Erfassen; Änderungen in anderen Tabs werden übernommen. */
export function useLearningProfile() {
  const [exercises, setExercises] = useState<RatedExercise[] | null>(null)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    const load = () => {
      try {
        setExercises(readProfile())
        setError(null)
      } catch {
        setExercises(null)
        setError('Das Trainingsprofil konnte nicht gelesen werden.')
      }
    }
    const sync = (event: StorageEvent) => {
      if (event.key === LEARNING_PROFILE_KEY || event.key === null) load()
    }
    load()
    window.addEventListener('storage', sync)
    return () => window.removeEventListener('storage', sync)
  }, [])

  // Einwilligung: legt ein leeres Profil an (bestehende Einträge bleiben erhalten).
  const enable = () => {
    try {
      const current = readProfile() ?? []
      localStorage.setItem(LEARNING_PROFILE_KEY, JSON.stringify(current))
      setExercises(current)
      setError(null)
    } catch {
      setError('Das Trainingsprofil konnte in diesem Browser nicht angelegt werden.')
    }
  }

  const remove = () => {
    try {
      localStorage.removeItem(LEARNING_PROFILE_KEY)
      setExercises(null)
      setError(null)
    } catch {
      setError('Das Trainingsprofil konnte nicht gelöscht werden.')
    }
  }

  const record = useCallback((exercise: RatedExercise) => {
    try {
      // Ein fehlender Eintrag bedeutet keine Einwilligung, auch nach Löschung in einem anderen Tab.
      const current = readProfile()
      if (current === null) return
      const next = [...current, exercise]
      localStorage.setItem(LEARNING_PROFILE_KEY, JSON.stringify(next))
      setExercises(next)
      setError(null)
    } catch {
      setError('Die Bewertung konnte nicht im Trainingsprofil gespeichert werden.')
    }
  }, [])

  return { exercises, error, enable, remove, record }
}
