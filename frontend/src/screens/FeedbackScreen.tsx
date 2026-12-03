// Auswertung (Figma 19, 278:2725) und Ladekarte „Feedback wird erstellt“ (Figma 18, 278:2953).
// Zeigt den Bericht des Bewertungs-Agenten unverändert: Stufen, Begründungen, Belege (Runde + Zitat),
// kritische Befunde, Stärken, Verbesserungen, nächster Übungsschritt und Coach-Tipp.
// Nicht umgesetzt (Gruppe C): Stimmungsverlauf, Ergebnis-Check, „Mein Fortschritt“, Lerneinheit,
// „Neue Variante“. Personalisierte Anrede entfällt im anonymen Modus (W11).

import { useState, type ReactNode } from 'react'
import iconCheckBig from '../assets/figma/icon-check-big.svg'
import iconCheckGreen from '../assets/figma/icon-check-green.svg'
import iconCheckWeiss from '../assets/figma/icon-check-weiss-13.svg'
import iconChevronDown from '../assets/figma/icon-chevron-down-grey.svg'
import iconChevronUp from '../assets/figma/icon-chevron-up-grey.svg'
import iconInfo from '../assets/figma/icon-info.svg'
import iconList from '../assets/figma/icon-list.svg'
import iconMessage from '../assets/figma/icon-message.svg'
import iconRefreshWhite from '../assets/figma/icon-refresh-white.svg'
import iconShield from '../assets/figma/icon-shield.svg'
import iconSparkles from '../assets/figma/icon-sparkles.svg'
import iconTarget from '../assets/figma/icon-target.svg'
import ladeRingKlein from '../assets/figma/lade-ring-klein.svg'
import ladeRing from '../assets/figma/lade-ring.svg'
import logo from '../assets/figma/logo-allianz.svg'
import type { Evidence, Feedback, Level, Message, SessionView } from '../api/types'
import { Button, Chip } from '../components/ui'
import { personaFor } from '../personas'
import type { Training } from '../state/useTraining'
import { END_REASON_TEXT, formatDuration } from '../format'
import { summaryTitle } from './summaryTitle'
import './feedback.css'

/** Darstellung der vier Programmstufen im Figma-Balkenlayout (W7). */
const LEVEL_STYLE: Record<Level, { bars: number; tone: 'gruen' | 'blau' | 'gelb' | 'grau' }> = {
  'Gezeigt': { bars: 5, tone: 'gruen' },
  'Teilweise gezeigt': { bars: 3, tone: 'blau' },
  'Übungsbedarf': { bars: 2, tone: 'gelb' },
  'Keine Gelegenheit': { bars: 0, tone: 'grau' },
}

/** Ladekarte (Figma 18) mit tatsächlichen Schritten und ohne geschätzten Fortschrittswert (W8). */
export function FeedbackLoading({ view }: { view: SessionView }) {
  const rounds = view.messages.filter((m) => m.role === 'trainee').length
  return (
    <main className="laden">
      <section className="ladekarte" role="status" aria-live="polite">
        <div className="ladekarte__ring">
          <img className="ladekarte__drehen" src={ladeRing} alt="" width={104} height={104} />
          <img className="ladekarte__icon" src={iconSparkles} alt="" width={36} height={36} />
        </div>
        <h1 className="ladekarte__titel">Dein Feedback wird erstellt</h1>
        <p className="ladekarte__text">
          Der Feedback-Coach wertet das Transkript aus und formuliert konkrete Tipps für dein nächstes Gespräch.
        </p>
        <ol className="ladekarte__schritte">
          {/* Figma 18; „Noch etwa 10 Sekunden“ entfällt (W8), weil die Dauer stark schwankt. */}
          <li><span className="haken"><img src={iconCheckWeiss} alt="" width={13} height={13} /></span>Transkript temporär gesichert</li>
          <li><span className="haken"><img src={iconCheckWeiss} alt="" width={13} height={13} /></span>{rounds} {rounds === 1 ? 'Gesprächsrunde' : 'Gesprächsrunden'} übergeben</li>
          <li className="aktiv"><img className="ladekarte__drehen" src={ladeRingKlein} alt="" width={22} height={22} />Kriterien prüfen · Feedback-Coach</li>
        </ol>
        <div className="ladekarte__fortschritt" aria-hidden="true" />
        <p className="ladekarte__dauer">Das kann bis zu 2 Minuten dauern.</p>
      </section>
    </main>
  )
}

