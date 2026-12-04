// Auswertung (Figma 19/19c, 278:2725, Stand 03.12.) und Ladekarte „Feedback wird erstellt“ (Figma 18, 278:2953).
// Zeigt den Bericht des Bewertungs-Agenten unverändert: Stufen, Begründungen, Belege (Runde + Zitat),
// kritische Befunde, Stärken, Verbesserungen, nächster Übungsschritt und Coach-Tipp. Neu nach Figma:
// Ergebniskarte mit Medaille, Kriterien-Chips (✓/✗ aus den Stufen), „Stimmung der Kundin“ aus
// `mood_history`, „Im Gespräch ansehen“ je Zitat und die Fußzeile „Zum Dashboard / Neue Variante / Erneut üben“.
// Nicht umgesetzt (Gruppe C): Lernvideo, „Ab hier neu üben“. Personalisierte Anrede entfällt (W11).

import { useEffect, useRef, useState, type ReactNode } from 'react'
import iconChart from '../assets/figma/icon-chart.svg'
import iconCheckChip from '../assets/figma/icon-check-chip.svg'
import iconChevronRight12 from '../assets/figma/icon-chevron-right-12.svg'
import iconChevronRight14 from '../assets/figma/icon-chevron-right-14.svg'
import iconRefresh from '../assets/figma/icon-refresh-blau.svg'
import iconPlayBlue from '../assets/figma/icon-play-blue.svg'
import iconShuffle from '../assets/figma/icon-shuffle.svg'
import iconXChip from '../assets/figma/icon-x-chip.svg'
import medailleBronze from '../assets/figma/medaille-bronze.svg'
import medailleGold from '../assets/figma/medaille-gold.svg'
import medaille from '../assets/figma/medaille.svg'
import iconCheckGreen from '../assets/figma/icon-check-green.svg'
import iconCheckWeiss from '../assets/figma/icon-check-weiss-13.svg'
import iconChevronDown from '../assets/figma/icon-chevron-down-grey.svg'
import iconChevronUp from '../assets/figma/icon-chevron-up-grey.svg'
import iconInfo from '../assets/figma/icon-info.svg'
import iconList from '../assets/figma/icon-list.svg'
import iconMessage from '../assets/figma/icon-message.svg'
import iconShield from '../assets/figma/icon-shield.svg'
import iconSparkles from '../assets/figma/icon-sparkles.svg'
import iconTarget from '../assets/figma/icon-target.svg'
import kreisOffen from '../assets/figma/kreis-offen.svg'
import ladeRingKlein from '../assets/figma/lade-ring-klein.svg'
import ladeRing from '../assets/figma/lade-ring.svg'
import logo from '../assets/figma/logo-allianz.svg'
import type { Evidence, Feedback, Level, Message, SessionView } from '../api/types'
import { Button } from '../components/ui'
import { LEARNING_VIDEOS } from '../practice'
import { personaFor, personaImage, personaInitials, type Persona } from '../personas'
import { groupOf } from '../scenarios'
import { moodTone } from './mood'
import type { Training } from '../state/useTraining'
import { END_REASON_TEXT, formatDuration } from '../format'
import { medalTier, summaryTitle, type MedalTier } from './summaryTitle'
import './feedback.css'

/**
 * Medaillen je Stufe (Entscheidung 04.12.). Silber ist die Figma-Medaille (19, 531:620) unverändert;
 * Gold und Bronze sind daraus nur umgefärbt (Verläufe der Münze und Sternrand), Band und Form gleich.
 */
const MEDALS: Record<MedalTier, { src: string; label: string }> = {
  gold: { src: medailleGold, label: 'Gold-Medaille' },
  silber: { src: medaille, label: 'Silber-Medaille' },
  bronze: { src: medailleBronze, label: 'Bronze-Medaille' },
}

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
          <li className="offen"><img src={kreisOffen} alt="" width={22} height={22} />Formulierungstipps erstellen · Feedback-Coach</li>
        </ol>
        <div className="ladekarte__fortschritt" aria-hidden="true" />
        <p className="ladekarte__dauer">Bei einem Neuversuch kann es länger dauern.</p>
      </section>
    </main>
  )
}

