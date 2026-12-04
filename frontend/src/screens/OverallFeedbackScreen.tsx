// Gesamtfeedback (alle bewerteten Übungen dieses Besuchs) und Trainingsprofil (freiwillig im Browser
// gespeichert). Die Verdichtung rechnet das Backend (POST /overall-feedback) ohne Modellaufruf;
// diese Ansicht zeigt nur Ergebnis, Übungsvorschläge und Fortschritt an.
import { useEffect, useMemo, useState } from 'react'
import iconPlayBlue from '../assets/figma/icon-play-blue.svg'
import iconPhoneOffRed28 from '../assets/figma/icon-phone-off-red-28.svg'
import type { ApiClient } from '../api/client'
import type { CriterionProgress, OverallFeedback, RatedExercise } from '../api/types'
import { Button, Chip, Dialog, Panel } from '../components/ui'
import { personaFor } from '../personas'
import { PRACTICE_TIPS } from '../practice'
import type { Training } from '../state/useTraining'
import './screens.css'

const MODES = [['training', 'Training'], ['testing', 'Simulation']] as const
const numberFormat = new Intl.NumberFormat('de-DE', { maximumFractionDigits: 2 })

/** Fortschritt eines Kriteriums: Durchschnitt früherer und jüngster Bewertungen (0–2 Punkte). */
function ProgressRow({ label, earlier, recent, sample_size }: CriterionProgress & { label: string }) {
  const change = recent > earlier ? 'Verbessert' : recent < earlier ? 'Gesunken' : 'Unverändert'
  const periods = [['Früher', earlier], ['Zuletzt', recent]] as const
  return (
    <li className="lernverlauf__kriterium">
      <div className="lernverlauf__zeile"><strong>{label}</strong><span>{change}</span></div>
      {periods.map(([period, score]) => {
        const average = score / sample_size
        return (
          <div className="lernverlauf__messwert" key={period}>
            <span>{period}</span>
            <meter min={0} max={2} value={average} aria-label={`${label}: ${period}`} />
            <span>{numberFormat.format(average)} von 2</span>
          </div>
        )
      })}
      <small>{sample_size} {sample_size === 1 ? 'Bewertung' : 'Bewertungen'} je Zeitraum</small>
    </li>
  )
}

/**
 * personal = „Profil & Einstellungen“ (Figma 11) mit dem Trainingsprofil (gespeicherte Übungen),
 * sonst Gesamtfeedback des aktuellen Besuchs. Bezeichnungen wie in Figma (Entscheidung 04.12.).
 */
