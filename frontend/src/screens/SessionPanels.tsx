// Seitenleisten des Gesprächs nach dem überarbeiteten Figma v6:
// Gesprächsleitfaden (Figma 13/13b, Komponente „Seitenleiste – Leitfaden“), Personenakte (13/13d/14c/14d,
// „Seitenleiste – Personenakte“) und Stimmungs-Chip (Komponente „Stimmung“).
// Alles reine Anzeige- und Übungshilfe: Abhaken, Ergänzen und Bestätigen ändern nur den Zustand dieser
// Oberfläche, nicht die Sitzung und nicht die Bewertung (die bewertet nur die Textbeiträge).

import { useState, type ReactNode } from 'react'
import iconCheckAkte from '../assets/figma/icon-check-akte.svg'
import iconCheckGreen from '../assets/figma/icon-check-green.svg'
import iconCheck from '../assets/figma/icon-check-leitfaden.svg'
import iconChevronLeft from '../assets/figma/icon-chevron-left-16.svg'
import iconList from '../assets/figma/icon-list.svg'
import iconPencil from '../assets/figma/icon-pencil.svg'
import iconUser from '../assets/figma/icon-user.svg'
import type { CaseFile, MeineAllianzOffer } from '../api/types'
import { guideSteps } from '../scenarios'
import { moodTone } from './mood'

/** Klappbare Glas-Seitenleiste (340 px offen, 64 px eingeklappt). */
function SideRail({ side, open, onToggle, label, collapsed, children }: {
  side: 'links' | 'rechts'; open: boolean; onToggle: () => void; label: string
  collapsed: ReactNode; children: ReactNode
}) {
  // Pfeil zeigt in die Richtung, in die die Leiste sich bewegt.
  const pointsLeft = side === 'links' ? open : !open
  const toggle = (
    <button type="button" className="seitenleiste__klappe" onClick={onToggle}
      aria-expanded={open} aria-label={`${label} ${open ? 'einklappen' : 'ausklappen'}`}>
      <img src={iconChevronLeft} alt="" width={16} height={16} className={pointsLeft ? undefined : 'gedreht'} />
    </button>
  )
  return open ? (
    <aside className={`seitenleiste seitenleiste--${side}`} aria-label={label}>
      {children}
      <div className="seitenleiste__klappe-ecke">{toggle}</div>
    </aside>
  ) : (
    <aside className={`seitenleiste seitenleiste--zu seitenleiste--${side}`} aria-label={label}>
      {toggle}
      <span className="seitenleiste__trenner" />
      {collapsed}
    </aside>
  )
}

/**
 * Gesprächsleitfaden im Training (Figma 13). Der Kern erkennt die Schritte nicht; die Servicekraft
 * hakt sie selbst ab (Klick auf einen Schritt = bis hierhin erledigt, erneuter Klick nimmt ihn zurück).
 */
export function GuidePanel({ hasCaseFile }: { hasCaseFile: boolean }) {
  const steps = guideSteps(hasCaseFile)
  const [open, setOpen] = useState(true)
  const [done, setDone] = useState(0)
  const toggleStep = (i: number) => setDone(i < done ? i : i + 1)
  const state = (i: number) => (i < done ? 'erledigt' : i === done ? 'aktuell' : 'offen')
  const marker = (i: number) => (i < done ? <img src={iconCheck} alt="" width={14} height={14} /> : i + 1)
  return (
    <SideRail side="links" open={open} onToggle={() => setOpen(!open)} label="Gesprächsleitfaden"
      collapsed={
        <ol className="punkte">
          {steps.map(([titel], i) => (
            <li key={titel} className={`punkt punkt--${state(i)}`} title={titel}>{marker(i)}</li>
          ))}
        </ol>
      }>
      <h2 className="seitenleiste__titel">Gesprächsleitfaden</h2>
      <ol className="schritte">
        {steps.map(([titel, text], i) => (
          <li key={titel}>
            <button type="button" className={`schritt-zeile schritt-zeile--${state(i)}`} onClick={() => toggleStep(i)}
              aria-pressed={i < done} title={i < done ? 'Als offen markieren' : 'Bis hier als erledigt markieren'}>
              <span className={`punkt punkt--${state(i)}`}>{marker(i)}</span>
              <span className="schritt-zeile__text">
                <strong>{titel}</strong>
                {i === done && <small>{text}</small>}
              </span>
            </button>
          </li>
        ))}
      </ol>
      <p className="seitenleiste__hinweis">Hake die Schritte selbst ab. Bewertet werden nur deine Gesprächsbeiträge.</p>
    </SideRail>
  )
}

