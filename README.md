# ISE_UseCase_3
Trainingssystem für Allianz-Kundenservice: Ein KI-Bot spielt Kunden in schwierigen Situationen (Beschwerden, Krankheits- und Todesfälle), Mitarbeitende üben empathische Gespräche und erhalten optional KI-Feedback. Case 3 im Kurs ISE, Uni Hohenheim

## So starten (Web-Frontend)

**Voraussetzungen:** Python 3.10+ und Node.js (mit npm).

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
cd ISE_Telefontraining_B; $env:API_LOCAL_CUSTOMER = "1"; python -m uvicorn api_v03:app --port 8000
```

```powershell
cd frontend; npm install; npm run dev
```

`$env:API_LOCAL_CUSTOMER = "1"` weglassen, wenn ein Modell-Key gesetzt ist.

**Sprachmodus (Stufe 1, Browser):** Ein Klick auf das Mikrofon schaltet es dauerhaft ein: Es hört zu, zeigt
den erkannten Text im Antwortfeld und sendet die Antwort nach einer kurzen Sprechpause automatisch. Während
die Kundin bzw. der Kunde antwortet oder vorgelesen wird, pausiert es; ein erneuter Klick schaltet es aus. „Vorlesen an/aus“ in der Gesprächsleiste liest Kundenantworten mit der Browser-Stimme
vor (im Testing-Modus standardmäßig an). Spracheingabe gibt es in Chrome und Edge; sonst bleibt Text.
*Datenschutz:* Die Erkennung übernimmt der Browser – Chrome und Edge senden die Aufnahme dafür an Google
bzw. Microsoft. Das Training speichert keine Aufnahmen. Nur fiktive Angaben sprechen; vor der ersten
Aufnahme erscheint ein Hinweis. Mit ElevenLabs-Key (Stufe 2) gehen die Kundentexte zur Sprachausgabe an
ElevenLabs; das Audio liegt nur während der Übung im Arbeitsspeicher des Backends (siehe `docs/API.md`).

**Tests:** `npm test` in `frontend/` und `python -m unittest discover -q` in `ISE_Telefontraining_B/`.

**Ausweich-Demo:** Die Streamlit-Oberfläche bleibt lauffähig, siehe `CLAUDE.md` („Code & Befehle“).