export function OverallFeedbackScreen({ api, t, personal }: { api: ApiClient; t: Training; personal: boolean }) {
  const [result, setResult] = useState<{ exercises: RatedExercise[]; summary: OverallFeedback | null } | null>(null)
  const [attempt, setAttempt] = useState(0)
  const [confirmDelete, setConfirmDelete] = useState(false)
  const [chosenFocus, setChosenFocus] = useState('')
  const visit = useMemo(() => [...t.ratedExercises.values()], [t.ratedExercises])
  const exercises = personal ? t.profile.exercises : visit
  const summary = result?.exercises === exercises ? result.summary : null
  const failed = result?.exercises === exercises && result.summary === null

  // Neu verdichten, wenn sich die Übungsliste ändert oder „Erneut versuchen“ gewählt wird.
  // Das Ergebnis gilt nur für genau diese Liste (Vergleich über die Referenz).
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
  const practice = summary?.practice ?? []
  const label = (id: string) => t.options?.criteria[id] ?? id
  const practiceCases = t.options?.practice_cases ?? {}
  const focusChoices = Object.keys(practiceCases)
  const automatic = practice.length > 0
  // Das Backend liefert die Reihenfolge. Eine manuelle Auswahl gilt nur für diese Ansicht.
  const suggestedFocus = automatic ? practice : chosenFocus ? [chosenFocus] : []

  return (
    <main className={`inhalt gesamtfeedback${personal ? ' lernprofil' : ''}`}>
      <Button variant="text" className="zurueck" onClick={t.closeOverall}>
        {t.view?.feedback_status === 'ready' ? 'Zurück zur Auswertung' : 'Zurück zu den Szenarien'}
      </Button>
      <header className="kopf">
        <h1 className="titel">{personal ? 'Profil & Einstellungen' : 'Gesamtfeedback'}</h1>
        <p className="untertitel">{personal ? 'Dein Übungsfokus aus früheren und aktuellen Bewertungen.'
          : 'Bewertete Trainings und Simulationen in diesem Besuch.'}</p>
      </header>
      <div className={personal ? 'lernprofil__spalten' : undefined}>
        {personal && (
          <Panel as="aside" className="gesamtfeedback__karte lernprofil__datenschutz">
            <h2>Datenschutz &amp; Trainingsprofil</h2>
            <p>Bei abgerufenem Feedback speichert dieser Browser ab der Aktivierung nur den Übungsmodus und die
              Kriterienbewertungen. Das Profil bleibt nach dem Schließen verfügbar und ist für Mitnutzende
              dieses Browsers sichtbar. Du kannst es jederzeit löschen.</p>
            {t.profile.error && <p role="alert">{t.profile.error}</p>}
            <Dialog open={confirmDelete && !!exercises} title="Trainingsprofil löschen?"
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
                <strong>Trainingsprofil aktiv</strong>
                <Button variant="danger-soft" onClick={() => setConfirmDelete(true)}>Trainingsprofil löschen</Button>
              </>
            ) : (
              <div className="chips">
                <Button onClick={t.profile.enable}>Ja, Trainingsprofil anlegen</Button>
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
          {(!exercises?.length || summary || failed) && (
            <Panel className="gesamtfeedback__karte uebungsvorschlaege">
              <h2>Was du weiter üben kannst</h2>
              <p>Die Vorschläge sind freiwillig. Du kannst jederzeit ein anderes Szenario auswählen.</p>
              {automatic ? (
                <p className="hinweis">Für die Empfehlung zählt je Kriterium die letzte
                  bewertbare Übung pro Modus. „Übungsbedarf“ hat Vorrang vor „Teilweise gezeigt“.
                  Bei Gleichstand zählen bis zu drei Bewertungen pro Modus.</p>
              ) : focusChoices.length > 0 && (
                <>
                  <p>{observations.length ? 'Aktuell ist kein Übungsbedarf erkennbar. Wenn du möchtest, wähle selbst einen Fokus.'
                    : 'Wähle einen Übungsfokus, um einen passenden Fall zu sehen.'}</p>
                  <div className="chips" role="group" aria-label="Übungsfokus wählen">
                    {focusChoices.map((id) => (
                      <Button key={id} variant={chosenFocus === id ? 'primary' : 'secondary'}
                        aria-pressed={chosenFocus === id} onClick={() => setChosenFocus(id)}>{label(id)}</Button>
                    ))}
                  </div>
                </>
              )}
              {suggestedFocus.length > 0 && (
                <ol className="uebungsvorschlaege__liste">
                  {suggestedFocus.map((id) => {
                    const match = practiceCases[id]
                    const scenario = t.options?.scenarios.find(({ scenario_id }) => scenario_id === match?.scenario_id)
                    const persona = scenario && personaFor(scenario.scenario_id)
                    return (
                      <li key={id} className="uebungsvorschlaege__fall">
                        <strong>{label(id)}</strong>
                        {PRACTICE_TIPS[id] && <p>{PRACTICE_TIPS[id]}</p>}
                        {scenario && (
                          <>
                            <h3>{scenario.title}</h3>
                            {persona && <p>{persona.name}</p>}
                            <p>{match.reason}</p>
                            <Button variant="secondary" icon={iconPlayBlue} aria-label={`Fall üben: ${scenario.title}`}
                              onClick={() => t.chooseScenario(scenario.scenario_id, id)}>Fall üben</Button>
                          </>
                        )}
                      </li>
                    )
                  })}
                </ol>
              )}
              <Button variant="text" onClick={t.backToSelect}>Szenario zum Üben auswählen</Button>
            </Panel>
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
              <Panel className="gesamtfeedback__karte">
                <h2>Wiederkehrende Stärken</h2>
                {summary.strengths.length > 0
                  ? <ul>{summary.strengths.map((id) => <li key={id}>{label(id)}</li>)}</ul>
                  : <p>Bisher zeigen die Bewertungen keine wiederkehrende Stärke.</p>}
              </Panel>
              {personal && (
                <Panel className="gesamtfeedback__karte lernverlauf">
                  <h2>Mein Fortschritt</h2>
                  <p className="hinweis">Verglichen werden je Kriterium die frühesten und neuesten
                    bewertbaren Übungen in gleich großen Gruppen von bis zu drei. „Übungsbedarf“
                    zählt 0, „Teilweise gezeigt“ 1 und „Gezeigt“ 2 Punkte. Bei nur einer Bewertung
                    pro Gruppe ist der Vergleich eine erste Orientierung. Fall und Schwierigkeit
                    können sich zwischen den Übungen unterscheiden.</p>
                  <div className="gesamtfeedback__raster">
                    {MODES.map(([mode, name]) => {
                      const comparisons = Object.entries(summary.progress?.[mode] ?? {})
                      return (
                        <section className="lernverlauf__modus" key={mode}>
                          <h3>{name}</h3>
                          {comparisons.length > 0
                            ? <ul>{comparisons.map(([id, comparison]) => (
                              <ProgressRow key={id} label={label(id)} {...comparison} />
                            ))}</ul>
                            : <p className="hinweis">Für einen Vergleich braucht es mindestens zwei
                              bewertbare Übungen zum selben Kriterium.</p>}
                        </section>
                      )
                    })}
                  </div>
                </Panel>
              )}
              <Panel className="gesamtfeedback__karte">
                <h2>Bewertungen je Kriterium</h2>
                <p className="hinweis">Die Einzelauswertung enthält die Begründungen und Zitate. Eine Stärke
                  wurde mindestens zweimal gezeigt und öfter gezeigt als mit „Teilweise gezeigt“ und
                  „Übungsbedarf“ zusammen bewertet.</p>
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
