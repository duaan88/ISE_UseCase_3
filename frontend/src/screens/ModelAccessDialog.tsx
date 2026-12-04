// Dialog „Modellzugang ändern“ in der Gesprächsleiste (Training und Simulation).
// Das Backend prüft Anbieter und Key per kurzer Modellprobe und übernimmt sie nur bei Erfolg
// (docs/API.md, /model-access). Der Key bleibt im Formular und wird nie im Zustand gehalten.
import { useEffect, useId, useState, type FormEvent } from 'react'
import { ApiError, type ApiClient } from '../api/client'
import type { ModelAccessStatus, ModelProvider } from '../api/types'
import iconClose from '../assets/figma/icon-x-chip.svg'
import { Button, Dialog } from '../components/ui'

const providerName: Record<ModelProvider, string> = { blablador: 'Blablador', groq: 'Groq' }
const accessLabel: Record<ModelAccessStatus['status'], string> = {
  missing: 'Kein API-Key hinterlegt',
  configured: 'Eingerichtet · noch nicht geprüft',
  verified: 'Zugang bestätigt',
}

/** Dialog zum Wechsel von Anbieter oder API-Key; `onApplied` meldet eine erfolgreiche Prüfung. */
export function ModelAccessDialog({ api, onClose, onApplied }: {
  api: ApiClient; onClose: () => void; onApplied: () => void
}) {
  const formId = useId()
  const [access, setAccess] = useState<ModelAccessStatus | null>(null)
  const [provider, setProvider] = useState<ModelProvider>('blablador')
  const [loadAttempt, setLoadAttempt] = useState(0)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')

  // Aktuellen Status laden; „Erneut laden“ erhöht loadAttempt und löst den Abruf neu aus.
  useEffect(() => {
    let active = true
    void api.getModelAccess().then(
      (current) => { if (active) { setAccess(current); setProvider(current.provider) } },
      () => { if (active) setError('Der Modellzugang konnte nicht geladen werden.') },
    )
    return () => { active = false }
  }, [api, loadAttempt])

  const close = () => { if (!saving) onClose() }

  // Ohne neuen Key nur erlaubt, wenn derselbe Anbieter schon einen Key hat (erneute Prüfung).
  const submit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    if (saving || !access) return
    const form = event.currentTarget
    // Das Eingabefeld ist flüchtig. Der Schlüssel wird nur beim Bestätigen gelesen.
    const key = String(new FormData(form).get('api-key') ?? '').trim()
    if (!key && (provider !== access.provider || access.status === 'missing')) {
      setError('Gib einen API-Key für den ausgewählten Anbieter ein.')
      return
    }
    setSaving(true)
    setError('')
    try {
      setAccess(await api.updateModelAccess(provider, key))
      form.reset()
      onApplied()
    } catch (failure) {
      setError(failure instanceof ApiError ? failure.message : 'Der Modellzugang konnte nicht geprüft werden.')
    } finally {
      setSaving(false)
    }
  }

  return (
    <Dialog open title="Modellzugang ändern" className="modellzugang" onClose={close}
      actions={access ? <Button type="submit" form={formId} disabled={saving}>
        {saving ? 'Zugang wird geprüft …' : 'Prüfen und übernehmen'}
      </Button> : error && <Button variant="secondary" onClick={() => {
        setError('')
        setLoadAttempt((attempt) => attempt + 1)
      }}>Erneut laden</Button>}>
      <button type="button" className="modellzugang__schliessen" aria-label="Modellzugang schließen"
        disabled={saving} onClick={close}>
        <img src={iconClose} alt="" width={12} height={12} />
      </button>
      {access ? (
        <form id={formId} className="modellzugang__formular" onSubmit={(event) => void submit(event)}>
          <div className="modellzugang__status" role="status">
            <strong>Aktiver Anbieter · {providerName[access.provider]}</strong>
            <span>{accessLabel[access.status]}</span>
          </div>
          <label>
            Anbieter
            <select value={provider} disabled={saving} onChange={(event) => setProvider(event.target.value as ModelProvider)}>
              <option value="blablador">Blablador</option>
              <option value="groq">Groq</option>
            </select>
          </label>
          <label>
            Neuer API-Key
            <input name="api-key" type="password" autoComplete="new-password" spellCheck={false}
              maxLength={512} disabled={saving} />
          </label>
          <p>Zum Prüfen des aktiven Zugangs kannst du das Feld leer lassen.</p>
        </form>
      ) : !error && <p role="status">Modellzugang wird geladen …</p>}
      {error && <p className="modellzugang__fehler" role="alert">{error}</p>}
    </Dialog>
  )
}
