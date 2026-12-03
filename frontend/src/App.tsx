// Wurzel der Oberfläche: wählt anhand des Anzeigezustands den Screen.
// Ablauf wie in Figma und Streamlit: Start (Modus) → Fall/Schwierigkeit wählen → Briefing → Dialog →
// Beenden/Abbruch → optional Feedback → Neue Übung.

import { useMemo } from 'react'
import { ApiClient } from './api/client'
import { Background, NavRail } from './components/ui'
import { BriefingScreen } from './screens/BriefingScreen'
import { SelectScreen } from './screens/SelectScreen'
import { StartScreen } from './screens/StartScreen'
import { SessionScreen } from './screens/SessionScreen'
import { useTraining } from './state/useTraining'

export default function App() {
  const api = useMemo(() => new ApiClient(), [])
  const t = useTraining(api)
  return (
    <>
      <Background />
      {t.screen !== 'session' && (
        <NavRail active={t.screen === 'start' ? 'start' : 'szenarien'} onStart={t.goHome} onScenarios={t.backToSelect} />
      )}
      {t.screen === 'start' && <StartScreen t={t} />}
      {t.screen === 'select' && <SelectScreen t={t} />}
      {t.screen === 'briefing' && <BriefingScreen t={t} />}
      {t.screen === 'session' && <SessionScreen t={t} />}
    </>
  )
}
