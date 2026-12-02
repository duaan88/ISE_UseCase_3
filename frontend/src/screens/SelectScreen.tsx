// Screen „Szenario wählen“ (Figma 06, 278:4371). Fälle und Schwierigkeitsstufen kommen aus GET /options.
// Nicht umgesetzt (Gruppe C): Sparten-Tag, Dauer, Inhaltshinweis, „+ 5 weitere Personas“.

import { useState } from 'react'
import iconChevron from '../assets/figma/icon-chevron-down.svg'
import { Button } from '../components/ui'
import { personaFor } from '../personas'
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
        <div className="filterleiste__auswertungen">
          <Button variant="secondary" onClick={t.openOverall}>Gesamtfeedback</Button>
          <Button variant="secondary" onClick={t.openProfile}>Lernprofil</Button>
        </div>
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
              <button key={s.scenario_id} type="button" className="fallkarte" onClick={() => t.chooseScenario(s.scenario_id)}>
                <div className="fallkarte__bild" style={{ background: persona?.color ?? '#e1e5ef' }}>
                  {persona && <img src={persona.image} alt="" />}
                </div>
                <span className="fallkarte__titel">{s.title}</span>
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
