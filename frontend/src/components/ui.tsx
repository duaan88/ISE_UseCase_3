// Basiskomponenten nach Figma v6: Hintergrund, schmale Navigation, Buttons, Chips, Glas-Panel, Dialog.
// Nur Darstellung; keine Komponente ruft die API auf.

import { useEffect, useRef, type ButtonHTMLAttributes, type ReactNode } from 'react'
import hintergrund from '../assets/figma/hintergrund-verlauf.svg'
import iconGrid from '../assets/figma/icon-grid.svg'
import iconHome from '../assets/figma/icon-home.svg'
import logo from '../assets/figma/logo-allianz.svg'
import './ui.css'

/** Vollflächiger Verlauf mit Farbflecken (Figma „Hintergrund/Verlauf“). */
export function Background() {
  return <img className="hintergrund" src={hintergrund} alt="" aria-hidden />
}

/**
 * Schmale Navigation mit „Start“ und „Szenarien“. Figma zeigt zusätzlich „Lernen“ und ein
 * Nutzerkürzel; diese Ziele gibt es im anonymen Modus nicht (W11, Gruppe C).
 */
export function NavRail({ active, onStart, onScenarios }:
  { active: 'start' | 'szenarien'; onStart: () => void; onScenarios: () => void }) {
  const entry = (key: 'start' | 'szenarien', icon: string, label: string, onClick: () => void) => (
    <button type="button" className={`nav__eintrag${active === key ? ' nav__eintrag--aktiv' : ''}`} onClick={onClick}
      aria-current={active === key ? 'page' : undefined}>
      <img src={icon} alt="" width={22} height={22} />
      <span>{label}</span>
    </button>
  )
  return (
    <nav className="nav" aria-label="Hauptnavigation">
      <img className="nav__logo" src={logo} alt="Allianz" width={61.735} height={15.84} />
      <div className="nav__abstand" />
      {entry('start', iconHome, 'Start', onStart)}
      {entry('szenarien', iconGrid, 'Szenarien', onScenarios)}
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

export function Chip({ children, tone = 'neutral' }: { children: ReactNode; tone?: 'neutral' | 'blue' }) {
  return <span className={`chip chip--${tone}`}>{children}</span>
}

export function Panel({ children, className = '', as: Tag = 'section', ...rest }:
  { children: ReactNode; className?: string; as?: 'section' | 'div' | 'aside'; 'aria-label'?: string }) {
  return <Tag className={`panel ${className}`} {...rest}>{children}</Tag>
}

/** Modaler Dialog auf Basis von <dialog>; Escape ruft `onClose`, falls vorhanden. */
export function Dialog({ open, title, children, actions, onClose, image, icon }: {
  open: boolean; title: string; children?: ReactNode; actions: ReactNode; onClose?: () => void
  /** Illustration 150 px (Figma 15) */
  image?: string
  /** Icon 28 px in roter Kachel 64 px (Figma 17/17c) */
  icon?: string
}) {
  const ref = useRef<HTMLDialogElement>(null)
  useEffect(() => {
    const el = ref.current
    if (!el) return
    // jsdom kennt showModal nicht; dort reicht das open-Attribut.
    if (open && !el.open) { if (el.showModal) el.showModal(); else el.setAttribute('open', '') }
    if (!open && el.open) { if (el.close) el.close(); else el.removeAttribute('open') }
  }, [open])
  return (
    <dialog ref={ref} className="dialog" aria-labelledby="dialog-titel"
      onCancel={(e) => { e.preventDefault(); onClose?.() }}>
      {image && <img className="dialog__bild" src={image} alt="" width={150} height={150} />}
      {icon && <span className="dialog__icon"><img src={icon} alt="" width={28} height={28} /></span>}
      <h2 id="dialog-titel" className="dialog__titel">{title}</h2>
      {children && <div className="dialog__text">{children}</div>}
      <div className="dialog__aktionen">{actions}</div>
    </dialog>
  )
}
