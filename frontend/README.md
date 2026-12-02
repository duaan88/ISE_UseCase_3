# Web-Frontend (React + Vite + TypeScript)

Dünner Client für die HTTP-Schicht `api_v03` (siehe `../docs/API.md`). Umsetzung nach Figma v6,
Abgleich und Entscheidungen in `../docs/FRONTEND_ABGLEICH.md` und `../docs/ENTSCHEIDUNGEN_FRONTEND.md`.

- Start: siehe `../README.md`, Abschnitt „So starten“ (oder `../start_webapp.bat`).
- `npm run dev` – Dev-Server auf Port 5173; `/api` wird an `VITE_BACKEND_URL` (Standard `http://127.0.0.1:8000`) weitergeleitet.
- `npm test` – Vitest; `npm run build` – Produktions-Build nach `dist/`.
- Aufbau: `src/api` (Client, Typen), `src/state` (Ablauf, `request_id`), `src/screens`, `src/components`,
  `src/assets/figma` (aus Figma übernommene Assets).