/** Auswertung eines abgeschlossenen Gesprächs; zeigt nur, was der geprüfte Bericht enthält. */
export function FeedbackScreen({ t, view, feedback }: { t: Training; view: SessionView; feedback: Feedback }) {
  const options = t.options
  const persona = personaFor(view.scenario_id)
  const scenarioId = t.sessionVariant?.template_id ?? view.scenario_id
  const scenario = options?.scenarios.find((s) => s.scenario_id === scenarioId)
  const group = groupOf(options, scenarioId)
  const title = group?.main.title ?? scenario?.title ?? scenarioId
  const canChooseVariant = (group?.main ?? scenario)?.supports_variants || (group?.variants.length ?? 0) > 1
  const preparingVariant = t.busy === 'variant'
  const modeLabel = options?.training_modes[view.training_mode] ?? view.training_mode
  const presetLabel = options?.difficulty_presets[view.difficulty.preset] ?? view.difficulty.preset
  const criterionLabel = (id: string) => options?.criteria[id] ?? id
  // Kriterien in der Reihenfolge der Rubrik (Figma 19: Gesprächsabschluss, Empathie, …), nicht der Modellausgabe.
  const order = Object.keys(options?.criteria ?? {})
  const rank = (id: string) => (order.includes(id) ? order.indexOf(id) : order.length)
  const sortedCriteria = [...feedback.criteria].sort((a, b) => rank(a.criterion_id) - rank(b.criterion_id))
  // Lernvideo zum Kriterium der Formulierungshilfe, sonst zum ersten Kriterium mit Übungsbedarf.
  const videoCriterion = feedback.coaching?.criterion_id
    ?? sortedCriteria.find((c) => c.level === 'Übungsbedarf' || c.level === 'Teilweise gezeigt')?.criterion_id
  const video = videoCriterion ? LEARNING_VIDEOS[videoCriterion] : undefined
  const byId = new Map(view.messages.map((m) => [m.id, m]))
  const criticalCount = feedback.critical_findings.length
  const duration = t.startedAt && t.endedAt ? formatDuration(t.endedAt - t.startedAt) : null
  const endedAt = t.endedAt ? new Date(t.endedAt).toLocaleTimeString('de-DE', { hour: '2-digit', minute: '2-digit' }) : null
  const quotedIds = new Set([...feedback.criteria, ...feedback.strengths, ...feedback.improvements, ...feedback.critical_findings]
    .flatMap((x) => x.evidence.map((e) => e.message_id)))
  // „Im Gespräch ansehen“ (Figma 19): öffnet den Gesprächsverlauf an der zitierten Stelle.
  const [focusId, setFocusId] = useState<string | null>(null)
  const [transcriptOpen, setTranscriptOpen] = useState(false)
  const showInTranscript = (messageId: string) => { setFocusId(messageId); setTranscriptOpen(true) }
  // Kriterien-Chip in der Ergebniskarte klappt die passende Zeile auf.
  const [openCriterion, setOpenCriterion] = useState<string | null>(feedback.criteria[0]?.criterion_id ?? null)
  const meta = [duration && `${duration} Min`, persona?.name, presetLabel, endedAt && `heute, ${endedAt}`].filter(Boolean).join(' · ')
  const result = view.end_reason ? END_REASON_TEXT[view.end_reason].title : null
  // Medaille aus den Stufen des Bewertungs-Agenten; null bei kritischem Befund oder ohne Bewertung.
  const tier = medalTier(feedback.criteria, criticalCount)
  const medal = tier ? MEDALS[tier] : null

  return (
    <main className="auswertung">
      <header className="auswertung__kopf">
        <img src={logo} alt="Allianz" width={93.5385} height={24} />
        <span className="auswertung__trenner" />
        <h1 className="auswertung__titel">
          {title}<span className="auswertung__modus">{modeLabel}</span>
          <span className="sr-only">Auswertung</span>
        </h1>
        <Button className="auswertung__fortschritt" variant="text" icon={iconChart} disabled={preparingVariant}
          onClick={t.openOverall}>Mein Fortschritt</Button>
      </header>

      <section className="zusammenfassung">
        {/* Figma 19: Medaille in Gold/Silber/Bronze je Leistung; bei kritischen Befunden stattdessen der
            Hinweis (Leitplanke: separat zeigen). Ohne bewertbares Kriterium bleibt die Stelle leer. */}
        {criticalCount
          ? <div className="zusammenfassung__symbol zusammenfassung__symbol--hinweis"><img src={iconInfo} alt="" width={34} height={34} /></div>
          : medal && <img className="zusammenfassung__medaille" src={medal.src} alt={medal.label} width={112} height={138.5} />}
        <div className="zusammenfassung__text">
          <h2>{summaryTitle(feedback.criteria, criticalCount)}</h2>
          <div className="zusammenfassung__zeile">
            <strong>Dein Feedback</strong>
            {tier && medal && <span className={`medaille-name medaille-name--${tier}`}>{medal.label}</span>}
            {result && <span className={`ergebnis ergebnis--${view.end_reason}`}>{result}</span>}
            {meta && <span className="zusammenfassung__meta">{meta}</span>}
          </div>
          <div className="ergebnis-check">
            {feedback.criteria.filter((c) => c.level !== 'Keine Gelegenheit').map((c) => {
              const ok = c.level === 'Gezeigt'
              return (
                <button key={c.criterion_id} type="button" className={`check-chip${ok ? ' check-chip--ok' : ''}`}
                  onClick={() => setOpenCriterion(c.criterion_id)} title={c.level}>
                  <img src={ok ? iconCheckChip : iconXChip} alt="" width={ok ? 13 : 12} height={ok ? 13 : 12} />
                  {criterionLabel(c.criterion_id)}
                  {!ok && <img src={iconChevronRight12} alt="" width={12} height={12} />}
                </button>
              )
            })}
          </div>
          <p className="zusammenfassung__hinweis">Die Einschätzungen beziehen sich nur auf deine Textbeiträge.</p>
        </div>
        {(view.mood_history?.length ?? 0) > 0 && (
          <>
            <span className="zusammenfassung__linie" />
            <MoodTimeline history={view.mood_history ?? []} persona={persona} />
          </>
        )}
      </section>

      <CriticalSection feedback={feedback} byId={byId} ruleId={scenario?.critical_rule ?? null}
        rules={options?.critical_rules ?? {}} onShow={showInTranscript} />

      <div className="auswertung__spalten">
        <section className="karte kriterien" aria-labelledby="kriterien-titel">
          <div className="karte__kopf">
            <h2 id="kriterien-titel">Auswertung je Kriterium</h2>
            <span>mit Originalzitaten</span>
          </div>
          {sortedCriteria.map((c) => (
            <CriterionRow key={c.criterion_id} label={criterionLabel(c.criterion_id)} level={c.level}
              rationale={c.rationale} evidence={c.evidence} byId={byId}
              open={openCriterion === c.criterion_id}
              onToggle={() => setOpenCriterion(openCriterion === c.criterion_id ? null : c.criterion_id)}
              onShow={showInTranscript} />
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
                <FindingItem key={i} label={criterionLabel(f.criterion_id)} text={f.text} evidence={f.evidence} byId={byId} onShow={showInTranscript} />
              ))}
            </Accordion>
          )}
          {feedback.strengths.length > 0 && (
            <Accordion icon={iconCheckGreen} title="Stärken" subtitle="Was schon gut geklappt hat" count={feedback.strengths.length}>
              {feedback.strengths.map((f, i) => (
                <FindingItem key={i} label={criterionLabel(f.criterion_id)} text={f.text} evidence={f.evidence} byId={byId} onShow={showInTranscript} />
              ))}
            </Accordion>
          )}
          {/* Figma 19 „Passendes Lernvideo“: nur Platzhalter, Lernvideos sind nicht Teil des Prototyps. */}
          {video && (
            <Accordion icon={iconPlayBlue} title="Passendes Lernvideo" subtitle={`${video.title} · ${video.minutes} Min`}>
              <div className="lernvideo" aria-label={`Lernvideo ${video.title} (Platzhalter)`}>
                <span className="lernvideo__play"><img src={iconPlayBlue} alt="" width={20} height={20} /></span>
                <p>Lernvideos folgen in einer späteren Version.</p>
              </div>
            </Accordion>
          )}
          <Accordion icon={iconList} title="Gesprächsverlauf" subtitle="Transkript mit markierten Stellen"
            open={transcriptOpen} onToggle={() => setTranscriptOpen(!transcriptOpen)}>
            <Transcript messages={view.messages} quotedIds={quotedIds} focusId={focusId} />
          </Accordion>
        </section>
      </div>

      <footer className="fusszeile">
        <p><img src={iconShield} alt="" width={14} height={14} />
          Das Transkript wird gelöscht, sobald du dieses Feedback schließt – spätestens 30 Minuten nach der letzten Aktion.
        </p>
        {t.error?.operation === 'variant' && <p role="alert">Die Variante konnte nicht vorbereitet werden. {t.error.message}</p>}
        <Button variant="text" disabled={preparingVariant} onClick={() => void t.closeToStart()}>Zum Dashboard</Button>
        {canChooseVariant
          ? <Button variant="secondary" icon={iconShuffle} disabled={preparingVariant}
              onClick={() => void t.newVariant()}>{preparingVariant ? 'Variante wird vorbereitet …' : 'Neue Variante'}</Button>
          : <Button variant="secondary" onClick={() => void t.newExercise()}>Neue Übung</Button>}
        <Button variant="secondary" icon={iconRefresh} disabled={preparingVariant} onClick={() => void t.repeatExercise()}>Erneut üben</Button>
      </footer>
    </main>
  )
}

