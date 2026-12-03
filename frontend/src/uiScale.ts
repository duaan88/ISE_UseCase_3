// Bildschirmfüllende Darstellung: Die Oberfläche ist in Figma für 1440 × 900 gestaltet. Wir skalieren
// sie proportional (CSS `zoom` auf #root) mit dem kleineren der beiden Verhältnisse Breite/1440 und
// Höhe/900. Übrig bleibender Platz (anderes Seitenverhältnis) wird vom flüssigen Layout gefüllt.
// Reine Darstellung, keine Fachlogik.

/** Bezugsgröße der Figma-Frames (v6). */
export const DESIGN_WIDTH = 1440
export const DESIGN_HEIGHT = 900
/** Grenzen, damit Text auf kleinen Fenstern lesbar und auf großen nicht riesig wird. */
const MIN_SCALE = 0.75
const MAX_SCALE = 2

/** Skalierungsfaktor für die Fenstergröße, begrenzt auf MIN_SCALE bis MAX_SCALE. */
export function uiScaleFor(width: number, height: number): number {
  const scale = Math.min(width / DESIGN_WIDTH, height / DESIGN_HEIGHT)
  return Math.min(MAX_SCALE, Math.max(MIN_SCALE, scale))
}

/** Setzt `--ui-scale` am Dokument und hält ihn bei Größenänderungen aktuell. */
export function installUiScale(win: Window = window): () => void {
  const apply = () => {
    const scale = uiScaleFor(win.innerWidth, win.innerHeight)
    win.document.documentElement.style.setProperty('--ui-scale', scale.toFixed(4))
  }
  apply()
  win.addEventListener('resize', apply)
  return () => win.removeEventListener('resize', apply)
}
