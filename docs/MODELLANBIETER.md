# Modellanbieter für die Demo

## Textmodell wählen

In Streamlit „Live-Gespräch“ oder „Gesprächskern“ wählen, den Modellanbieter auswählen, den eigenen API-Key in das verdeckte Feld eingeben und mit Enter bestätigen. Der Streamlit-Server behält pro Anbieter den Key im Arbeitsspeicher der App-Sitzung, auch bei „Neue Übung“. Auf der Startseite kannst du ihn über „API-Key ändern“ ersetzen. Nach Ende der App-Sitzung ist eine neue Eingabe nötig.

`demo_v03.py --live` und `referenzvergleich.py` konfigurieren Anbieter und Schlüssel weiterhin über die Umgebung. Ein optionaler Modellname per Umgebungsvariable gilt auch für Streamlit.

| `ISE_LLM_PROVIDER` | Eigener Schlüssel | Optionales Modell | Standardmodell |
| --- | --- | --- | --- |
| `blablador` (Standard) | `BLABLADOR_API_KEY` | `BLABLADOR_MODEL` | `alias-fast` |
| `groq` | `GROQ_API_KEY` | `GROQ_MODEL` | `openai/gpt-oss-20b` |

Im „Live-Gespräch“ gehen Kundenantworten und ausdrücklich angefordertes Feedback an den ausgewählten Anbieter. Im „Gesprächskern“ antwortet das Kundenmodell lokal. Bei einem Fehler bleibt die Anbieterwahl bestehen. „Testgespräch“ funktioniert ohne API-Aufruf.

Bei Blablador kann Streamlit bei einem Modellfehler einmal auf ein anderes Blablador-Modell ausweichen. Standard ist `alias-qwen38-quick`. Ein leerer Wert für `BLABLADOR_FALLBACK_MODEL` schaltet das Ausweichen ab. Groq verwendet das ausgewählte Groq-Modell.

### Streamlit unter Windows starten

Einen eigenen Key in der [Groq Console](https://console.groq.com/keys) erstellen. Im Ordner `ISE_Telefontraining_B` ausführen:

```powershell
py -m streamlit run streamlit_app.py --browser.gatherUsageStats false
```

Wenn Python unter Windows den System-Zertifikatsspeicher benötigt, starte Streamlit mit installiertem `truststore`:

```powershell
py -c "import truststore; truststore.inject_into_ssl(); from streamlit.web import cli; cli.main()" run streamlit_app.py --browser.gatherUsageStats false
```

Für den Prototyp nur synthetische Eingaben verwenden und Unternehmensinhalte vor einer Übermittlung freigeben lassen.

## Kostenlose Optionen

Stand: 02.12.2026. Limits können sich ändern und gelten je nach Tarif und Konto.

| Option | Einsatz im Projekt | Gratisangebot und Grenzen |
| --- | --- | --- |
| **Blablador** | Bestehendes Textmodell, Kurszugang | Helmholtz/Jülich-Forschungsinfrastruktur. Zugriff und Limits hängen von der jeweiligen Berechtigung ab. [Helmholtz Cloud](https://helmholtz.cloud/services/?serviceID=d7d5c597-a2f6-4bd1-b71e-4d6499d98570) |
| **GroqCloud** | Zweiter Textanbieter. Auch ein Kandidat für deutsche Transkription mit Whisper. | Kostenloser Tarif für ausgewählte Modelle. Für `openai/gpt-oss-20b` nennt Groq derzeit 30 Anfragen pro Minute, 1.000 pro Tag und 8.000 Tokens pro Minute. Whisper hat eigene Audiolimits. [Tarifgrenzen](https://console.groq.com/docs/rate-limits) · [Spracherkennung](https://console.groq.com/docs/speech-to-text) · [Datenverarbeitung](https://console.groq.com/docs/your-data) |
| **ElevenLabs** | Bereits angebundene Stimme und Erkennung | Der Free-Tarif listet 10.000 Credits pro Monat. Verfügbarkeit der benötigten Stimme und Nutzung im Free-Tarif vor dem Hörtest prüfen. [Tarife](https://elevenlabs.io/pricing) |
| **Web Speech API** | Option für das spätere Web-Frontend | Kein eigener API-Key. Erkennung und Stimmen hängen vom Browser ab. Spracherkennung kann einen externen Browserdienst verwenden. [MDN](https://developer.mozilla.org/en-US/docs/Web/API/Web_Speech_API) |
| **OpenRouter** | Weitere Option für Text | Gratis-Modelle mit eigenen Limits. Für den aktuellen Prototyp reicht der direkte Groq-Zugang und hält die Anbieterwahl einfacher. [Tarife](https://openrouter.ai/pricing) |

Gemini hat zwar ein Gratisangebot. Die aktuellen Bedingungen schränken aber die Bereitstellung von API-Clients für Nutzer im EWR auf Paid Services ein. Für die gemeinsame Demo in Deutschland ist Groq daher die einfachere Wahl. [Gemini API Bedingungen](https://aistudio.google.com/docs/terms)
