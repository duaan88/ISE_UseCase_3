import { useEffect, useMemo, useState } from 'react'
import iconPhoneOffRed28 from '../assets/figma/icon-phone-off-red-28.svg'
import type { ApiClient } from '../api/client'
import type { OverallFeedback, RatedExercise } from '../api/types'
import { Button, Chip, Dialog, Panel } from '../components/ui'
import type { Training } from '../state/useTraining'
import './screens.css'

export function OverallFeedbackScreen({ api, t, personal }: { api: ApiClient; t: Training; personal: boolean }) {
  const [result, setResult] = useState<{ exercises: RatedExercise[]; summary: OverallFeedback | null } | null>(null)
  const [attempt, setAttempt] = useState(0)
  const [confirmDelete, setConfirmDelete] = useState(false)
  const visit = useMemo(() => [...t.ratedExercises.values()], [t.ratedExercises])
  const exercises = personal ? t.profile.exercises : visit
  const summary = result?.exercises === exercises ? result.summary : null
  const failed = result?.exercises === exercises && result.summary === null

  useEffect(() => {
    if (!exercises?.length) return
    let active = true
    void api.getOverallFeedback(exercises).then(
      (result) => { if (active) setResult({ exercises, summary: result }) },
      () => { if (active) setResult({ exercises, summary: null }) },
    )
    return () => { active = false }
  }, [api, attempt, exercises])

  const observations = Object.entries(summary?.criteria ?? {})
  const label = (id: string) => t.options?.criteria[id] ?? id

  return (
    <main className={`inhalt gesamtfeedback${personal ? ' lernprofil' : ''}`}>
      <Button variant="text" className="zurueck" onClick={t.closeOverall}>
        {t.view?.feedback_status === 'ready' ? 'Zurück zur Auswertung' : 'Zurück zu den Szenarien'}
      </Button>
      <header className="kopf">
        <h1 className="titel">{personal ? 'Lernprofil' : 'Gesamtfeedback'}</h1>
        <p className="untertitel">{personal ? 'Dein Übungsfokus aus früheren und aktuellen Bewertungen.'
          : 'Bewertete Trainings und Simulationen in diesem Besuch.'}</p>
      </header>
      <div className={personal ? 'lernprofil__spalten' : undefined}>
        {personal && (
          <Panel as="aside" className="gesamtfeedback__karte lernprofil__datenschutz">
            <h2>Datenschutz &amp; Lernprofil</h2>
            <p>Bei abgerufenem Feedback speichert dieser Browser ab der Aktivierung nur den Übungsmodus und die
              Kriterienbewertungen. Das Profil bleibt nach dem Schließen verfügbar und ist für Mitnutzende
              dieses Browsers sichtbar. Du kannst es jederzeit löschen.</p>
            {t.profile.error && <p role="alert">{t.profile.error}</p>}
            <Dialog open={confirmDelete && !!exercises} title="Lernprofil löschen?"
              icon={iconPhoneOffRed28} onClose={() => setConfirmDelete(false)}
              actions={<>
                <Button variant="danger-soft" onClick={() => { t.profile.remove(); setConfirmDelete(false) }}>
                  Profil und Daten löschen
                </Button>
                <Button variant="text" onClick={() => setConfirmDelete(false)}>Abbrechen</Button>
              </>}>
              Die gespeicherten Bewertungen und deine Einwilligung werden aus diesem Browser entfernt.
            </Dialog>
            {exercises ? (
              <>
                <strong>Lernprofil ist aktiv</strong>
                <Button variant="danger-soft" onClick={() => setConfirmDelete(true)}>Lernprofil löschen</Button>
              </>
            ) : (
              <div className="chips">
                <Button onClick={t.profile.enable}>Zustimmen und Lernprofil aktivieren</Button>
                {t.profile.error && <Button variant="secondary" onClick={t.profile.remove}>Lokale Profildaten löschen</Button>}
              </div>
            )}
          </Panel>
        )}
        <div className="gesamtfeedback__layout">
          {exercises?.length === 0 && (
            <Panel className="gesamtfeedback__karte"><p>{personal ? 'Seit der Aktivierung gibt es noch keine bewertete Übung.'
              : 'Noch keine bewertete Übung in diesem Besuch.'}</p></Panel>
          )}
          {!!exercises?.length && !summary && !failed && <p role="status">Gesamtfeedback wird geladen …</p>}
          {failed && (
            <div className="fehlerkarte" role="alert">
              <p>Das Gesamtfeedback konnte nicht geladen werden.</p>
              <Button variant="secondary" onClick={() => { setResult(null); setAttempt((value) => value + 1) }}>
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
                <p className="hinweis">Die Einzelauswertung enthält die Begründungen und Zitate. Für den Übungsfokus
                  zählen zuerst Bewertungen mit „Übungsbedarf“, dann „Teilweise gezeigt“. Eine Stärke wurde
                  mindestens zweimal gezeigt und öfter gezeigt als mit diesen beiden Stufen bewertet.</p>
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
        </div>
      </div>
    </main>
  )
}
