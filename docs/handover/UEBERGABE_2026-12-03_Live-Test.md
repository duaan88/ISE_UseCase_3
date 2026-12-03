# Übergabe 03.12.2026 – Live-Test mit Modell-Key (Lucas, Person A)

> Diesen Text als ersten Prompt in einen neuen Claude-Code-Chat im Ordner
> `C:\Users\lucas\Documents\ISE_UseCase_3` kopieren.

---

Du arbeitest mit Lucas (Person A) am ISE-Hackathon Use Case 3 (Allianz-Gesprächstrainer).
Lies zuerst `CLAUDE.md` und die obersten Einträge in `docs/PROGRESS.md`. Kommunikation auf Deutsch.
Abgabe: Fr 04.12., 11:45; Pitch mit Live-Demo um 13:00.

## Auftrag in diesem Chat: Punkt 1 – echter Durchlauf mit Modell-Key

Bisher lief die Web-App nur mit dem lokalen Beispielkunden (`API_LOCAL_CUSTOMER=1`). Jetzt soll
sie einmal **vollständig mit Blablador** laufen; Fehler, die dabei auftauchen, direkt beheben.

1. **Vorbereitung prüfen**
   - Git-Stand: `git status`, aktuellen Branch und `origin/main` vergleichen (Stand bei Übergabe:
     `main` = `a4d13f4`, alles aus `person-a/api-v03` ist gemergt). Für neue Arbeit einen frischen
     Branch von `main` anlegen, z. B. `person-a/live-test`.
   - Lucas setzt den Key selbst (niemals in Dateien oder Commits schreiben, nicht ausgeben):
     `[Environment]::SetEnvironmentVariable("BLABLADOR_API_KEY", "…", "User")`.
     Prüfen nur mit „gesetzt ja/nein“, z. B. `[bool][Environment]::GetEnvironmentVariable("BLABLADOR_API_KEY","User")`.
   - Alle alten Fenster „Backend“/„Frontend“ schließen, dann `start_webapp.bat` per Doppelklick.
     Die Datei meldet „Modell-Key gefunden“ und startet API (Port 8000) und Frontend (Port 5173).
     Laufende Prozesse beendet Lucas selbst (das Beenden durch den Agenten wurde blockiert).

