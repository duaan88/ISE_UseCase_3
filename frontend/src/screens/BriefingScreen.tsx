// Screen „Briefing“ (Figma 08/08b/08d, 278:4150, Stand 04.12.) mit Overlay „Gesprächsleitfaden“ (08h, 540:184).
// Zeigt das Szenario der gewählten Karte, nicht die Persona: Wer anruft, erfährt man erst im Gespräch.
// Die Karte liefert den Standardfokus. Eine Empfehlung oder Variante bringt ihren Übungsfokus mit.

import { useEffect, useRef, useState } from 'react'
import iconBell from '../assets/figma/icon-bell.svg'
import iconCaptionsBlue from '../assets/figma/icon-captions-blue.svg'
import iconCaptions from '../assets/figma/icon-captions.svg'
import iconClock from '../assets/figma/icon-clock.svg'
import iconChevronLeft from '../assets/figma/icon-chevron-left.svg'
import iconHeadphonesWhite from '../assets/figma/icon-headphones-white.svg'
import iconHeadphones from '../assets/figma/icon-headphones.svg'
import iconPlay from '../assets/figma/icon-play-white.svg'
import iconRefresh from '../assets/figma/icon-refresh.svg'
import iconSparkles from '../assets/figma/icon-sparkles.svg'
import iconCheckWeiss from '../assets/figma/icon-check-weiss-13.svg'
import ladeRing from '../assets/figma/lade-ring.svg'
import ladeRingKlein from '../assets/figma/lade-ring-klein.svg'
import radioOff from '../assets/figma/radio-off.svg'
import radioOn from '../assets/figma/radio-on.svg'
import { ApiError, type ApiClient } from '../api/client'
import type { TrainingMode } from '../api/types'
import { personaFor } from '../personas'
import { groupOf, guideSteps } from '../scenarios'
import { Button, Chip, Dialog, Panel } from '../components/ui'
import { PRACTICE_TIPS } from '../practice'
import type { Training } from '../state/useTraining'
import './screens.css'
import './feedback.css'

// Figma 08/08b: Was jeder Modus zeigt (im Figma ausgeblendet, hier als Tooltip).
const MODUS_TEXT: Record<TrainingMode, string> = {
  training: 'Avatar, Untertitel, Leitfaden & Personenakte',
  testing: 'Nur Stimme und Personenakte, keine Hilfen',
}
// Icon je Modus: [ausgewählt (weiß auf Blau), nicht ausgewählt (blau)] – Figma 08 und 08b.
const MODUS_ICON: Record<TrainingMode, [string, string]> = {
  training: [iconCaptions, iconCaptionsBlue],
  testing: [iconHeadphonesWhite, iconHeadphones],
}