/** Übungszustand der Akte: ergänzte Angaben, Bestätigung, angebotenes Postfach. */
interface AkteState {
  opened: boolean
  values: { mobil: string; email: string; anschrift: string }
  editing: keyof AkteState['values'] | null
  confirmed: boolean
  offered: boolean
}

function initialAkte(file: CaseFile): AkteState {
  return {
    opened: false, editing: null, confirmed: false, offered: false,
    values: { mobil: file.kontakt.mobil, email: file.kontakt.email ?? '', anschrift: file.kontakt.anschrift ?? '' },
  }
}

/**
 * Rechte Seitenleiste: im Training Reiter „Personenakte | Verlauf“ (Teamentscheidung 03.12.: der
 * Verlauf bleibt erreichbar, Figma 13 zeigt nur die Akte), in der Simulation nur die Akte (Figma 14).
 */
export function RightPanel({ file, offer, history, initiallyOpen }: {
  file: CaseFile | null; offer: MeineAllianzOffer | null; history: ReactNode | null; initiallyOpen: boolean
}) {
  const [open, setOpen] = useState(initiallyOpen)
  const [tab, setTab] = useState<'akte' | 'verlauf'>('akte')
  const [akte, setAkte] = useState<AkteState | null>(file ? initialAkte(file) : null)
  const checked = akte?.confirmed ?? false
  return (
    <SideRail side="rechts" open={open} onToggle={() => setOpen(!open)} label="Personenakte"
      collapsed={<>
        <button type="button" className="leiste-akte" onClick={() => { setTab('akte'); setOpen(true) }}>
          <span className="leiste-akte__symbol"><img src={iconUser} alt="" width={18} height={18} /></span>
          Akte
        </button>
        {file && <span className={`leiste-akte__status${checked ? ' leiste-akte__status--ok' : ''}`}
          title={checked ? 'Daten bestätigt' : 'Daten noch prüfen'}>{checked ? <img src={iconCheckGreen} alt="" width={12} height={12} /> : '!'}</span>}
        {history && (
          <button type="button" className="leiste-akte" onClick={() => { setTab('verlauf'); setOpen(true) }}>
            <span className="leiste-akte__symbol"><img src={iconList} alt="" width={18} height={18} /></span>
            Verlauf
          </button>
        )}
      </>}>
      {history ? (
        <div className="reiter" role="tablist" aria-label="Seitenleiste">
          <button type="button" role="tab" aria-selected={tab === 'akte'} onClick={() => setTab('akte')}>Personenakte</button>
          <button type="button" role="tab" aria-selected={tab === 'verlauf'} onClick={() => setTab('verlauf')}>Verlauf</button>
        </div>
      ) : null}
      {tab === 'verlauf' && history ? history : (
        <CaseFileView file={file} offer={offer} state={akte} setState={setAkte} />
      )}
    </SideRail>
  )
}

