import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import './index.css'
import App from './App.tsx'
import { installUiScale } from './uiScale'

// Oberfläche proportional zur Fenstergröße skalieren (Figma-Bezug 1440 × 900).
installUiScale()

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <App />
  </StrictMode>,
)
