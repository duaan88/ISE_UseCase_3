# Übergabeprotokoll – 02.12.2026, Hackathon Tag 1 (Lucas, Person A)

Für den nächsten Code-Chat. Zuerst lesen: `CLAUDE.md`, dann diese Datei, dann `docs/PROGRESS.md`.
Bei Widerspruch gilt der Code im Repo.

## 1. Rahmen

- Hackathon 02.–04.12.2026. **Abgabe Fr 04.12., 11:45 auf ILIAS**, Pitch Fr 13:00
  (10 Min. Vortrag + 10 Min. Diskussion). Team 3, Raum: Do S12, Fr S14.
- Abgabe laut `docs/lecture/Hackathon_Event_Intro.pdf` (Folien 10–11):
  - Backend-Code lauffähig und **kommentiert, mit Angabe, wer welche Abschnitte geschrieben hat**.
  - **Systeminfos und Paketversionen** mit dem Skript aus ILIAS („Abgaben der Teams“), angepasst.
  - **Mindestens zwei Modell-Provider**, schnell umschaltbar (z. B. Blablador, NVIDIA). **Noch offen.**
  - Figma als `.fig` und PDF; Frontend und Backend nur **konzeptionell** integriert.
    → Web-Frontend und `api_v03.py` sind keine Pflicht; Streamlit reicht.
  - Pitchdeck mit Backup-Folie zu Rollen/Zuständigkeiten, Architekturbild empfohlen
    (Grundlage: `docs/ARCHITEKTUR.md`).
- Allianz-Vorgaben `docs/lecture/2026_Use Case 3 - Personas.pdf`: sechs Bausteine (u. a. Ende bei
  Ziel, Stufe 5 **oder nach 100 Nachrichten**; Tonlage „*schluchzt*“, „…“), Gesprächsablauf
  „Schritt für Schritt“, vier Szenarien mit Bot-Steckbrief (Claudia Meier, Thomas Richter,
  Heinrich Braun, Markus Engel).
- **Repo ist öffentlich.** Die beiden PDFs liegen seit `c99a088` in `docs/lecture/`; ob das okay
  ist, mit Allianz klären. Keine Keys, keine weiteren Allianz-Inhalte ohne Freigabe.

## 2. Entscheidungen heute (Details in `docs/DECISIONS.md` bzw. Entwurf)

- **Sprachbasiert statt nur Text, Text-Chat als Ausweg.** Cloud-Stimme gewünscht.
- **Variante A: ElevenLabs** für Stimme (Eleven v3) und Erkennung (Scribe v3).
  Kosten: Starter-Tarif (1 $ erster Monat, dann 6 $/Monat, ca. 30 Min. Audio). Account angelegt.
- **Tonlage über Markierungen im Kundentext** (`*schluchzt*`, `*seufzt*`, `*zögert*`, `*laut*`,
  `*leise*`), **kein** `customer_mood`, **keine** Vertragsänderung.
- **Jede Person nutzt ihren eigenen Key** (Blablador und ElevenLabs), nur als Umgebungsvariable.
  Die Prüfenden haben einen eigenen Blablador-Key (mit Tech Support abgeklärt).
- **Abgabe in drei Stufen testbar**: ohne Keys (Testgespräch + beigelegte Audiodateien),
  mit Blablador-Key (Live, Text), zusätzlich mit ElevenLabs-Key (Live, Sprache).
- Streamlit-Teil des Sprachmodus: umgesetzt von Lucas mit Claude, **Review Pauline (erfolgt)**.
- Blablador bleibt Haupt-LLM; ein zweiter Provider ist wegen der Abgabevorgabe trotzdem nötig.

## 3. Stand Code und Git