/**
 * Figma 19 „Stimmung der Kundin“: Stimmungswechsel je Runde aus `mood_history`, höchstens vier Stationen
 * (erste, letzte und dazwischen die stärksten Wechsel). „Wende“ markiert die erste Runde, in der sich die
 * Stimmung nach dem Tiefpunkt bessert.
 */
function MoodTimeline({ history, persona }: { history: { turn: number; mood: string }[]; persona: Persona | null }) {
  // Nur Wechsel behalten (gleiche Stimmung hintereinander zusammenfassen).
  const changes = history.filter((h, i) => i === 0 || h.mood !== history[i - 1].mood)
  const stations = changes.length <= 4 ? changes : [changes[0], ...changes.slice(1, -1).slice(-2), changes[changes.length - 1]]
  const severity = (mood: string) => ({ rot: 4, orange: 3, grau: 2, blau: 1, gruen: 0 })[moodTone(mood)]
  const peak = history.reduce((worst, h) => (severity(h.mood) > severity(worst.mood) ? h : worst), history[0])
  const turning = history.find((h) => h.turn > peak.turn && severity(h.mood) < severity(peak.mood))
  const title = persona ? (persona.rolle === 'Kunde' ? 'Stimmung des Kunden' : 'Stimmung der Kundin') : 'Stimmungsverlauf'
  return (
    <div className="stimmungsverlauf">
      <p className="stimmungsverlauf__titel">{title}</p>
      <ol>
        {stations.map((h, i) => {
          const showTurn = turning && i > 0 && stations[i - 1].turn < turning.turn && h.turn >= turning.turn
          const image = personaImage(persona, h.mood)
          return (
            <li key={h.turn} className="stimmungsverlauf__station">
              {i > 0 && (showTurn
                ? <span className="wende"><strong>Wende</strong>Runde {turning.turn}</span>
                : <img src={iconChevronRight14} alt="" width={14} height={14} />)}
              <span className="stimmungsverlauf__punkt">
                <span className={`stimmungsverlauf__foto stimmungsverlauf__foto--${moodTone(h.mood)}`}
                  style={{ background: persona?.color }}>
                  {image ? <img src={image} alt="" /> : persona && personaInitials(persona)}
                </span>
                <strong>{h.mood}</strong>
                <small>Runde {h.turn}</small>
              </span>
            </li>
          )
        })}
      </ol>
    </div>
  )
}

