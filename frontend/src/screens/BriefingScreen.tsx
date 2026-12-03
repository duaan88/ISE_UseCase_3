// Screen „Briefing“ (Figma 08, 278:4150). Zeigt den echten Ablauf des Orchestrators statt des
// Figma-Leitfadens (Personenakte/meineAllianz gibt es im Programm nicht) und die Moduswahl.
// Nicht umgesetzt (Gruppe C): Trainingsfokus je Fall, „Neue Variante“, Lernpfad, Mikrofon-Check,
// Moduswechsel im Gespräch (der Modus ist Teil der Sitzung und bleibt fest).

import iconBell from '../assets/figma/icon-bell.svg'
import iconCaptionsBlue from '../assets/figma/icon-captions-blue.svg'
import iconCaptions from '../assets/figma/icon-captions.svg'
import iconChevronLeft from '../assets/figma/icon-chevron-left.svg'
import iconHeadphonesWhite from '../assets/figma/icon-headphones-white.svg'
import iconHeadphones from '../assets/figma/icon-headphones.svg'
import iconPlay from '../assets/figma/icon-play-white.svg'
import radioOff from '../assets/figma/radio-off.svg'
import radioOn from '../assets/figma/radio-on.svg'
import type { TrainingMode } from '../api/types'
import { personaFor } from '../personas'
import { Button, Chip, Panel } from '../components/ui'
import type { Training } from '../state/useTraining'
import './screens.css'

/**
 * Gesprächsleitfaden aus Figma 08/08b (statischer Hinweis, keine Schrittverfolgung). Schritt 3 ohne
 * Personenakte, die es im Programm nicht gibt (Gruppe C14).
 */
const SCHRITTE: [string, string][] = [
  ['Begrüßen', 'Allianz, dein Name, Tagesgruß'],
  ['Wer ruft an?', 'Name und ggf. Vertragsnummer merken'],
  ['Daten abgleichen', 'Mobilnummer und E-Mail mit der Kundin bzw. dem Kunden prüfen'],
  ['Anliegen klären', 'Zuhören, nachfragen, Lösung anbieten'],
  ['meineAllianz anbieten', 'Passend zum Anliegen – der Kunde entscheidet'],
  ['Zusammenfassen', 'Lösung und nächste Schritte, dann Kundenbefragung'],
]

// Figma 08: „Avatar, Untertitel, Leitfaden & Fallinfos“ / „Nur Stimme und Personenakte – keine Hilfen“,
// angepasst an das, was das Programm zeigt (kein Leitfaden im Gespräch, keine Personenakte).
const MODUS_TEXT: Record<TrainingMode, string> = {
  training: 'Avatar, Untertitel und Gesprächsverlauf',
  testing: 'Nur Stimme – keine Hilfen',
}
// Icon je Modus: [ausgewählt (weiß auf Blau), nicht ausgewählt (blau)] – Figma 08 und 08b.
const MODUS_ICON: Record<TrainingMode, [string, string]> = {
  training: [iconCaptions, iconCaptionsBlue],
  testing: [iconHeadphonesWhite, iconHeadphones],
}

export function BriefingScreen({ t }: { t: Training }) {
  const options = t.options
  if (!options) return null
  const scenario = options.scenarios.find((s) => s.scenario_id === t.selection.scenarioId)
  const persona = personaFor(t.selection.scenarioId)
  const starting = t.busy === 'start'
  const startError = t.error?.operation === 'start' ? t.error : null

  return (
    <main className="inhalt">
      <Button variant="text" icon={iconChevronLeft} className="zurueck" onClick={t.backToSelect}>
        Zurück zu den Szenarien
      </Button>
      <header className="kopf kopf--briefing">
        <h1 className="titel">Szenario: {scenario?.title ?? t.selection.scenarioId}</h1>
        <div className="chips">
          {persona && <>
            <Chip>{persona.product}</Chip>
            <Chip tone="blue">{persona.name}</Chip>
          </>}
          <Chip>{options.difficulty_presets[t.selection.preset] ?? t.selection.preset}</Chip>
          <Chip tone="blue">Fiktiver Fall</Chip>
        </div>
      </header>

      <div className="spalten">
        <Panel className="auftrag">
          <div className="auftrag__kopf">
            <div className="auftrag__icon"><img src={iconBell} alt="" width={26} height={26} /></div>
            <div>
              <h2 className="auftrag__titel">Gleich klingelt das Telefon</h2>
              <p className="auftrag__text">
                Wer anruft und warum, erfährst du erst im Gespräch – wie im echten Kundenservice.
                {/* Rundenlimit aus /options (Teamentscheidung 03.12.), nicht im Frontend festgeschrieben. */}
                {scenario?.turn_limit && ` Das Gespräch hat höchstens ${scenario.turn_limit} Runden.`}
              </p>
            </div>
          </div>
          <div className="leitfaden">
            <h3 className="leitfaden__titel">So läuft jedes Gespräch ab</h3>
            <ol className="leitfaden__schritte">
              {SCHRITTE.map(([titel, text], i) => (
                <li key={titel} className="schritt">
                  <span className="schritt__nr">{i + 1}</span>
                  <span><strong>{titel}</strong><small>{text}</small></span>
                </li>
              ))}
            </ol>
          </div>
        </Panel>

        <Panel as="aside" className="einrichten" aria-label="Gespräch einrichten">
          <h2 className="einrichten__titel">So möchtest du üben</h2>
          <div role="radiogroup" aria-label="Modus" className="modi">
            {(Object.keys(options.training_modes) as TrainingMode[]).map((mode) => {
              const active = t.selection.mode === mode
              return (
                <button key={mode} type="button" role="radio" aria-checked={active}
                  className={`modus${active ? ' modus--aktiv' : ''}`} onClick={() => t.setMode(mode)}>
                  <span className="modus__icon">
                    <img src={MODUS_ICON[mode][active ? 0 : 1]} alt="" width={20} height={20} />
                  </span>
                  <span className="modus__text">
                    <strong>{options.training_modes[mode]}</strong>
                    <small>{MODUS_TEXT[mode]}</small>
                  </span>
                  <img src={active ? radioOn : radioOff} alt="" width={20} height={20} />
                </button>
              )
            })}
          </div>
          <Button wide icon={iconPlay} disabled={starting} onClick={() => void t.start()}>
            {starting ? 'Gespräch wird gestartet …' : 'Gespräch starten'}
          </Button>
          {startError && (
            <div className="fehlerkarte fehlerkarte--klein" role="alert">
              <p>{startError.message}</p>
              {startError.retryable && <Button variant="secondary" onClick={() => void t.retry()}>Erneut versuchen</Button>}
            </div>
          )}
          <p className="einrichten__hinweis">
            Anonym: kein Login, das Gespräch wird nicht gespeichert.
            {/* Datenschutz (Befund Pauline 03.12.): Mit Cloud-Stimme verlässt der Kundentext das Backend. */}
            {options.cloud_voice && ' Zum Vorlesen werden die Kundentexte an ElevenLabs übermittelt; das Audio '
              + 'liegt nur während der Übung im Arbeitsspeicher.'}
          </p>
        </Panel>
      </div>
    </main>
  )
}
