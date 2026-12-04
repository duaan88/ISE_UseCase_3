// Screen „Szenario wählen“ (Figma 06, 278:4371, Stand 03.12.). Eine Karte je Szenario; die
// Persona-Varianten der Karte kommen aus GET /options (`group`) und erscheinen als „+N Personas“.
// Beim Start wählt useTraining zufällig eine Variante („Bei jedem Start erwartet dich ein neuer Fall“).
// Nicht umgesetzt: Platzhalterkarten „In Entwicklung“ (keine Fälle dahinter).

import { useState } from 'react'
import iconChevron from '../assets/figma/icon-chevron-down.svg'
import iconClock from '../assets/figma/icon-clock.svg'
import { Button } from '../components/ui'
import { personaFor, personaInitials } from '../personas'
import { scenarioGroups } from '../scenarios'
import type { Training } from '../state/useTraining'
import './screens.css'

/** Fallauswahl: eine Karte je Szenario; ein Klick führt ins Briefing. */
export function SelectScreen({ t }: { t: Training }) {
  const options = t.options
  return (
    <main className="inhalt">
      <header className="kopf kopf--zeile">
        <div className="kopf">
          <h1 className="titel">Szenario wählen</h1>
          <p className="untertitel">Bei jedem Start erwartet dich ein neuer Fall. Weitere Szenarien sind in Entwicklung.</p>
        </div>
        <div className="filterleiste filterleiste--aktionen">
          {/* Gesamtfeedback des Besuchs (Person B) bleibt erreichbar, auch wenn Figma 06 es nicht zeigt. */}
          <Button variant="secondary" onClick={t.openOverall}>Gesamtfeedback</Button>
          {options && <DifficultySelect value={t.selection.preset} labels={options.difficulty_presets} onChange={t.setPreset} />}
        </div>
      </header>

      {!options && !t.error && <p className="hinweis" role="status">Fälle werden geladen …</p>}
      {!options && t.error && (
        <div className="fehlerkarte" role="alert">
          <p><strong>Die Fälle konnten nicht geladen werden.</strong> {t.error.message}</p>
          <Button variant="secondary" onClick={() => void t.retry()}>Erneut versuchen</Button>
        </div>
      )}

      {options && (
        <div className="raster">
          {scenarioGroups(options).map(({ main, variants }) => {
            const persona = personaFor(main.scenario_id)
            const others = variants.filter((v) => v.scenario_id !== main.scenario_id)
            const id = main.scenario_id
            return (
              <button key={id} type="button" className="fallkarte" aria-labelledby={`falltitel-${id}`}
                aria-describedby={`fallinfo-${id}`} onClick={() => t.chooseScenario(id)}>
                <div className="fallkarte__bild" style={{ background: persona?.color ?? '#e1e5ef' }}>
                  {persona?.image ? <img src={persona.image} alt="" /> : persona && (
                    <span className="fallkarte__initialen" aria-hidden="true">{personaInitials(persona)}</span>
                  )}
                  {others.length > 0 && <PersonaStack ids={others.map((v) => v.scenario_id)} />}
                </div>
                <span className="fallkarte__meta">
                  <span id={`fallinfo-${id}`} className="fallkarte__thema">
                    {persona?.topic ?? main.title}
                    {persona?.bereavement && <span className="sr-only">. Inhaltshinweis: Trauerfall</span>}
                    {others.length > 0 && <span className="sr-only">. {variants.length} Personas</span>}
                  </span>
                  {main.minutes && (
                    <span className="fallkarte__dauer">
                      <img src={iconClock} alt="" width={14} height={14} />{main.minutes} Min
                    </span>
                  )}
                </span>
                <span id={`falltitel-${id}`} className="fallkarte__titel">{main.title}</span>
              </button>
            )
          })}
        </div>
      )}
    </main>
  )
}

/**
 * Figma-Komponente „Personas – Szenario“: bis zu drei Kreise der weiteren Personas und „+N Personas“.
 * Die Kreise zeigen Initialen in der Kartenfarbe der jeweiligen Persona (Varianten haben kein Bild).
 */
function PersonaStack({ ids }: { ids: string[] }) {
  return (
    <span className="personas" aria-hidden="true">
      {ids.slice(0, 3).map((id, i) => {
        const persona = personaFor(id)
        return (
          <span key={id} className="personas__kreis" style={{ background: persona?.color ?? '#dce8f8', zIndex: 4 - i }}>
            {persona?.image ? <img src={persona.image} alt="" /> : persona ? personaInitials(persona) : '?'}
          </span>
        )
      })}
      <span className="personas__text">+{ids.length} {ids.length === 1 ? 'Persona' : 'Personas'}</span>
    </span>
  )
}

/** Dropdown „Schwierigkeit“ als Pille (Figma-Komponente DropdownSchwierigkeit). */
function DifficultySelect({ value, labels, onChange }:
  { value: string; labels: Record<string, string>; onChange: (v: string) => void }) {
  const [open, setOpen] = useState(false)
  return (
    <div className="dropdown">
      <button type="button" className="dropdown__knopf" aria-haspopup="listbox" aria-expanded={open}
        onClick={() => setOpen((o) => !o)}>
        <span className="dropdown__label">Schwierigkeit:</span>
        <span className="dropdown__wert">{labels[value] ?? value}</span>
        <img src={iconChevron} alt="" width={14} height={14} />
      </button>
      {open && (
        <ul className="dropdown__liste" role="listbox" aria-label="Schwierigkeit">
          {Object.entries(labels).map(([id, label]) => (
            <li key={id} role="option" aria-selected={id === value}>
              <button type="button" onClick={() => { onChange(id); setOpen(false) }}>{label}</button>
            </li>
          ))}
        </ul>
      )}
    </div>
  )
}
