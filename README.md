# ISE_UseCase_3
Trainingssystem für Allianz-Kundenservice: Ein KI-Bot spielt Kunden in schwierigen Situationen (Beschwerden, Krankheits- und Todesfälle), Mitarbeitende üben empathische Gespräche und erhalten optional KI-Feedback. Case 3 im Kurs ISE, Uni Hohenheim

## So starten (Web-Frontend)

**Voraussetzungen.** Python 3.10+ und Node.js 24 LTS ab 24.15.0 mit npm.
Prüfe die Installation mit `python --version`, `node --version` und `npm.cmd --version` in PowerShell.

[Web-App-Abnahme](docs/ABNAHME.md#web-app-abnahme) · [Architektur](docs/ARCHITEKTUR.md) ·
[Figma-Prototyp (v6 – Hackathon)](https://www.figma.com/design/QR9f8HbvnXu7ws9GowrXd1/Allianz-Gespr%C3%A4chstrainer-%E2%80%93-Mockup-v1?node-id=278-2054)

**Per Doppelklick:** `start_webapp.bat` im Hauptordner öffnen. Die Datei installiert beim ersten Start
fehlende Pakete, startet Backend (`api_v03`, Port 8000) und Frontend (Port 5173) in zwei eigenen Fenstern
und öffnet danach http://localhost:5173 im Browser. Beenden: die Fenster „Backend“ und „Frontend“ schließen.

**Modus:**
- Über das **Schlüsselsymbol** im Training oder in der Simulation lässt sich der Modellzugang für den
  aktuellen App-Besuch prüfen oder wechseln. Ein bestätigter Zugang gilt auch für neue Übungen bis zum Neuladen.
- Ohne Modell-Key antwortet der Kunde lokal mit Beispieltexten; Feedback ist dann nicht verfügbar.
- Mit `BLABLADOR_API_KEY` (oder `GROQ_API_KEY`) als Umgebungsvariable laufen Kunde und Feedback über das
  Sprachmodell (nur Groq-Key: die Startdatei setzt `ISE_LLM_PROVIDER=groq`). Der Key bleibt im Backend
  und wird nie ins Repo geschrieben:

```powershell
[Environment]::SetEnvironmentVariable("BLABLADOR_API_KEY", "DEIN_KEY", "User")
```

- **Groq als Alternative** für Kunde und Feedback: `GROQ_API_KEY` setzen. Sind beide Keys vorhanden, gilt
  Blablador; Groq dann ausdrücklich wählen:

```powershell
[Environment]::SetEnvironmentVariable("ISE_LLM_PROVIDER", "groq", "User")
```

**Manuell** (zwei PowerShell-Fenster):

```powershell
cd ISE_Telefontraining_B
python -m pip install -r requirements.txt
$env:API_LOCAL_CUSTOMER = "1"
python -m uvicorn api_v03:app --port 8000
```

```powershell
cd frontend
npm.cmd ci
npm.cmd run dev
```

`$env:API_LOCAL_CUSTOMER = "1"` weglassen, wenn ein Modell-Key gesetzt ist.

**Sprachmodus (Stufe 1, Browser):** Ein Klick auf das Mikrofon schaltet es dauerhaft ein: Es hört zu, zeigt
den erkannten Text im Antwortfeld und sendet die Antwort nach einer kurzen Sprechpause automatisch. Während
die Kundin bzw. der Kunde antwortet oder vorgelesen wird, pausiert es; ein erneuter Klick schaltet es aus. „Vorlesen an/aus“ in der Gesprächsleiste liest Kundenantworten mit der Browser-Stimme
vor (in der Simulation standardmäßig an). Spracheingabe gibt es in Chrome und Edge; sonst bleibt Text.
*Datenschutz:* Die Erkennung übernimmt der Browser – Chrome und Edge senden die Aufnahme dafür an Google
bzw. Microsoft. Das Training speichert keine Aufnahmen. Nur fiktive Angaben sprechen; vor der ersten
Aufnahme erscheint ein Hinweis. Mit ElevenLabs-Key (Stufe 2) gehen die Kundentexte zur Sprachausgabe an
ElevenLabs; das Audio liegt nur während der Übung im Arbeitsspeicher des Backends (siehe `docs/API.md`).

**Tests.** Im Ordner `frontend/` laufen `npm test` und `npm run build`. Für die Python-Suite
zuerst in `ISE_Telefontraining_B/` auch `python -m pip install -r requirements-streamlit.txt`
ausführen, danach `python -m unittest discover -q`.

**Ausweich-Demo:** Die Streamlit-Oberfläche bleibt lauffähig, siehe `CLAUDE.md` („Code & Befehle“).

## Versionen und Abgabestand

**Abgabestand:** Branch `main`, 04.12.2026 (Hackathon). Alle Fälle, Rubriken und Testdaten sind synthetisch.

| Bestandteil | Version |
|---|---|
| Vertrag und HTTP-Schicht | `contract_v03.py` / `api_v03` – Vertragsversion **0.3** (`/api/v03/...`, siehe `docs/API.md`) |
| Bewertungsrubrik | `provisional-0.2` (fünf Kriterien wie Figma, `ISE_Telefontraining_B/wissen/synthetisch_v03.json`) |
| Figma-Prototyp | Seite „v6 – Hackathon“ (Link oben) |
| Python-Pakete | Bereiche in `requirements.txt` / `requirements-streamlit.txt`, exakt geprüfte Versionen in `ISE_Telefontraining_B/constraints.txt` |
| Frontend-Pakete | React 19, Vite 8, TypeScript 7, Vitest 5 – exakt festgelegt in `frontend/package-lock.json` (`npm ci`) |

**Geprüft mit** Windows 11, Python 3.15.2, Node.js 26.13.1 und npm 11.20.0: 283 Python-Tests und
81 Frontend-Tests bestanden, Produktionsbuild erfolgreich (ohne Modell-Key, lokaler Testadapter).
Mindestens nötig sind Python 3.10 und Node.js 24 LTS (siehe Voraussetzungen).
Reproduzierbare Python-Installation im Ordner `ISE_Telefontraining_B/`:

```powershell
python -m pip install -r requirements.txt -r requirements-streamlit.txt -c constraints.txt
```

**Modelle** (umschaltbar, Details in [docs/MODELLANBIETER.md](docs/MODELLANBIETER.md)):

| Anbieter | Key | Modell-Variable | Standardmodell |
|---|---|---|---|
| Blablador (Standard) | `BLABLADOR_API_KEY` | `BLABLADOR_MODEL` (Ausweichmodell: `BLABLADOR_FALLBACK_MODEL`) | `alias-fast` |
| Groq | `GROQ_API_KEY` | `GROQ_MODEL` | `openai/gpt-oss-20b` |
| ElevenLabs (optional, Sprachmodus Stufe 2) | `ELEVENLABS_API_KEY` | `ELEVENLABS_TTS_MODEL` / `ELEVENLABS_STT_MODEL` | `eleven_v3` / `scribe_v3` |

Stimmen je Fall über `ELEVENLABS_VOICE_DEFAULT` und `ELEVENLABS_VOICE_<FALL>`, siehe `docs/API.md`.
