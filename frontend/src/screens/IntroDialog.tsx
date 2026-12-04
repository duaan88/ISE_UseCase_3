// Einführung beim ersten Aufruf (Figma 02 „Willkommen“ 385:3042 und 03 „Üben ohne Risiko“ 385:3346),
// als Fenster über der Startseite (Entscheidung 04.12.). Nicht umgesetzt: 01 Login (anonymer
// Direktstart ist MUST) und 04 „Dein Trainingsprofil“ (Fokus/Erfahrung hätten im Kern keine Wirkung),
// daher zeigt die Fortschrittsanzeige zwei statt drei Punkte.
// „Ja, Trainingsprofil anlegen“ ist dieselbe Einwilligung wie auf „Profil & Einstellungen“;
// „Vorerst ohne“ speichert nichts. Dass die Einführung gesehen wurde, merkt sich nur dieser Tab
// (sessionStorage), damit im anonymen Modus nichts dauerhaft gespeichert wird.

import { useState } from 'react'
import einfuehrungKreis from '../assets/figma/einfuehrung-kreis.svg'
import einfuehrungLaptop from '../assets/figma/einfuehrung-laptop.png'
import einfuehrungSchild from '../assets/figma/einfuehrung-schild.png'
import iconArrowWeiss from '../assets/figma/icon-arrow-weiss.svg'
import iconCheckBlau from '../assets/figma/icon-check-blau-11.svg'
import iconChevronLeft from '../assets/figma/icon-chevron-left-16.svg'
import iconLock from '../assets/figma/icon-lock.svg'
import { Button, Dialog } from '../components/ui'
import './screens.css'

/** Schlüssel im sessionStorage: Einführung in diesem Tab bereits gesehen. */
export const INTRO_SEEN_KEY = 'ise-intro-seen'

/** Stichpunkte aus Figma 02 (Wortlaut unverändert). */
const POINTS = [
  'Realistische, aber erfundene Fälle aus der Lebensversicherung',
  'Der KI-Agent reagiert auf deine Gesprächsführung',
  'Nach jedem Gespräch persönliches Feedback',
]

/** Liest, ob die Einführung in diesem Tab schon gezeigt wurde (ohne Speicher: noch nicht). */
function seenInThisTab(): boolean {
  try { return sessionStorage.getItem(INTRO_SEEN_KEY) === '1' } catch { return false }
}

/** Merkt sich das Schließen für diesen Tab; schlägt das fehl, erscheint sie beim nächsten Laden erneut. */
function markSeen() {
  try { sessionStorage.setItem(INTRO_SEEN_KEY, '1') } catch { /* kein sessionStorage: nur Hinweis erneut */ }
}

/**
 * Einführungsfenster mit zwei Schritten. Ist das Trainingsprofil schon angelegt, entfällt Schritt 2
 * und Schritt 1 schließt mit „Los geht's“ (Wortlaut wie Figma 04).
 */
export function IntroDialog({ profileActive, onCreateProfile }: {
  profileActive: boolean
  /** Einwilligung ins Trainingsprofil (useLearningProfile.enable). */
  onCreateProfile: () => void
}) {
  const [open, setOpen] = useState(() => !seenInThisTab())
  const [step, setStep] = useState<1 | 2>(1)
  // Bei bereits angelegtem Profil gibt es nur einen Schritt.
  const steps = profileActive ? 1 : 2

  const close = () => { markSeen(); setOpen(false) }
  const createProfile = () => { onCreateProfile(); close() }

  const welcome = step === 1
  // Illustration je Schritt: Laptop (02) bzw. Schild mit Schloss (03).
  const illustration = (
    <div className="einfuehrung__bild" aria-hidden>
      <img className="einfuehrung__kreis" src={einfuehrungKreis} alt="" width={300} height={300} />
      <div className="einfuehrung__person">
        <img src={welcome ? einfuehrungLaptop : einfuehrungSchild} alt="" />
      </div>
    </div>
  )

  // Fuß: links „Zurück“ (nur Schritt 2), Mitte Fortschritt, rechts „Weiter“ (nur Schritt 1).
  const footer = (
    <div className="einfuehrung__fuss">
      <div className="einfuehrung__fuss-seite">
        {!welcome && (
          <button type="button" className="einfuehrung__zurueck" onClick={() => setStep(1)}>
            <img src={iconChevronLeft} alt="" width={16} height={16} />
            Zurück
          </button>
        )}
      </div>
      {steps > 1 && (
        <div className="einfuehrung__fortschritt" aria-label={`Schritt ${step} von ${steps}`} role="img">
          {[1, 2].map((n) => <span key={n} className={n === step ? 'aktiv' : undefined} />)}
        </div>
      )}
      <div className="einfuehrung__fuss-seite einfuehrung__fuss-seite--rechts">
        {welcome && (steps > 1
          ? <Button onClick={() => setStep(2)}>Weiter</Button>
          : <Button onClick={close}>Los geht's</Button>)}
      </div>
    </div>
  )

  return (
    <Dialog open={open} className="einfuehrung" onClose={close} leading={illustration} actions={footer}
      title={welcome ? 'Willkommen im KI-Gesprächstraining' : 'Üben ohne Risiko'}>
      {welcome ? (
        <>
          <ul className="einfuehrung__punkte">
            {POINTS.map((point) => (
              <li key={point}>
                <span className="einfuehrung__haken"><img src={iconCheckBlau} alt="" width={11} height={11} /></span>
                {point}
              </li>
            ))}
          </ul>
          <p className="einfuehrung__hinweis">Das Feedback ist eine KI-Einschätzung und kann Fehler enthalten.</p>
        </>
      ) : (
        <>
          <p className="einfuehrung__frage">Willst du ein Trainingsprofil anlegen?</p>
          {/* Unterzeile weicht bewusst von Figma ab („Fortschritt und Empfehlungen werden gespeichert“):
              gespeichert werden nur Übungsmodus und Kriterienbewertungen, und nur in diesem Browser. */}
          <button type="button" className="einfuehrung__option einfuehrung__option--ja" onClick={createProfile}>
            <span className="einfuehrung__option-text">
              <strong>Ja, Trainingsprofil anlegen</strong>
              <span>Modus und Bewertungen werden in diesem Browser gespeichert</span>
            </span>
            <span className="einfuehrung__pfeil"><img src={iconArrowWeiss} alt="" width={18} height={18} /></span>
          </button>
          <button type="button" className="einfuehrung__option" onClick={close}>
            <span className="einfuehrung__option-text">
              <strong>Vorerst ohne Trainingsprofil fortfahren</strong>
              <span>Nichts wird gespeichert. Du kannst es jederzeit unter „Mein Profil“ anlegen.</span>
            </span>
            <span className="einfuehrung__pfeil"><img src={iconArrowWeiss} alt="" width={18} height={18} /></span>
          </button>
          <p className="einfuehrung__schutz">
            <img src={iconLock} alt="" width={15} height={15} />
            Deine Einzelergebnisse siehst nur du.
          </p>
        </>
      )}
    </Dialog>
  )
}
