// Screen „Briefing“ (Figma 08/08b, 278:4150, Stand 03.12.) mit Overlay „Gesprächsleitfaden“ (08h, 540:184).
// Zeigt das Szenario der gewählten Karte, nicht die Persona: Wer anruft, erfährt man erst im Gespräch.
// Die Karte liefert den Standardfokus. Eine Empfehlung oder Variante bringt ihren Übungsfokus mit.

import { useEffect, useRef, useState } from 'react'
import iconBell from '../assets/figma/icon-bell.svg'
import iconCaptionsBlue from '../assets/figma/icon-captions-blue.svg'
import iconCaptions from '../assets/figma/icon-captions.svg'
import iconCheckGreen from '../assets/figma/icon-check-green.svg'
import iconChevronLeft from '../assets/figma/icon-chevron-left.svg'
import iconHeadphonesWhite from '../assets/figma/icon-headphones-white.svg'
import iconHeadphones from '../assets/figma/icon-headphones.svg'
import iconInfo from '../assets/figma/icon-info-leitfaden.svg'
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
import { recognitionCtor } from '../voice/speech'
import './screens.css'
import './feedback.css'

// Figma 08/08b: Was jeder Modus zeigt.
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
  // Figma 08 „Mikrofon bereit“: Spracheingabe im Browser vorhanden; sonst bleibt Text (Fallback).
  const micReady = recognitionCtor() !== null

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

  return (
    <main className="inhalt">
      <Button variant="text" icon={iconChevronLeft} className="zurueck" onClick={t.backToSelect}>
        Zurück zu den Szenarien
      </Button>
      <header className="kopf kopf--zeile">
        <div className="kopf kopf--briefing">
          <h1 className="titel">Szenario: {title}</h1>
          <div className="chips">
            {cardPersona && <Chip>{cardPersona.product}</Chip>}
            <Chip>{difficulty}</Chip>
            {card?.minutes && <Chip>ca. {card.minutes} Min</Chip>}
            <Chip tone="blue">Fiktiver Fall</Chip>
            {variant && <Chip tone="green">Neue Variante</Chip>}
          </div>
        </div>
        {card?.supports_variants ? (
          <div className="briefing__varianten">
            <Button variant="secondary" icon={iconRefresh} disabled={starting || preparing}
              onClick={() => void prepareVariant()}>{variant ? 'Andere Variante' : 'Neue Variante'}</Button>
            {variant && <Button variant="text" disabled={starting || preparing}
              onClick={() => { t.setVariant(); setVariantError('') }}>Zum Standardfall</Button>}
          </div>
        ) : group && group.variants.length > 1 && (
          <Button variant="secondary" icon={iconRefresh} disabled={starting} onClick={t.otherCase}>Anderer Fall</Button>
        )}
      </header>
      {variantError && (
        <div className="fehlerkarte" role="alert">
          <p>Die neue Variante konnte nicht vorbereitet werden. {variantError}</p>
          <Button variant="secondary" onClick={() => void prepareVariant()} disabled={starting || preparing}>
            Erneut versuchen
          </Button>
        </div>
      )}

      <div className="spalten">
        <Panel className="auftrag">
          <div className="auftrag__kopf">
            <div className="auftrag__icon"><img src={iconBell} alt="" width={26} height={26} /></div>
            <div>
              <h2 className="auftrag__titel">Gleich klingelt das Telefon</h2>
              <p className="auftrag__text">
                Wer anruft und warum, erfährst du erst im Gespräch, genau wie im echten Kundenservice.
                {/* Rundenlimit aus /options (Teamentscheidung 03.12.), nicht im Frontend festgeschrieben. */}
                {scenario?.turn_limit && ` Das Gespräch hat höchstens ${scenario.turn_limit} Runden.`}
              </p>
            </div>
          </div>
          {(focus || card?.focus) && (
            <div className="fokus">
              <h3 className="fokus__label">Dein Trainingsfokus</h3>
              <p className="fokus__text">{focus ? options.criteria[focus] ?? focus : card?.focus}</p>
              {focus && PRACTICE_TIPS[focus] && <p className="fokus__text">{PRACTICE_TIPS[focus]}</p>}
            </div>
          )}
          <button type="button" className="leitfaden-knopf" onClick={() => setGuideOpen(true)}>
            <span className="leitfaden-knopf__icon"><img src={iconInfo} alt="" width={18} height={18} /></span>
            <span className="leitfaden-knopf__text">
              <strong>Gesprächsleitfaden</strong>
              <small>So läuft jedes Gespräch ab: {guideSteps(hasCaseFile).length} Schritte</small>
            </span>
          </button>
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
                  <small>{variant
                    ? (mode === 'training' ? 'Untertitel, Leitfaden und Gesprächsverlauf' : 'Nur Stimme – Text bei Bedarf')
                    : MODUS_TEXT[mode]}</small>
                  </span>
                  <img src={active ? radioOn : radioOff} alt="" width={20} height={20} />
                </button>
              )
            })}
          </div>
          <p className={`mikrocheck${micReady ? '' : ' mikrocheck--aus'}`}>
            {micReady && <img src={iconCheckGreen} alt="" width={14} height={14} />}
            {micReady ? 'Mikrofon bereit' : 'Spracheingabe in diesem Browser nicht verfügbar – du tippst deine Antworten.'}
          </p>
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
          <p className="einrichten__hinweis">
            Der Modus gilt für das ganze Gespräch. Anonym: kein Login, das Gespräch wird nicht gespeichert.
            {/* Datenschutz: Mit Cloud-Stimme verlässt der Kundentext das Backend. */}
            {options.cloud_voice && ' Zum Vorlesen werden die Kundentexte an ElevenLabs übermittelt; das Audio '
              + 'liegt nur während der Übung im Arbeitsspeicher.'}
          </p>
        </Panel>
      </div>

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
