// Wurzel der Oberfläche: wählt anhand des Anzeigezustands den Screen.
// Ablauf wie in Figma und Streamlit: Start (Modus) → Fall/Schwierigkeit wählen → Briefing → Dialog →
// Beenden/Abbruch → optional Feedback → Neue Übung.

import { useMemo } from 'react'
import { ApiClient } from './api/client'
import { Background, NavRail } from './components/ui'
import { BriefingScreen } from './screens/BriefingScreen'
import { OverallFeedbackScreen } from './screens/OverallFeedbackScreen'
import { SelectScreen } from './screens/SelectScreen'
import { StartScreen } from './screens/StartScreen'
import { SessionScreen } from './screens/SessionScreen'
import { useTraining } from './state/useTraining'

/** Wurzelkomponente: erzeugt den API-Client einmal und zeigt den Screen zum aktuellen Zustand. */
export default function App() {
  const api = useMemo(() => new ApiClient(), [])
  const t = useTraining(api)
  return (
    <>
      <Background />
      {(t.screen === 'start' || t.screen === 'select' || t.screen === 'briefing' || t.screen === 'profile')
        && <NavRail page={t.screen === 'profile' ? 'profile' : t.screen === 'start' ? 'start' : 'scenarios'}
          onStart={t.goHome} onScenarios={t.openScenarios} onProfile={t.openProfile} />}
      {t.screen === 'start' && <StartScreen t={t} />}
      {t.screen === 'select' && <SelectScreen t={t} />}
      {t.screen === 'briefing' && <BriefingScreen key={t.selection.scenarioId} api={api} t={t} />}
      {t.screen === 'session' && <SessionScreen api={api} t={t} />}
      {(t.screen === 'overall' || t.screen === 'profile')
        && <OverallFeedbackScreen key={t.screen} api={api} t={t} personal={t.screen === 'profile'} />}
    </>
  )
}
