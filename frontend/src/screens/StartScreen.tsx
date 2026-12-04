// Startseite (Figma 05, 278:4465), reduziert für den anonymen Modus (entschieden 03.12.):
// Begrüßung ohne Namen (W11) und nur die Wege „Training“ und „Simulation“ (Testing). Ein Klick wählt
// den Modus vor und führt zu „Szenario wählen“. Nicht umgesetzt (Gruppe C): Lerneinheiten (Videos),
// Lernpfad, Szenario-Dropdown, Nutzerkürzel – dafür gibt es keine Inhalte bzw. kein Konto.
// Beim ersten Aufruf liegt die Einführung (Figma 02/03, IntroDialog) über der Startseite.

import kreis1 from '../assets/figma/start-kreis-1.svg'
import kreis2 from '../assets/figma/start-kreis-2.svg'
import kreis3 from '../assets/figma/start-kreis-3.svg'
import kreisWeiss from '../assets/figma/start-kreis-weiss.svg'
import person from '../assets/figma/person-claudia-start.png'
import symbolSimulation from '../assets/figma/start-symbol-simulation.svg'
import symbolTraining from '../assets/figma/start-symbol-training.svg'
import { Button } from '../components/ui'
import type { Training } from '../state/useTraining'
import { IntroDialog } from './IntroDialog'
import './screens.css'

/** Startseite: Wahl zwischen Training und Simulation. */
export function StartScreen({ t }: { t: Training }) {
  const labels = t.options?.training_modes
  return (
    <main className="start">
      {/* Einführung 02/03 beim ersten Aufruf in diesem Tab (Figma: Fenster über der Startseite). */}
      <IntroDialog profileActive={t.profile.exercises !== null} onCreateProfile={t.profile.enable} />
      <header className="start__kopf">
        <h1 className="start__titel">Schön, dass du dir heute Zeit zum Lernen nimmst.</h1>
        <p className="start__frage">Wie möchtest du heute lernen?</p>
      </header>

      <div className="start__wege">
        <section className="weg">
          <div className="weg__bild" style={{ background: '#e6e0f8' }}>
            <img className="weg__kreis" src={kreisWeiss} alt="" width={150} height={150} style={{ top: 20 }} />
            <img className="weg__person" src={person} alt="" />
          </div>
          <div className="weg__text">
            <h2>{labels?.training ?? 'Training'}</h2>
            <p>Üben mit Avatar, Untertiteln und dem ganzen Gesprächsverlauf.</p>
          </div>
          <Button wide icon={symbolTraining} onClick={() => t.chooseMode('training')}>
            {labels?.training ?? 'Training'} starten
          </Button>
        </section>

        <section className="weg">
          <div className="weg__bild" style={{ background: '#f9d3d3' }}>
            <img className="weg__kreis" src={kreis1} alt="" width={150} height={150} style={{ top: 10 }} />
            <img className="weg__kreis" src={kreis2} alt="" width={110} height={110} style={{ top: 30 }} />
            <img className="weg__kreis" src={kreis3} alt="" width={70} height={70} style={{ top: 50 }} />
          </div>
          <div className="weg__text">
            <h2>{labels?.testing ?? 'Simulation'}</h2>
            <p>Wie im echten Anruf: nur die letzte Äußerung, ohne Verlauf und Hilfen.</p>
          </div>
          <Button wide variant="secondary" icon={symbolSimulation} onClick={() => t.chooseMode('testing')}>
            {labels?.testing ?? 'Simulation'} starten
          </Button>
        </section>
      </div>
    </main>
  )
}
