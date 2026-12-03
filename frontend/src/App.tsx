// Wurzel der Oberfläche: wählt anhand des Anzeigezustands den Screen.
// Ablauf wie in Figma und Streamlit: Fall/Schwierigkeit wählen → Briefing → Dialog →
// Beenden/Abbruch → optional Feedback → Neue Übung.

import { useMemo } from 'react'
import { ApiClient } from './api/client'
import { Background, NavRail } from './components/ui'
import { BriefingScreen } from './screens/BriefingScreen'
import { OverallFeedbackScreen } from './screens/OverallFeedbackScreen'
import { SelectScreen } from './screens/SelectScreen'
import { SessionScreen } from './screens/SessionScreen'
import { useTraining } from './state/useTraining'

export default function App() {
  const api = useMemo(() => new ApiClient(), [])
  const t = useTraining(api)
  return (
    <>
      <Background />
      {(t.screen === 'select' || t.screen === 'briefing' || t.screen === 'profile')
        && <NavRail page={t.screen === 'profile' ? 'profile' : 'scenarios'}
          onScenarios={t.backToSelect} onProfile={t.openProfile} />}
      {t.screen === 'select' && <SelectScreen t={t} />}
      {t.screen === 'briefing' && <BriefingScreen t={t} />}
      {t.screen === 'session' && <SessionScreen t={t} />}
      {(t.screen === 'overall' || t.screen === 'profile')
        && <OverallFeedbackScreen key={t.screen} api={api} t={t} personal={t.screen === 'profile'} />}
    </>
  )
}