/** Briefing vor dem Gespräch: Fall, Schwierigkeit, Modus, Leitfaden; „Gespräch starten“ ruft den Orchestrator. */
export function BriefingScreen({ api, t }: { api: ApiClient; t: Training }) {
  const [preparing, setPreparing] = useState(false)
  const [variantError, setVariantError] = useState('')
  const request = useRef<symbol | null>(null)
  useEffect(() => () => { request.current = null }, [])
  const options = t.options
  const [guideOpen, setGuideOpen] = useState(false)
  if (!options) return null
  const group = groupOf(options, t.selection.scenarioId)
  const card = group?.main ?? options.scenarios.find((s) => s.scenario_id === t.selection.scenarioId)
  const scenario = options.scenarios.find((s) => s.scenario_id === t.selection.scenarioId)
  // Thema und Produkt der Karte, nicht der zufällig gewählten Persona (Figma 08 nennt keinen Namen).
  const cardPersona = personaFor(card?.scenario_id ?? t.selection.scenarioId)
  const variant = t.selection.variant
  const hasCaseFile = !variant && Boolean(scenario?.case_file)
  const focus = variant?.criterion_id ?? t.selection.focus
  const title = card?.title ?? t.selection.scenarioId
  const difficulty = options.difficulty_presets[t.selection.preset] ?? t.selection.preset
  const starting = t.busy === 'start'
  const startError = t.error?.operation === 'start' ? t.error : null

  const cancelVariant = () => {
    request.current = null
    setPreparing(false)
  }

  const prepareVariant = async () => {
    if (request.current || starting || !card?.supports_variants) return
    const token = Symbol()
    request.current = token
    setVariantError('')
    setPreparing(true)
    try {
      const next = await api.getScenarioVariant(card.scenario_id, focus, variant?.scenario_id)
      // Antworten nach Abbruch oder Verlassen des Briefings gelten nicht mehr.
      if (request.current === token) t.setVariant(next)
    } catch (error) {
      if (request.current === token) {
        setVariantError(error instanceof ApiError ? error.message : 'Bitte versuche es erneut.')
      }
    } finally {
      if (request.current === token) cancelVariant()
    }
  }

  // Figma 08/08d „Neu generieren“: Karten mit Fallgenerator holen eine neue Variante,
  // sonst wird eine andere vorhandene Persona der Karte gewählt.
  const canRegenerate = Boolean(card?.supports_variants) || (group?.variants.length ?? 0) > 1
  const regenerate = () => {
    if (card?.supports_variants) void prepareVariant()
    else t.otherCase()
  }
  // Figma 08: Fokus als kurzer Chip; der ausführliche Trainingsfokus steht im Tooltip.
  const focusShort = focus ? options.criteria[focus] ?? focus : card?.focus_short ?? card?.focus
  const focusLong = focus ? PRACTICE_TIPS[focus] : card?.focus

  return (
    <main className="inhalt">
      <Button variant="text" icon={iconChevronLeft} className="zurueck" onClick={t.backToSelect}>
        Zurück zu den Szenarien
      </Button>
      <h1 className="titel briefing__titel">Szenario: {title}</h1>
      {variantError && (
        <div className="fehlerkarte" role="alert">
          <p>Die neue Variante konnte nicht vorbereitet werden. {variantError}</p>
          <Button variant="secondary" onClick={() => void prepareVariant()} disabled={starting || preparing}>
            Erneut versuchen
          </Button>
        </div>
      )}

      {/* Figma 08 (Stand 04.12.): eine Karte, links der Fall, rechts Modus und Start. */}
      <Panel className="briefing-karte">
        <div className="briefing-fall">
          <div className="briefing-fall__symbol" aria-hidden="true">
            <span className="briefing-fall__glocke"><img src={iconBell} alt="" width={30} height={30} /></span>
          </div>
          <h2 className="briefing-fall__titel">Gleich klingelt das Telefon</h2>
          <div className="chips briefing-fall__chips">
            {cardPersona && <Chip>{cardPersona.product}</Chip>}
            <Chip>{difficulty}</Chip>
            {variant && <Chip tone="green">Anderer Fall</Chip>}
            {card?.minutes && <Chip><img src={iconClock} alt="" width={12} height={12} />ca. {card.minutes} Min</Chip>}
            {focusShort && (
              <span className="chip chip--neutral briefing-fall__fokus" title={focusLong ?? undefined}>
                Fokus: <strong>{focusShort}</strong>
              </span>
            )}
          </div>
          {canRegenerate && (
            <Button variant="secondary" icon={iconRefresh} className="briefing-fall__neu"
              disabled={starting || preparing} onClick={regenerate}>Neu generieren</Button>
          )}
        </div>

        <div className="einrichten" role="group" aria-label="Gespräch einrichten">
          {/* Vom Start (Figma 08f/08g): nur der gewählte Modus; über „Szenarien“ (08/08b): beide zur Wahl. */}
          <h2 className="einrichten__titel">
            {t.selection.modeLocked ? 'So übst du diesen Fall' : 'Wie möchtest du diesen Fall üben?'}
          </h2>
          {t.selection.modeLocked ? (
            <div className="modus modus--aktiv modus--fest">
              <span className="modus__icon"><img src={MODUS_ICON[t.selection.mode][0]} alt="" width={20} height={20} /></span>
              <span className="modus__text">
                <strong>{options.training_modes[t.selection.mode]}</strong>
                <small>{MODUS_TEXT[t.selection.mode]}</small>
              </span>
            </div>
          ) : (
          <div role="radiogroup" aria-label="Modus" className="modi">
            {(Object.keys(options.training_modes) as TrainingMode[]).map((mode) => {
              const active = t.selection.mode === mode
              return (
                <button key={mode} type="button" role="radio" aria-checked={active} title={MODUS_TEXT[mode]}
                  className={`modus${active ? ' modus--aktiv' : ''}`} onClick={() => t.setMode(mode)}>
                  <span className="modus__icon">
                    <img src={MODUS_ICON[mode][active ? 0 : 1]} alt="" width={20} height={20} />
                  </span>
                  <span className="modus__text"><strong>{options.training_modes[mode]}</strong></span>
                  <img src={active ? radioOn : radioOff} alt="" width={20} height={20} />
                </button>
              )
            })}
          </div>
          )}
          <Button wide icon={iconPlay} disabled={starting || preparing} onClick={() => void t.start()}>
            {starting ? 'Gespräch wird gestartet …' : 'Gespräch starten'}
          </Button>
          {startError && (
            <div className="fehlerkarte fehlerkarte--klein" role="alert">
              <p>{startError.message}</p>
              {startError.retryable && <Button variant="secondary" disabled={preparing}
                onClick={() => void t.retry()}>Erneut versuchen</Button>}
            </div>
          )}
          <Button variant="text" className="einrichten__leitfaden" onClick={() => setGuideOpen(true)}>
            Leitfaden ansehen
          </Button>
          {/* Datenschutz: Mit Cloud-Stimme verlässt der Kundentext das Backend (nicht im Figma, aber Pflichthinweis). */}
          {options.cloud_voice && (
            <p className="einrichten__hinweis">
              Zum Vorlesen werden die Kundentexte an ElevenLabs übermittelt; das Audio liegt nur während
              der Übung im Arbeitsspeicher.
            </p>
          )}
        </div>
      </Panel>

      <GuideDialog hasCaseFile={hasCaseFile} open={guideOpen} onClose={() => setGuideOpen(false)} />
      <Dialog className="briefing__ladefenster" open={preparing} title="Neue Variante wird vorbereitet"
        leading={<div className="ladekarte__ring">
          <img className="ladekarte__drehen" src={ladeRing} alt="" width={104} height={104} />
          <img className="ladekarte__icon" src={iconSparkles} alt="" width={36} height={36} />
        </div>}
        onClose={cancelVariant} actions={<Button variant="text" onClick={cancelVariant}>Abbrechen</Button>}>
        <ul className="ladekarte__schritte">
          <li><span className="haken"><img src={iconCheckWeiss} alt="" width={13} height={13} /></span>Szenario: {title}</li>
          <li><span className="haken"><img src={iconCheckWeiss} alt="" width={13} height={13} /></span>Schwierigkeit: {difficulty}</li>
          <li className="aktiv"><img className="ladekarte__drehen" src={ladeRingKlein} alt="" width={22} height={22} />Fall wird ausgewählt</li>
        </ul>
        <div className="ladekarte__fortschritt" aria-hidden="true" />
      </Dialog>
    </main>
  )
}

/** Figma 08h: Gesprächsleitfaden als Overlay mit den sechs Schritten. */
export function GuideDialog({ open, onClose, hasCaseFile }: { open: boolean; onClose: () => void; hasCaseFile: boolean }) {
  return (
    <Dialog open={open} title="Gesprächsleitfaden" onClose={onClose} className="dialog--leitfaden"
      actions={<Button variant="text" onClick={onClose}>Schließen</Button>}>
      <ol className="leitfaden-liste">
        {guideSteps(hasCaseFile).map(([titel, text], i) => (
          <li key={titel}>
            <span className="leitfaden-liste__nr">{i + 1}</span>
            <span><strong>{titel}</strong><small>{text}</small></span>
          </li>
        ))}
      </ol>
    </Dialog>
  )
}
