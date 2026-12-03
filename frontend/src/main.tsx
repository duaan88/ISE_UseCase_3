// Einstiegspunkt des Web-Frontends: skaliert die Oberfläche und rendert die App (Autor: Lucas (A)).
// Fachlogik liegt im Backend; die App spricht es nur über src/api/client.ts an.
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