| Was | Stand |
|---|---|
| `main` | PR #3 und PR #4 gemergt (Architektur-Aufräumen, `core_factory`, `llm_client`, `pruefregeln`, `docs/API.md`) |
| **PR #6** `person-a/sprachmodus` | offen, mergebar, 127/127 Tests grün. Inhalt: Entwurf + Plan, Markierungen (`customer_v03.py`), `voice.py`, Sprachmodus in `streamlit_app.py` |
| **PR #5** `person-b/must-abnahme` (Pauline, Draft) | Fallkarten/Rubriken für **Claudia und Heinrich**, `docs/ABNAHME.md`; ändert auch `scenarios_v03.py`, `customer_v03.py`, `pruefregeln.py` |
| Konflikt #5 ↔ #6 | **`customer_v03.py`, nur `ExampleCustomerModel.antwort`**: #5 ändert die Beispieltexte, #6 setzt Markierungen davor. Lösung: Paulines Texte übernehmen und die Markierungen (`*laut*` Eskalation, `*seufzt*` bei Ärger > 3, `*schluchzt*` Trauerfall) wieder davorsetzen; `test_v03.MarkerTests` muss grün bleiben. |

Wichtige Dateien des Sprachmodus:
- `ISE_Telefontraining_B/voice.py` – `speak`, `transcribe`, `fixture_audio`, `voice_available`,
  `voice_for`, `to_audio_tags`, `TAGS`, `CACHE_DIR`, `AUDIO_DIR`.
- `ISE_Telefontraining_B/customer_v03.py` – `MARKERS`, `clean_markers`, Prompt-Zusatz.
- `ISE_Telefontraining_B/streamlit_app.py` – `voice_offer`, `speak_latest`, `apply_recording`.
- Tests: `test_voice.py`, `test_v03.MarkerTests`, `test_person_b_v03.VoiceUiTests`.
- Entwurf: `docs/superpowers/specs/2026-12-02-sprachmodus-design.md`
- Plan: `docs/superpowers/plans/2026-12-02-sprachmodus.md` (Aufgaben 1–3 erledigt, **4–5 offen**).
- Ausführungsprotokoll (lokal, gitignored): `.superpowers/sdd/2026-12-02-sprachmodus/progress.md`.

Umgebungsvariablen: `BLABLADOR_API_KEY`, optional `BLABLADOR_MODEL` (Standard `alias-fast`);
`ELEVENLABS_API_KEY`, optional `ELEVENLABS_VOICE_DEFAULT`, `ELEVENLABS_VOICE_<FALL>`,
`ELEVENLABS_TTS_MODEL` (Standard `eleven_v3`), `ELEVENLABS_STT_MODEL` (Standard `scribe_v3`).

## 4. Nächste Schritte (Priorität)

1. **PR #5 und #6 zusammenführen**: Reihenfolge mit Pauline festlegen; den Konflikt wie oben lösen.
2. **Keys setzen** im Terminal-Panel der Claude-App (Tab im Projektordner, Befehle siehe unten),
   dann **erster Live-Test mit Blablador**: `python demo_v03.py --live` (bisher nie live getestet!).
3. **Voice-ID wählen** (ElevenLabs Voice Library; nicht geheim) → als Standard-Stimme im Code
   hinterlegen, damit Prüfende nur ihren Key brauchen (zurückgestellter Punkt aus dem Review).
4. **Plan-Aufgabe 5** (Hörtest, Zeitmessung, Bildschirmvideo): Befehle schreibt Claude, Lucas
   startet sie im Terminal-Panel, Claude liest die Ausgabe. `[hesitates]`, `[angry]`,
   `[whispers]` sind noch unbestätigt; ggf. `ELEVENLABS_TTS_MODEL=eleven_v4` vergleichen.
5. **Plan-Aufgabe 4**: `python voice.py --fixtures` (Audiodateien für Testgespräche, Starter-Tarif
   nötig), README-Abschnitt „So testen Sie“, `voice.py` in DECISIONS/ARCHITEKTUR/CODEOWNERS.