export function FeedbackScreen({ t, view, feedback }: { t: Training; view: SessionView; feedback: Feedback }) {
  const options = t.options
  const persona = personaFor(view.scenario_id)
  const scenario = options?.scenarios.find((s) => s.scenario_id === view.scenario_id)
  const title = scenario?.title ?? view.scenario_id
  const modeLabel = options?.training_modes[view.training_mode] ?? view.training_mode
  const presetLabel = options?.difficulty_presets[view.difficulty.preset] ?? view.difficulty.preset
  const criterionLabel = (id: string) => options?.criteria[id] ?? id
  const byId = new Map(view.messages.map((m) => [m.id, m]))
  const shown = feedback.criteria.filter((c) => c.level === 'Gezeigt').length
  const criticalCount = feedback.critical_findings.length
  const duration = t.startedAt && t.endedAt ? formatDuration(t.endedAt - t.startedAt) : null
  const quotedIds = new Set([...feedback.criteria, ...feedback.strengths, ...feedback.improvements, ...feedback.critical_findings]
    .flatMap((x) => x.evidence.map((e) => e.message_id)))

  return (
    <main className="auswertung">
      <header className="auswertung__kopf">
        <img src={logo} alt="Allianz" width={93.5385} height={24} />
        <span className="auswertung__trenner" />
        <div>
          <h1 className="auswertung__titel">Auswertung</h1>
          <p className="auswertung__sub">
            {title}{persona ? ` · ${persona.name}` : ''} · {modeLabel} · Rubrik {feedback.rubric_version}
          </p>
        </div>
        <Button className="auswertung__fortschritt" variant="text" onClick={t.openOverall}>Mein Fortschritt</Button>
      </header>

      <section className="zusammenfassung">
        <div className={criticalCount ? 'zusammenfassung__symbol zusammenfassung__symbol--hinweis' : 'zusammenfassung__symbol'}>
          <img src={criticalCount ? iconInfo : iconCheckBig} alt="" width={34} height={34} />
        </div>
        <div className="zusammenfassung__text">
          <h2>{summaryTitle(feedback.criteria, criticalCount)}</h2>
          <p>{shown} von {feedback.criteria.length} Kriterien gezeigt. Die Einschätzungen beziehen sich nur auf deine Textbeiträge.</p>
          <div className="chips">
            {view.end_reason && <Chip>{END_REASON_TEXT[view.end_reason].title}</Chip>}
            {duration && <Chip>{duration} Min</Chip>}
            <Chip tone="blue">{modeLabel}</Chip>
            <Chip>{presetLabel}</Chip>
          </div>
          {options && (
            <details className="schwierigkeit">
              <summary>Szenarioschwierigkeit · {presetLabel}</summary>
              <ul>
                {Object.entries(options.dimensions).map(([key, label]) => (
                  <li key={key}>{label} · {String(view.difficulty[key as keyof typeof view.difficulty])} von 3</li>
                ))}
              </ul>
            </details>
          )}
        </div>
      </section>

      <CriticalSection feedback={feedback} byId={byId} ruleId={scenario?.critical_rule ?? null}
        rules={options?.critical_rules ?? {}} />

      <div className="auswertung__spalten">
        <section className="karte kriterien" aria-labelledby="kriterien-titel">
          <div className="karte__kopf">
            <h2 id="kriterien-titel">Auswertung je Kriterium</h2>
            <span>mit Originalzitaten</span>
          </div>
          {feedback.criteria.map((c, i) => (
            <CriterionRow key={c.criterion_id} label={criterionLabel(c.criterion_id)} level={c.level}
              rationale={c.rationale} evidence={c.evidence} byId={byId} initiallyOpen={i < 2} />
          ))}
          <div className="kriterium kriterium--statisch">
            <span className="kriterium__label">Stimme, Pausen, Sprechtempo</span>
            <span className="kriterium__stufe kriterium__stufe--grau">nicht bewertbar (nur Text)</span>
          </div>
        </section>

        <section className="karte weiterlernen" aria-labelledby="weiterlernen-titel">
          <h2 id="weiterlernen-titel" className="karte__titel">Weiterlernen</h2>
          {feedback.coaching && (
            <Accordion icon={iconMessage} title="Formulierungshilfe" subtitle={criterionLabel(feedback.coaching.criterion_id)} initiallyOpen>
              <p className="tipp">{feedback.coaching.tip}</p>
              <p className="beispiel">„{feedback.coaching.example}“</p>
            </Accordion>
          )}
          {(feedback.next_practice || feedback.improvements.length > 0) && (
            <Accordion icon={iconTarget} title="Tipps fürs nächste Mal"
              subtitle="Nächster Übungsschritt und Verbesserungen"
              count={feedback.improvements.length + (feedback.next_practice ? 1 : 0)}>
              {feedback.next_practice && <p className="tipp"><strong>Nächster Übungsschritt:</strong> {feedback.next_practice}</p>}
              {feedback.improvements.map((f, i) => (
                <FindingItem key={i} label={criterionLabel(f.criterion_id)} text={f.text} evidence={f.evidence} byId={byId} />
              ))}
            </Accordion>
          )}
          {feedback.strengths.length > 0 && (
            <Accordion icon={iconCheckGreen} title="Stärken" subtitle="Was schon gut geklappt hat" count={feedback.strengths.length}>
              {feedback.strengths.map((f, i) => (
                <FindingItem key={i} label={criterionLabel(f.criterion_id)} text={f.text} evidence={f.evidence} byId={byId} />
              ))}
            </Accordion>
          )}
          <Accordion icon={iconList} title="Gesprächsverlauf" subtitle="Transkript mit markierten Stellen">
            <ol className="transkript">
              {view.messages.map((m) => (
                <li key={m.id} className={quotedIds.has(m.id) ? 'markiert' : undefined}>
                  <span className="transkript__wer">{m.role === 'customer' ? 'Kunde' : 'Du'} · Runde {m.turn}</span>
                  {m.text}
                </li>
              ))}
            </ol>
          </Accordion>
        </section>
      </div>

      <footer className="fusszeile">
        <p><img src={iconShield} alt="" width={14} height={14} />
          Das Gespräch wird nicht gespeichert und spätestens 30 Minuten nach der letzten Aktion gelöscht. Mit „Neue Übung“ sofort.
        </p>
        <Button variant="secondary" onClick={() => void t.newExercise()}>Neue Übung</Button>
        <Button icon={iconRefreshWhite} onClick={() => void t.repeatExercise()}>Erneut üben</Button>
      </footer>
    </main>
  )
}