function CaseFileView({ file, offer, state, setState }: {
  file: CaseFile | null; offer: MeineAllianzOffer | null; state: AkteState | null; setState: (s: AkteState) => void
}) {
  if (!file || !state) {
    return <p className="seitenleiste__hinweis">Für diesen Fall gibt es keine Personenakte.</p>
  }
  const k = file.kontakt
  const initials = k.name.split(' ').map((p) => p[0]).join('')
  const head = (
    <div className="akte__kopf">
      <img src={iconUser} alt="" width={18} height={18} />
      <h2 className="seitenleiste__titel">Personenakte</h2>
      {state.opened && (state.confirmed
        ? <span className="pruefstatus pruefstatus--ok"><img src={iconCheckGreen} alt="" width={12} height={12} /> Geprüft</span>
        : <span className="pruefstatus"><span className="pruefstatus__symbol">!</span> Prüfen</span>)}
    </div>
  )
  // Figma 13/14c: eingehender Anruf mit passender Akte, noch nicht geöffnet.
  if (!state.opened) {
    return (
      <div className="akte">
        {head}
        <div className="anruf">
          <p className="anruf__nummer">Anruf von {k.mobil}</p>
          <p className="anruf__text">Passende Kundenakte gefunden:</p>
          <div className="anruf__person">
            <span className="initialen">{initials}</span>
            <span><strong>{k.name}</strong><small>{file.vertrag.nummer}</small></span>
          </div>
          <button type="button" className="btn btn--primary btn--wide" onClick={() => setState({ ...state, opened: true })}>
            <img src={iconList} alt="" width={18} height={18} className="weiss" /><span>Akte öffnen</span>
          </button>
        </div>
      </div>
    )
  }
  const v = state.values
  const missing = !v.mobil.trim() || !v.email.trim() || !v.anschrift.trim()
  const row = (label: string, value: string, key?: keyof AkteState['values']) => {
    const editing = key && (state.editing === key || !value.trim())
    return (
      <div className="akte__zeile">
        <span className="akte__label">{label}</span>
        {editing && key ? (
          <input className="akte__feld" aria-label={label} value={value} placeholder="fehlt – erfragen"
            disabled={state.confirmed}
            onChange={(e) => setState({ ...state, values: { ...v, [key]: e.target.value } })}
            onBlur={() => setState({ ...state, editing: null })} />
        ) : <span className="akte__wert">{value}</span>}
        {key && !state.confirmed && (
          <button type="button" className="akte__stift" aria-label={`${label} bearbeiten`}
            onClick={() => setState({ ...state, editing: key })}>
            <img src={iconPencil} alt="" width={14} height={14} />
          </button>
        )}
      </div>
    )
  }
  return (
    <div className="akte">
      {head}
      <section className="akte__karte" aria-label="Kundendaten">
        <p className="akte__ueber">Kundendaten</p>
        <div className="akte__person">
          <span className="initialen">{initials}</span>
          <strong>{k.name}</strong>
          <span className="akte__chip">{k.rolle}</span>
        </div>
        <div className="akte__daten">
          {row('Geboren', k.geburtsdatum)}
          {row('Mobil', v.mobil, 'mobil')}
          {row('E-Mail', v.email, 'email')}
          {row('Anschrift', v.anschrift, 'anschrift')}
        </div>
        <button type="button" className="akte__bestaetigen" disabled={missing || state.confirmed}
          onClick={() => setState({ ...state, confirmed: true, editing: null })}>
          <img src={iconCheckAkte} alt="" width={13} height={13} />
          {state.confirmed ? 'Daten bestätigt' : 'Daten als aktuell bestätigen'}
        </button>
        {missing && <p className="akte__hinweis">Erst fehlende Angaben ergänzen</p>}
      </section>
      <section className="akte__karte" aria-label="Vertrag">
        <p className="akte__ueber">Vertrag</p>
        <p className="akte__zweispaltig"><strong>{file.vertrag.nummer}</strong><strong>{file.vertrag.summe}</strong></p>
        <small>{file.vertrag.produkt}</small>
        <small>Versicherte Person: {file.vertrag.versicherte_person}</small>
      </section>
      <section className="akte__karte" aria-label="Vorgang">
        <p className="akte__ueber">Vorgang</p>
        <p className="akte__zweispaltig"><strong>{file.vorgang.titel}</strong><span className="akte__chip">{file.vorgang.status}</span></p>
        <small>Eingegangen {file.vorgang.seit}</small>
      </section>
      <section className="akte__karte" aria-label="meineAllianz">
        <p className="akte__ueber">meineAllianz</p>
        <p className="akte__zweispaltig">
          <strong>{file.meine_allianz ? 'Registriert' : 'Nicht registriert'}</strong>
          {!file.meine_allianz && (
            // Angebot je Szenario-Karte („Szenario-Daten“); ohne Angabe vom Backend wie Figma 13 das Postfach.
            <button type="button" className="akte__postfach" disabled={state.offered} title={offer?.benefit}
              onClick={() => setState({ ...state, offered: true })}>
              {`${offer?.label ?? 'Postfach'} ${state.offered ? 'angeboten' : 'anbieten'}`}
            </button>
          )}
        </p>
      </section>
    </div>
  )
}

/** Stimmungs-Chip über dem Avatar (Figma 13: „● Besorgt“). Die Ärgerstufe selbst bleibt verborgen. */
export function MoodChip({ mood }: { mood: string }) {
  return (
    <span className={`stimmung stimmung--${moodTone(mood)}`} aria-label={`Stimmung: ${mood}`}>
      <i aria-hidden="true" />{mood}
    </span>
  )
}