2. **Durchlauf je Fall** (vier Fälle: `bereavement_payout`, `bu_rejection`, `beneficiary_change`,
   `suspected_fraud`), mindestens einmal Training und einmal Simulation:
   - Start → Modus → Fall/Schwierigkeit → Briefing → Gespräch. Die Servicekraft eröffnet (Begrüßung),
     erst dann antwortet der Kunde (seit PR #20).
   - Mit Mikrofon (Dauerbetrieb, Auto-Senden nach 1,5 s Pause) und mit Text.
   - Prüfen: Kundenantworten passend und kurz (1–3 Sätze)? Tonlage-Markierungen (`*schluchzt*` …)
     sinnvoll? „denkt nach“ sofort sichtbar? Gesprächsende (Einigung/Rundenlimit/Eskalation → 17c)?
   - Beenden & Feedback: Auswertung mit Belegen (Runde + Zitat), kritische Befunde, Coach-Tipp,
     „nicht bewertbar“-Zeile. Lernprofil/Gesamtfeedback von Pauline mitprüfen.
3. **Antwortzeiten messen** (Kundenrunde und Feedback, je Fall grob notieren). Entscheidet, ob
   Stufe 2 (ElevenLabs) sinnvoll ist (laut CLAUDE.md nur bei ≈ 2–3 s Blablador-Antwortzeit).
   Referenz vom 02.12.: Runde 1,5 s mit `alias-fast`, 13–18 s mit Ausweichmodell.
4. **Fehler beheben**, Tests grün halten, Ergebnisse in `docs/PROGRESS.md` (Tests als
   geplant/ausgeführt/bestanden, mit Modell). Commit, Push, PR nur auf ausdrücklichen Auftrag.

## Stand bei Übergabe (03.12., nachmittags)

- **Gemergt auf `main`:** HTTP-Schicht `ISE_Telefontraining_B/api_v03.py` (FastAPI, `docs/API.md`),
  Web-Frontend `frontend/` (Vite + React + TypeScript) nach Figma v6: Startseite (05, reduziert),
  Fallwahl (06), Briefing (08/08b), Gespräch Training (13) und Simulation (14), Beenden-Dialog
  (17/17b), „hat aufgelegt“ (17c), Fehlerdialog (15), Ladekarte (18), Auswertung (19).
  Skalierung auf jede Bildschirmgröße (`frontend/src/uiScale.ts`). Sprachmodus Stufe 1
  (`frontend/src/voice/`): Browser-Erkennung, Mikrofon im Dauerbetrieb mit Auto-Senden, Vorlesen
  mit Tonlage aus Markierungen, Datenschutzhinweis. Pauline (B, PR #20): Lernprofil, Gesamtfeedback,
  Figma-Bezeichnungen (`frontend/src/figmaLabels.ts`), Servicekraft eröffnet das Gespräch.
- **Live bestätigt (03.12., Lucas):** Spracheingabe über das Mikrofon funktioniert auf dem Laptop.
- **Noch nie live getestet:** Feedback mit echtem Modell im Web; Vorlesen mit echter Stimme.
- **Ohne Key:** Feedback meldet „Feedback nicht verfügbar: BLABLADOR_API_KEY … nicht eingerichtet“
  (`retryable = false`) – das ist kein Fehler, sondern fehlende Konfiguration.
- **Tests bei Übergabe:** Python 226/226 (`python -m unittest discover -q` in `ISE_Telefontraining_B`),
  Vitest 28/28 (`npm test` in `frontend`), Build ok. Alles mit Testadaptern, ohne Netz.

## Wichtige Dateien

| Bereich | Datei |
|---|---|
| Orchestrator / Vertrag | `ISE_Telefontraining_B/orchestrator_v03.py`, `contract_v03.py` |
| Modelle, Timeouts | `ISE_Telefontraining_B/core_factory.py`, `llm_client.py` (`ISE_LLM_PROVIDER`, Groq als Alternative) |
| HTTP-Schicht | `ISE_Telefontraining_B/api_v03.py`, `test_api_v03.py`, `docs/API.md` |
| Frontend-Ablauf | `frontend/src/state/useTraining.ts`, `frontend/src/api/client.ts` |
| Screens | `frontend/src/screens/*.tsx` |
| Sprachmodus | `frontend/src/voice/speech.ts`, `useVoice.ts` |
| Start | `start_webapp.bat` (startet nichts doppelt; fester Port 5173) |
| Entscheidungen | `docs/DECISIONS.md`, `docs/ENTSCHEIDUNGEN_FRONTEND.md` (W1–W14) |

## Regeln (Kurzfassung aus CLAUDE.md)

- Fachlogik nur im Orchestrator/den Agenten; Frontend und Streamlit sind dünne Clients.
- Keys nur im Backend, nie committen oder ausgeben. Keine echten Kundendaten.
- Bei Widersprüchen nicht still entscheiden, sondern nachfragen. Gruppe-C-Funktionen nur nach Zustimmung.
- Vertragsänderungen nur mit Pauline (B). Streamlit muss lauffähig bleiben.
- Nach Codeänderungen `graphify update .` ausführen.

## Danach (nicht in diesem Chat, außer Lucas will es)

2. Demo/Pitch vorbereiten (Ablauf, Rückfall auf lokalen Kunden bzw. Streamlit, Test auf dem Vorführrechner).
3. Abgabe absichern: Kommentare prüfen, Morphologische Box zuordnen, `PROGRESS.md` final.
4. Optional Stufe 2 (ElevenLabs über die API-Schicht), nur nach gemessenen Antwortzeiten.