/** Kritische Befunde separat, mit Beleg und Hinweis auf die Unsicherheit der automatischen Prüfung. */
function CriticalSection({ feedback, byId, ruleId, rules }: {
  feedback: Feedback; byId: Map<string, Message>; ruleId: string | null
  rules: Record<string, { label: string; none_found: string }>
}) {
  if (feedback.critical_findings.length === 0) {
    const text = ruleId && rules[ruleId] ? rules[ruleId].none_found : 'Für diesen Fall ist keine kritische Prüfregel hinterlegt.'
    return <p className="kritisch kritisch--keine"><img src={iconCheckGreen} alt="" width={14} height={14} /> Kritische Befunde: {text}</p>
  }
  return (
    <section className="kritisch" aria-labelledby="kritisch-titel">
      <h2 id="kritisch-titel"><img src={iconInfo} alt="" width={16} height={16} /> Kritische Befunde</h2>
      {feedback.critical_findings.map((f, i) => (
        <FindingItem key={i} label={rules[f.rule_id]?.label ?? f.rule_id} text={f.reason} evidence={f.evidence} byId={byId} />
      ))}
      <p className="kritisch__hinweis">Automatisch erkannt – bitte anhand der Zitate selbst prüfen.</p>
    </section>
  )
}

function CriterionRow({ label, level, rationale, evidence, byId, initiallyOpen }: {
  label: string; level: Level; rationale: string; evidence: Evidence[]; byId: Map<string, Message>; initiallyOpen: boolean
}) {
  const [open, setOpen] = useState(initiallyOpen)
  const style = LEVEL_STYLE[level] ?? { bars: 0, tone: 'grau' as const }
  return (
    <div className="kriterium">
      <button type="button" className="kriterium__kopf" aria-expanded={open} onClick={() => setOpen(!open)}>
        <span className="kriterium__label">{label}</span>
        <span className="balken" aria-hidden>
          {[0, 1, 2, 3, 4].map((i) => <i key={i} className={i < style.bars ? `voll voll--${style.tone}` : ''} />)}
        </span>
        <span className={`kriterium__stufe kriterium__stufe--${style.tone}`}>{level}</span>
        <img src={open ? iconChevronUp : iconChevronDown} alt="" width={16} height={16} />
      </button>
      {open && (
        <div className={`zitatbox zitatbox--${style.tone}`}>
          <p className="zitatbox__begruendung">{rationale}</p>
          <EvidenceList evidence={evidence} byId={byId} />
        </div>
      )}
    </div>
  )
}

