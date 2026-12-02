/// <reference types="vitest/config" />
import react from '@vitejs/plugin-react'
import { defineConfig, loadEnv } from 'vite'

// Im Dev-Server leitet Vite /api an die HTTP-Schicht weiter (python -m uvicorn api_v03:app).
// So braucht die lokale Entwicklung kein CORS; die Ziel-URL kommt aus VITE_BACKEND_URL.
export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, process.cwd(), '')
  return {
    plugins: [react()],
    server: {
      port: 5173,
      proxy: { '/api': { target: env.VITE_BACKEND_URL || 'http://127.0.0.1:8000', timeout: 300_000, proxyTimeout: 300_000 } },
    },
    test: { environment: 'jsdom', globals: false },
  }
})
