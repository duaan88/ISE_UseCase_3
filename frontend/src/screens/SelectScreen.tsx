// Screen „Szenario wählen“ (Figma 06, 278:4371). Fälle und Schwierigkeitsstufen kommen aus GET /options.
// Die Karten zeigen die im Web verfügbaren Fälle und die zugeordneten Figma-Metadaten.

import { useState } from 'react'
import iconChevron from '../assets/figma/icon-chevron-down.svg'
import { Button } from '../components/ui'
import { personaFor, personaInitials } from '../personas'
import type { Training } from '../state/useTraining'
import './screens.css'

export function SelectScreen({ t }: { t: Training }) {
  const options = t.options
  return (
    <main className="inhalt">
      <header className="kopf">
        <h1 className="titel">Szenario wählen</h1>
        <p className="untertitel">Wähl ein Thema – jeder Start erzeugt darin ein neues, fiktives Gespräch.</p>
      </header>

      <div className="filterleiste filterleiste--aktionen">
        <Button variant="secondary" onClick={t.openOverall}>Gesamtfeedback</Button>
        {options && <DifficultySelect value={t.selection.preset} labels={options.difficulty_presets} onChange={t.setPreset} />}
      </div>

      {!options && !t.error && <p className="hinweis" role="status">Fälle werden geladen …</p>}
      {!options && t.error && (
        <div className="fehlerkarte" role="alert">
          <p><strong>Die Fälle konnten nicht geladen werden.</strong> {t.error.message}</p>
          <Button variant="secondary" onClick={() => void t.retry()}>Erneut versuchen</Button>
        </div>
      )}

      {options && (
        <div className="raster">
          {options.scenarios.map((s) => {
            const persona = personaFor(s.scenario_id)
            return (
              <button key={s.scenario_id} type="button" className="fallkarte"
                aria-labelledby={`falltitel-${s.scenario_id}`}
                aria-describedby={persona ? `fallpersona-${s.scenario_id} fallinfo-${s.scenario_id}` : undefined}
                onClick={() => t.chooseScenario(s.scenario_id)}>
                <div className="fallkarte__bild" style={{ background: persona?.color ?? '#e1e5ef' }}>
                  {persona?.image ? <img src={persona.image} alt="" /> : persona && (
                    <span className="fallkarte__initialen" aria-hidden="true">{personaInitials(persona)}</span>
                  )}
                  {persona && (
                    <div className="fallkarte__bildhinweise">
                      {persona.bereavement && <span className="fallkarte__hinweis">Inhaltshinweis: Trauerfall</span>}
                      <span id={`fallpersona-${s.scenario_id}`} className="fallkarte__hinweis fallkarte__persona">
                        {persona.name}
                      </span>
                    </div>
                  )}
                </div>
                {persona && <span id={`fallinfo-${s.scenario_id}`} className="fallkarte__thema">
                  {persona.topic}{persona.bereavement && <span className="sr-only">. Inhaltshinweis: Trauerfall</span>}
                </span>}
                <span id={`falltitel-${s.scenario_id}`} className="fallkarte__titel">{s.title}</span>
              </button>
            )
          })}
        </div>
      )}
    </main>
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