function FindingItem({ label, text, evidence, byId }: { label: string; text: string; evidence: Evidence[]; byId: Map<string, Message> }) {
  return (
    <div className="befund">
      <span className="befund__label">{label}</span>
      <p>{text}</p>
      <EvidenceList evidence={evidence} byId={byId} />
    </div>
  )
}

/** Belege: Originalzitat plus Runde und Nachrichten-ID; Coach-Hilfe wird gekennzeichnet. */
function EvidenceList({ evidence, byId }: { evidence: Evidence[]; byId: Map<string, Message> }) {
  if (evidence.length === 0) return null
  return (
    <ul className="belege">
      {evidence.map((e, i) => (
        <li key={i}>
          <q>{e.quote}</q>
          <span className="belege__meta">
            <span className="runde">Runde {byId.get(e.message_id)?.turn ?? '?'}</span>
            <span className="belege__id">{e.message_id}{e.assisted ? ' · mit Coach-Hilfe' : ''}</span>
          </span>
        </li>
      ))}
    </ul>
  )
}

function Accordion({ icon, title, subtitle, count, initiallyOpen = false, children }: {
  icon: string; title: string; subtitle: string; count?: number; initiallyOpen?: boolean; children: ReactNode
}) {
  const [open, setOpen] = useState(initiallyOpen)
  return (
    <div className={`akkordeon${open ? ' akkordeon--offen' : ''}`}>
      <button type="button" className="akkordeon__kopf" aria-expanded={open} onClick={() => setOpen(!open)}>
        <span className="akkordeon__kachel"><img src={icon} alt="" width={18} height={18} /></span>
        <span className="akkordeon__text"><strong>{title}</strong><small>{subtitle}</small></span>
        {count !== undefined && <span className="akkordeon__zahl">{count}</span>}
        <img src={open ? iconChevronUp : iconChevronDown} alt="" width={16} height={16} />
      </button>
      {open && <div className="akkordeon__inhalt">{children}</div>}
    </div>
  )
}
