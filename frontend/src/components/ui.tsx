// Basiskomponenten nach Figma v6: Hintergrund, schmale Navigation, Buttons, Chips, Glas-Panel, Dialog.
// Nur Darstellung; keine Komponente ruft die API auf.

import { useEffect, useId, useRef, type ButtonHTMLAttributes, type ReactNode } from 'react'
import hintergrund from '../assets/figma/hintergrund-verlauf.svg'
import iconGrid from '../assets/figma/icon-grid.svg'
import iconHome from '../assets/figma/icon-home.svg'
import iconUser from '../assets/figma/icon-user.svg'
import logo from '../assets/figma/logo-allianz.svg'
import './ui.css'

/** Vollflächiger Verlauf mit Farbflecken (Figma „Hintergrund/Verlauf“). */
export function Background() {
  return <img className="hintergrund" src={hintergrund} alt="" aria-hidden />
}

/**
 * Schmale Figma-Navigation: „Start“ (Figma 05, reduziert) und „Szenarien“ oben, unten der runde
 * Profil-Knopf „Mein Profil“ (in Figma das Nutzerkürzel, Ziel 11 „Profil & Einstellungen“).
 * Im anonymen Modus gibt es kein Kürzel, daher ein Personen-Symbol. „Lernen“ fehlt (Gruppe C).
 */
export function NavRail({ page, onStart, onScenarios, onProfile }: {
  page: 'start' | 'scenarios' | 'profile'
  onStart: () => void; onScenarios: () => void; onProfile: () => void
}) {
  const links = [
    { id: 'start', label: 'Start', icon: iconHome, action: onStart },
    { id: 'scenarios', label: 'Szenarien', icon: iconGrid, action: onScenarios },
  ]
  return (
    <nav className="nav" aria-label="Hauptnavigation">
      <img className="nav__logo" src={logo} alt="Allianz" width={61.735} height={15.84} />
      {links.map(({ id, label, icon, action }) => (
        <button key={id} type="button" className={`nav__eintrag${page === id ? ' nav__eintrag--aktiv' : ''}`}
          onClick={action} aria-current={page === id ? 'page' : undefined}>
          <img src={icon} alt="" width={22} height={22} />
          <span>{label}</span>
        </button>
      ))}
      {/* Name „Mein Profil“ wie in der Einführung (Figma 03): „… unter ‚Mein Profil' anlegen“. */}
      <button type="button" className={`nav__profil${page === 'profile' ? ' nav__profil--aktiv' : ''}`}
        onClick={onProfile} aria-label="Mein Profil" title="Mein Profil"
        aria-current={page === 'profile' ? 'page' : undefined}>
        <img src={iconUser} alt="" width={18} height={18} />
      </button>
    </nav>
  )
}

type ButtonVariant = 'primary' | 'secondary' | 'text' | 'danger' | 'danger-soft'

interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: ButtonVariant
  icon?: string
  wide?: boolean
}

/** Button in den Figma-Varianten (primär blau, Glas, Text, Gefahr rot, Gefahr hell). */
export function Button({ variant = 'primary', icon, wide, className = '', children, type = 'button', ...rest }: ButtonProps) {
  return (
    <button type={type} className={`btn btn--${variant}${wide ? ' btn--wide' : ''} ${className}`} {...rest}>
      {icon && <img src={icon} alt="" width={18} height={18} />}
      <span>{children}</span>
    </button>
  )
}

/** Kleines Etikett (z. B. Schwierigkeit, Modus) in neutraler, blauer oder grüner Tonalität. */
export function Chip({ children, tone = 'neutral' }: { children: ReactNode; tone?: 'neutral' | 'blue' | 'green' }) {
  return <span className={`chip chip--${tone}`}>{children}</span>
}

/** Glas-Panel aus Figma v6 als Container für Inhaltsbereiche. */
export function Panel({ children, className = '', as: Tag = 'section', ...rest }:
  { children: ReactNode; className?: string; as?: 'section' | 'div' | 'aside'; 'aria-label'?: string }) {
  return <Tag className={`panel ${className}`} {...rest}>{children}</Tag>
}

/** Modaler Dialog auf Basis von <dialog>; Escape ruft `onClose`, falls vorhanden. */
export function Dialog({ open, title, children, actions, onClose, image, icon, leading, className = '' }: {
  open: boolean; title: string; children?: ReactNode; actions: ReactNode; onClose?: () => void
  /** Zusätzliche Klasse, z. B. für linksbündige Overlays (Figma 08h). */
  className?: string
  leading?: ReactNode
  /** Illustration 150 px (Figma 15) */
  image?: string
  /** Icon 28 px in roter Kachel 64 px (Figma 17/17c) */
  icon?: string
}) {
  const ref = useRef<HTMLDialogElement>(null)
  const titleId = useId()
  useEffect(() => {
    const el = ref.current
    if (!el) return
    // jsdom kennt showModal nicht; dort reicht das open-Attribut.
    if (open && !el.open) { if (el.showModal) el.showModal(); else el.setAttribute('open', '') }
    if (!open && el.open) { if (el.close) el.close(); else el.removeAttribute('open') }
  }, [open])
  return (
    <dialog ref={ref} className={`dialog ${className}`} aria-labelledby={titleId}
      onCancel={(e) => { e.preventDefault(); onClose?.() }}>
      {leading}
      {image && <img className="dialog__bild" src={image} alt="" width={150} height={150} />}
      {icon && <span className="dialog__icon"><img src={icon} alt="" width={28} height={28} /></span>}
      <h2 id={titleId} className="dialog__titel">{title}</h2>
      {children && <div className="dialog__text">{children}</div>}
      <div className="dialog__aktionen">{actions}</div>
    </dialog>
  )
}