/** Gesprächsverlauf mit markierten Zitaten; springt zur Nachricht aus „Im Gespräch ansehen“. */
function Transcript({ messages, quotedIds, focusId }: { messages: Message[]; quotedIds: Set<string>; focusId: string | null }) {
  const focused = useRef<HTMLLIElement>(null)
  useEffect(() => { focused.current?.scrollIntoView?.({ block: 'center', behavior: 'smooth' }) }, [focusId])
  return (
    <ol className="transkript">
      {messages.map((m) => (
        <li key={m.id} ref={m.id === focusId ? focused : undefined}
          className={[quotedIds.has(m.id) && 'markiert', m.id === focusId && 'fokus'].filter(Boolean).join(' ') || undefined}>
          <span className="transkript__wer">{m.role === 'customer' ? 'Kunde' : 'Du'} · Runde {m.turn}</span>
          {m.text}
        </li>
      ))}
    </ol>
  )
}

/** Kritische Befunde separat, mit Beleg und Hinweis auf die Unsicherheit der automatischen Prüfung. */
function CriticalSection({ feedback, byId, ruleId, rules, onShow }: {
  feedback: Feedback; byId: Map<string, Message>; ruleId: string | null
  rules: Record<string, { label: string; none_found: string }>; onShow: (id: string) => void
}) {
  if (feedback.critical_findings.length === 0) {
    const text = ruleId && rules[ruleId] ? rules[ruleId].none_found : 'Für diesen Fall ist keine kritische Prüfregel hinterlegt.'
    return <p className="kritisch kritisch--keine"><img src={iconCheckGreen} alt="" width={14} height={14} /> Kritische Befunde: {text}</p>
  }
  return (
    <section className="kritisch" aria-labelledby="kritisch-titel">
      <h2 id="kritisch-titel"><img src={iconInfo} alt="" width={16} height={16} /> Kritische Befunde</h2>
      {feedback.critical_findings.map((f, i) => (
        <FindingItem key={i} label={rules[f.rule_id]?.label ?? f.rule_id} text={f.reason} evidence={f.evidence} byId={byId} onShow={onShow} />
      ))}
      <p className="kritisch__hinweis">Automatisch erkannt – bitte anhand der Zitate selbst prüfen.</p>
    </section>
  )
}

