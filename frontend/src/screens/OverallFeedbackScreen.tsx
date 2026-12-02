import { useEffect, useState } from 'react'
import type { ApiClient } from '../api/client'
import type { OverallFeedback } from '../api/types'
import { Button, Chip, Panel } from '../components/ui'
import type { Training } from '../state/useTraining'
import './screens.css'

export function OverallFeedbackScreen({ api, t }: { api: ApiClient; t: Training }) {
  const [summary, setSummary] = useState<OverallFeedback | null>(null)
  const [failed, setFailed] = useState(false)
  const [attempt, setAttempt] = useState(0)
  const exercises = t.ratedExercises

  useEffect(() => {
    if (!exercises.size) return
    let active = true
    void api.getOverallFeedback([...exercises.values()]).then(
      (result) => { if (active) setSummary(result) },
      () => { if (active) setFailed(true) },
    )
    return () => { active = false }
  }, [api, attempt, exercises])

  const observations = Object.entries(summary?.criteria ?? {})
  const label = (id: string) => t.options?.criteria[id] ?? id

  return (
    <main className="inhalt gesamtfeedback">
      <Button variant="text" className="zurueck" onClick={t.closeOverall}>
        {t.view?.feedback_status === 'ready' ? 'Zurück zur Auswertung' : 'Zurück zu den Szenarien'}
      </Button>
      <header className="kopf">
        <h1 className="titel">Gesamtfeedback</h1>
        <p className="untertitel">Bewertete Trainings und Simulationen in diesem Besuch.</p>
      </header>
      {!exercises.size && <Panel className="gesamtfeedback__karte"><p>Noch keine bewertete Übung in diesem Besuch.</p></Panel>}
      {exercises.size > 0 && !summary && !failed && <p role="status">Gesamtfeedback wird geladen …</p>}
      {failed && (
        <div className="fehlerkarte" role="alert">
          <p>Das Gesamtfeedback konnte nicht geladen werden.</p>
          <Button variant="secondary" onClick={() => { setFailed(false); setAttempt((value) => value + 1) }}>
            Erneut versuchen
          </Button>
        </div>
      )}
      {summary && (
        <>
          <Panel className="gesamtfeedback__karte">
            <h2>{summary.total} {summary.total === 1 ? 'bewertete Übung' : 'bewertete Übungen'}</h2>
            <div className="chips">
              <Chip tone="blue">Training · {summary.by_mode.training}</Chip>
              <Chip tone="blue">Simulation · {summary.by_mode.testing}</Chip>
            </div>
          </Panel>
          <div className="gesamtfeedback__raster">
            <Panel className="gesamtfeedback__karte">
              <h2>Wiederkehrende Stärken</h2>
              {summary.strengths.length > 0
                ? <ul>{summary.strengths.map((id) => <li key={id}>{label(id)}</li>)}</ul>
                : <p>Bisher zeigen die Bewertungen keine wiederkehrende Stärke.</p>}
            </Panel>
            <Panel className="gesamtfeedback__karte">
              <h2>Nächster Übungsfokus</h2>
              <p>{summary.focus ? label(summary.focus) : observations.length
                ? 'Aus den bisherigen Bewertungen ergibt sich kein Übungsbedarf.'
                : 'Noch keine Grundlage für einen Übungsfokus.'}</p>
            </Panel>
          </div>
          <Panel className="gesamtfeedback__karte">
            <h2>Bewertungen je Kriterium</h2>
            {observations.length > 0 ? (
              <>
                <div className="gesamtfeedback__tabelle">
                  <table aria-label="Bewertungen je Kriterium">
                    <thead>
                      <tr><th scope="col">Kriterium</th><th scope="col">Gezeigt</th>
                        <th scope="col">Teilweise gezeigt</th><th scope="col">Übungsbedarf</th></tr>
                    </thead>
                    <tbody>
                      {observations.map(([id, levels]) => (
                        <tr key={id}><th scope="row">{label(id)}</th><td>{levels.Gezeigt}</td>
                          <td>{levels['Teilweise gezeigt']}</td><td>{levels.Übungsbedarf}</td></tr>
                      ))}
                    </tbody>
                  </table>
                </div>
                <p className="hinweis">„Keine Gelegenheit“ fließt nicht in die Kriterienbewertung ein.</p>
              </>
            ) : <p>In den bisherigen Übungen gab es keine bewertbare Gelegenheit.</p>}
          </Panel>
        </>
      )}
    </main>
  )
}