6. **Zweiter LLM-Provider (Pflicht)**: `llm_client.py` um einstellbare Basis-URL/Modell/Key
   erweitern (OpenAI-kompatibel), zweiten Anbieter testen; in `core_factory` wählbar.
7. **Abgabe-Pflichten**: Autorenangaben in allen Code-Abschnitten, Systeminfo-Skript aus ILIAS.
8. **Allianz-Vorgaben abgleichen**: `RUNDENLIMIT = 6` (Runden) vs. „100 Nachrichten“;
   Szenarien 2/4 nach Bedarf; mit Paulines PR #5 abstimmen.
9. Optional/nach Zeit: Plan-Schritte 5–6 aus `PROGRESS.md` (Altbestand nach `legacy/`,
   Statusdokumente zusammenführen), `api_v03.py` (nicht verlangt).

## 5. Offene Fragen

- Allianz: Steckbriefe im öffentlichen Repo und an Blablador/ElevenLabs okay? Gilt „100
  Nachrichten“ fest? Welche Szenarien haben Priorität? Soll der Ablauf „Schritt für Schritt“
  (Begrüßung, Daten abgleichen, „Meine Allianz“) mitbewertet werden?
- Berater/Tech Support: Welche Anbieter zählen als zweiter Modell-Provider?
- Team: Gruppen- oder Einzelnote (Event-Intro Folie 9)?

## 6. Arbeitsweise im neuen Chat

- Keys **nie** in Chat, Code, Repo oder ILIAS-ZIP. Claude sieht Keys nicht; Befehle mit Key
  startet Lucas im Terminal-Panel der App, Claude liest die Ausgabe mit.
- Key verdeckt setzen (PowerShell, im Terminal-Panel):
  `$s = Read-Host "ElevenLabs-Key" -AsSecureString; $env:ELEVENLABS_API_KEY = [Runtime.InteropServices.Marshal]::PtrToStringAuto([Runtime.InteropServices.Marshal]::SecureStringToBSTR($s))`
  (analog `BLABLADOR_API_KEY`).
- Tests: in `ISE_Telefontraining_B/` `python -m unittest discover -q` (Streamlit ist installiert,
  0 Übersprünge erwartet). Immer als geplant/ausgeführt/bestanden berichten.
- Werkzeuge: GitHub CLI unter `C:\Program Files\GitHub CLI\gh.exe` (angemeldet als LucasAV41);
  graphify unter `C:\Users\lucas\.local\bin\graphify.exe` (nicht im PATH).
- Commit/Push/PR nur auf ausdrücklichen Auftrag. Pauline reviewt B-Dateien (CODEOWNERS).

## 7. Entscheidungen von Claude (bitte bei Gelegenheit prüfen)

- Leere Kundenantwort nach `clean_markers` → `MODEL_OUTPUT_INVALID` (Runde wiederholbar).
- `speak()` fängt jeden Fehler ab und liefert `None` (UI bleibt stabil, Fehler nur im Log).
- Testgespräch: Sprachschalter auch ohne ElevenLabs-Key, sobald beigelegte Audiodateien existieren;
  dort kein Mikrofon (Antwort muss der Beispielantwort entsprechen).
- Aufnahme-Logik als `apply_recording()` testbar; das Mikrofon-Widget selbst ist nur per Hand prüfbar.
- Zurückgestellt: `clean_markers` fasst Zeilenumbrüche zusammen; Live-Modus mit Key ohne Stimme
  zeigt den Schalter, aber nie eine Stimme (→ Schritt 3 oben).

## 8. Start-Prompt für den neuen Chat

> Lies `CLAUDE.md`, `docs/handover/UEBERGABE_2026-12-02_Sprachmodus.md` und `docs/PROGRESS.md`.
> Prüfe den Git-Stand (PR #5 und #6). Wir machen mit Abschnitt 4 weiter, beginnend bei Schritt 1.
> Keys setze ich selbst im Terminal-Panel; schreib mir die Befehle, die einen Key brauchen.