function CriterionRow({ label, level, rationale, evidence, byId, open, onToggle, onShow }: {
  label: string; level: Level; rationale: string; evidence: Evidence[]; byId: Map<string, Message>
  open: boolean; onToggle: () => void; onShow: (id: string) => void
}) {
  const style = LEVEL_STYLE[level] ?? { bars: 0, tone: 'grau' as const }
  return (
    <div className="kriterium">
      <button type="button" className="kriterium__kopf" aria-expanded={open} onClick={onToggle}>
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
          <EvidenceList evidence={evidence} byId={byId} onShow={onShow} />
        </div>
      )}
    </div>
  )
}

function FindingItem({ label, text, evidence, byId, onShow }: {
  label: string; text: string; evidence: Evidence[]; byId: Map<string, Message>; onShow: (id: string) => void
}) {
  return (
    <div className="befund">
      <span className="befund__label">{label}</span>
      <p>{text}</p>
      <EvidenceList evidence={evidence} byId={byId} onShow={onShow} />
    </div>
  )
}

/** Belege: Originalzitat plus Runde und Nachrichten-ID; Coach-Hilfe wird gekennzeichnet. */
function EvidenceList({ evidence, byId, onShow }: { evidence: Evidence[]; byId: Map<string, Message>; onShow: (id: string) => void }) {
  if (evidence.length === 0) return null
  return (
    <ul className="belege">
      {evidence.map((e, i) => (
        <li key={i}>
          <q>{e.quote}</q>
          <span className="belege__meta">
            <span className="runde">Runde {byId.get(e.message_id)?.turn ?? '?'}</span>
            <span className="belege__id">{e.message_id}{e.assisted ? ' · mit Coach-Hilfe' : ''}</span>
            {byId.has(e.message_id) && (
              <button type="button" className="belege__ansehen" onClick={() => onShow(e.message_id)}>
                <img src={iconList} alt="" width={14} height={14} />Im Gespräch ansehen
              </button>
            )}
          </span>
        </li>
      ))}
    </ul>
  )
}

function Accordion({ icon, title, subtitle, count, initiallyOpen = false, open: controlled, onToggle, children }: {
  icon: string; title: string; subtitle: string; count?: number; initiallyOpen?: boolean
  /** Optional von außen gesteuert (Gesprächsverlauf für „Im Gespräch ansehen“). */
  open?: boolean; onToggle?: () => void; children: ReactNode
}) {
  const [own, setOwn] = useState(initiallyOpen)
  const open = controlled ?? own
  const setOpen = (next: boolean) => (onToggle ? onToggle() : setOwn(next))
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
