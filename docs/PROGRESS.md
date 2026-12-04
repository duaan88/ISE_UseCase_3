# Arbeitsstand

## 04.12.2026 – Lucas (A): Fünf Feedback-Kriterien, Lernvideo-Platzhalter, Modus vom Start, Claudia zuerst

- Branch `fix/figma-final` (PR #45), **nicht committet**.
- **Kriterien wie Figma 19** (Entscheidung Lucas, ersetzt W7): Rubrik `provisional-0.2` in
  `wissen/synthetisch_v03.json` mit Gesprächsabschluss (`next_step`), Empathie (`empathy`), Deeskalation
  (`deescalation`, neu), Fachliche Klarheit (`clarification`), Wartezeiten überbrückt (`waiting`, neu).
  IDs `next_step`/`clarification` bleiben, damit gespeicherte Trainingsprofile gültig bleiben.
  `load_knowledge` legt Fallprofile jetzt kriterienweise über die allgemeine Rubrik. `CRITERION_LABELS`,
  `PRACTICE_CASES`, Fallvarianten (`scenarios_v03`, je Familie zwei neue Schwerpunkte), Testdaten
  (`fixture_v03`), Übungstipps (`practice.ts`). Auswertung sortiert die Kriterien in Rubrik-Reihenfolge.
- **Lernvideo-Platzhalter** im Feedback (Figma 19 „Passendes Lernvideo“, ohne Funktion, Titel aus Figma 09).
- **Modus vom Start:** Wer auf der Startseite „Training/Simulation starten“ wählt, sieht im Briefing nur
  diesen Modus („So übst du diesen Fall“, Figma 08f/08g); über „Szenarien“ bleiben beide wählbar.
- **Auszahlung nach Todesfall startet immer mit Claudia Meier**: `fallakten_v03.START_MIT_HAUPTFALL`,
  `/options` additiv `starts_with_main`; weitere Personas über „Neu generieren“.
- Geplant, ausgeführt, bestanden: **283 Python-Tests** (Testdaten und Modell-Attrappen auf fünf Kriterien
  erweitert), **81 Frontend-Tests** (vitest, 2 neu), `tsc -b` ohne Fehler, Lint 3 Warnungen wie vorher.
  Im Browser geprüft: Briefing vom Start nur mit „Training“, Gespräch startet mit Claudia Meier,
  `/options` liefert die fünf Kriterien. **Nicht geprüft:** Bewertung mit echtem Modell (Blablador) und
  die Auswertung im Browser (lokaler Kunde liefert kein Feedback).
- **Für Pauline (Bereich B, bitte vor dem Merge prüfen):** Rubrik, Bewertungs-Prompt-Kontext und Testdaten
  geändert; Streamlit zeigt die neuen Namen automatisch über `CRITERION_LABELS`. Die neuen
  Rubrikbeschreibungen und Variantentexte sind synthetisch und vorläufig.

## 04.12.2026 – Lucas (A): letzter Abgleich mit dem finalen Figma (Ebenen 1–6)

- Branch `fix/figma-final` (von `main` `7b1c867`), **nicht committet**. Ergebnis im Nachtrag von
  `docs/FIGMA_ABGLEICH_2026-12-03.md` (N20–N25).
- Umgesetzt: Briefing nach Figma 08/08b/08d (`BriefingScreen.tsx`, `screens.css`), Fenster „Verbindung wird
  aufgebaut …“ (Figma 12/12b, `SessionScreen.tsx`, `useTraining.cancelConnect`), Mikrofon-stumm-Text (13c),
  meineAllianz-Angebot je Szenario (`SessionPanels.tsx`). Backend: `fallakten_v03.FOKUS_KURZ`,
  `MEINE_ALLIANZ_ANGEBOT`, `/options` additiv `focus_short` und `meine_allianz_offer` (`docs/API.md`).
- Geplant, ausgeführt, bestanden: **283 Python-Tests** (1 neu in `test_fallakten_v03`), **79 Frontend-Tests**
  (vitest, 2 neu: Verbindungsfenster mit „Abbrechen“, Fokus-Chip und meineAllianz-Angebot; Bezeichnungen
  in 6 Tests angepasst), `tsc -b` ohne Fehler, `npm run lint` ohne neue Warnungen (3 wie vorher).
  Im Browser bei 1440 × 900 mit lokalem Beispielkunden geprüft: Briefing wie Figma 08, Verbindungsfenster,
  Uhr startet danach bei 00:00, Akte mit Angebot.
- Backend neu starten (`start_webapp.bat`), sonst fehlt der Kurzfokus (dann steht der lange Fokus im Chip).
- Offen: N24 Direktstart über die Startseite (Entscheidung), N25 und N17 fürs Figma-Team.
- Für Pauline: Vertrag unverändert, `/options` nur additiv; Streamlit nicht betroffen.

## 04.12.2026 – Lucas (A): ElevenLabs-Stimmen je Persona

- Branch `fix/stimmen` (von `main` `3c440f6`). `voice.py`: `PERSONA_VOICES` (21 Personas), `persona_for`
  (Variante → `variant_name`, Grundfall → Personenakte), `voice_for` mit Reihenfolge Fallvariable > Persona >
  Standard, Rückfall auf die Standardstimme bei Tarif-Ablehnung (402 bzw. 400/403 mit `paid_plan_required`/
  `free_users_not_allowed`), gemerkt bis zum Neustart. `docs/API.md` nachgezogen.
- Stimmtest am 04.12. mit dem **Starter-Tarif** (neuer `ELEVENLABS_API_KEY`): alle 9 Stimmcodes ✅, also alle
  21 Personas mit eigener Stimme; Speech to Text freigeschaltet. Vorher (kostenloser Tarif) gingen nur Sarah,
  Eric, Bill, Adam; die fünf Library-Stimmen lieferten `paid_plan_required` bzw. `free_users_not_allowed`.
  Der Rückfall auf die Standardstimme bleibt als Absicherung (z. B. Key ohne bezahlten Tarif im Team).
- Benutzer-Umgebung (Lucas' Laptop): `ELEVENLABS_VOICE_BENEFICIARY_CHANGE`, `_BEREAVEMENT_PAYOUT`, `_BU_REJECTION`,
  `_SUSPECTED_FRAUD` entfernt (drei waren identisch, Claudia wich ab); `ELEVENLABS_API_KEY` von Lucas auf den
  Starter-Key umgestellt; `VOICE_DEFAULT` unverändert. Backend dafür neu starten (`start_webapp.bat`).
- Geplant, ausgeführt, bestanden: **282 Python-Tests** (7 neu in `test_voice.PersonaVoiceTests`, nachgebildete
  HTTP-Antworten). Live gegen ElevenLabs: Claudia mit eigener Stimme, Krümel und Eva Lindner mit Rückfall,
  zweiter Krümel-Aufruf direkt Standardstimme.
- Für Pauline: Streamlit nutzt `voice.speak` und bekommt die neuen Stimmen automatisch.

## 04.12.2026 – Lucas (A): Medaille Gold, Silber, Bronze in der Auswertung

- Branch `fix/medaillen` (von `main` `6edaf74`, unabhängig von PR #41 und #42).
  `screens/summaryTitle.ts`: `medalTier`; `FeedbackScreen.tsx`: Medaille je Stufe mit Alternativtext und
  Chip „Gold-/Silber-/Bronze-Medaille“; `feedback.css`; neu `assets/figma/medaille-gold.svg` und
  `medaille-bronze.svg` (aus `medaille.svg` nur umgefärbt).
- Geplant, ausgeführt, bestanden: 72 Frontend-Tests (vitest, 4 neu für `medalTier`, Ablauftest auf Gold
  angepasst), `tsc` ohne Fehler, `npm run lint` ohne neue Warnungen. Im Browser alle drei Medaillen
  nebeneinander geprüft; Auswertung selbst nur per Test (lokales Backend ohne Modell liefert kein Feedback).
- **Offen fürs Figma-Team:** Gold/Bronze und Medaillen-Chip in Figma 19 ergänzen (N19).
- Für Pauline: Streamlit zeigt keine Medaille; bei Bedarf `medalTier`-Regel übernehmen (Bereich B).

## 04.12.2026 – Lucas (A): Stimmungsfarbe im Hintergrund (Training)

- Branch `fix/stimmungsfarbe` (von `main` `6edaf74`, unabhängig von PR #41). `screens/mood.ts`:
  `moodBackground` (Töne der Stimmungs-Chips); `SessionScreen.tsx`: Fläche im Training nach
  `customer_mood`, sonst Farbe der Persona; `session.css`: Überblendung 0,8 s. Simulation unverändert.
- Geplant, ausgeführt, bestanden: 70 Frontend-Tests (vitest, 2 neu: Training färbt, Simulation nicht),
  `tsc` ohne Fehler, `npm run lint` ohne neue Warnungen. Im Browser mit lokalem Beispielkunden geprüft:
  Fläche wechselt nach der ersten Runde von der Persona-Farbe auf „Besorgt“ (#fbe2cc).
- Für Pauline: nur Frontend, Streamlit und Vertrag unverändert.

## 04.12.2026 – Lucas (A): Einführung 02/03 und Figma-Bezeichnungen „Trainingsprofil“

- Branch `fix/einfuehrung` (von `main` `6edaf74`). Neu `frontend/src/screens/IntroDialog.tsx`
  (Figma 385:3042/385:3346, über `Dialog`), eingebunden in `StartScreen.tsx`; CSS in `screens.css`;
  sechs Assets aus Figma (`einfuehrung-*.png/svg`, `icon-arrow-weiss`, `icon-check-blau-11`, `icon-lock`).
- Bezeichnungen wie Figma: Navigation „Mein Profil“ (runder Knopf unten, `ui.tsx`/`ui.css`),
  Seite „Profil & Einstellungen“, „Datenschutz & Trainingsprofil“, „Trainingsprofil aktiv“,
  „Ja, Trainingsprofil anlegen“, „Trainingsprofil löschen“ (`OverallFeedbackScreen.tsx`, `useLearningProfile.ts`).
- Geplant, ausgeführt, bestanden: 71 Frontend-Tests (vitest, 3 neu), `tsc` ohne Fehler, `npm run lint`
  ohne neue Warnungen (3 wie vorher). Im Browser bei 1440 × 900 geprüft: Fenster 946 × 502 an (247, 199)
  wie Figma, Schritt 1 → 2, „Ja“ legt Profil an, Profilseite mit neuen Namen.
- **Offen fürs Figma-Team:** zwei Texte im Figma angleichen (N17 im Figma-Abgleich).
- **Für Pauline:** Streamlit zeigt noch „kein Lernprofil“ (`streamlit_app.py:384`); bei Bedarf auf
  „Trainingsprofil“ angleichen (Bereich B, nicht geändert).

## 04.12.2026 – Lucas (A): Vorlesen im Training standardmäßig an

- Branch `fix/vorlesen-training` (von `main` `8677740`). Ursache „Kunde im Training nicht hörbar“:
  ElevenLabs-Key und Backend waren in Ordnung (`cloud_voice=True`), aber Vorlesen startete
  nur in der Simulation eingeschaltet. `frontend/src/screens/SessionScreen.tsx`:
  `speakByDefault: true`; Kommentar in `useVoice.ts` angepasst; neuer Test in `App.test.tsx`.
- Geplant, ausgeführt, bestanden: 68 Frontend-Tests (vitest), `tsc` ohne Fehler; im Browser
  geprüft: Training zeigt „Vorlesen an“, nach einer Runde `…/speech → 200` (ElevenLabs live).
- Für Pauline: nur Frontend, kein Vertrag und kein Backend betroffen. Unabhängig von
  `fix/kommentare` (dort nur Kommentare); nach dessen Merge (#39) `main` eingemergt, Konflikte
  nur in `PROGRESS.md` und `graphify-out/` (neu erzeugt).

## 03.12.2026 Nacht – Lucas (A): Kommentare im gesamten Code (Abgabekriterium „kommentiert“)

- Branch `fix/kommentare` (von `main` `8677740`), **nicht committet**. **Nur Kommentare und
  Docstrings/JSDoc**: AST-Vergleich mit HEAD ohne Docstrings bzw. Kommentare für alle 32
  Python- und 29 TS/TSX-Dateien identisch.
- Dateiköpfe mit Rolle in der Architektur, Docstrings mit `Args`/`Raises` (Fehlercodes),
  Abschnittsüberschriften in langen Funktionen, je Testklasse bzw. `describe` ein Satz.
  Namensvermerke („Autor: …“, „Befund/Review Pauline“) entfernt; Zuordnung steht in der Git-Historie.
- Korrigiert: Kopf `contract_v03.py` (nicht nur Streamlit), `build_provider_core` (Kunde ist
  standardmäßig live), `Modellfehler` (auch Netzfehler), Kommentar zu `DEMO_SCENARIO_IDS`.
- **Für Pauline (Durchsicht vor Merge):** `evaluation_v03.py`, `coach_v03.py`, `model_access_v03.py`,
  `streamlit_app.py`, `test_person_b_v03.py`, `test_streamlit_core_v03.py`, `test_belege_filtern.py`,
  `ModelAccessDialog.tsx`; gemeinsam: `contract_v03.py`, `llm_client.py`.
- Nicht angefasst: `app.py`, `index.html`, `lernprofil.py`, `fixture_v03.py`, `demo_lernprofil.py`,
  `demo_uebergabe.py`, CSS-Dateien (Köpfe vorhanden). `training.py` nur als Altbestand markiert.
- Geplant, ausgeführt, bestanden: 275 Python-Tests (Testadapter), 67 Frontend-Tests,
  Produktionsbuild, Lint ohne Fehler (3 Warnungen wie vorher). `graphify update .` ausgeführt.

## 03.12.2026 spät – Lucas (A): Kommentare in Bereich B und gemeinsamen Dateien

- **Backup vorher:** Tag `backup/final-cleanup-b-2026-12-03` (= `origin/main` `ca5948e`, lokal), Bundle,
  ZIP und Kopie unter `Documents/ISE_UseCase_3_Backup_2026-12-03_final_b`.
- Branch `fix/final-cleanup-b`. **Nur Kommentare und Docstrings**, keine Logik-, Vertrags- oder
  Verhaltensänderung. Pauline ist als Reviewerin eingetragen; Merge erst nach ihrer Freigabe.
- **Bereich B:** Docstrings in `evaluation_v03.py` (u. a. `_evaluate`, Belegprüfung), `coach_v03.py`,
  `model_access_v03.py`, `fixture_v03.py`, `streamlit_app.py`. Kopf- und Funktionskommentare in
  `ModelAccessDialog.tsx`, `OverallFeedbackScreen.tsx`, `useLearningProfile.ts`, `practice.ts`.
- **Gemeinsam:** Docstrings für die Datenklassen in `contract_v03.py` (AST ohne Docstrings vorher/
  nachher identisch geprüft) und für `Blablador`/`Groq` in `llm_client.py`.
- Geplant, ausgeführt und bestanden: 275 Python-Tests (Testadapter) und 67 Frontend-Tests nach jedem
  Schritt, Produktionsbuild, Lint ohne Fehler (3 Warnungen wie vorher). Kein Live-Modell nötig.
- Nur notiert: Prüfmuster für Markdown-Codeblöcke dreifach (`customer_v03`, `evaluation_v03`,
  `coach_v03`), eine Zusammenführung wäre eine neue gemeinsame Abstraktion.

## 03.12.2026 spät – Lucas (A): Finale Code-Optimierung vor der Abgabe

- **Backup vorher:** Tag `backup/final-cleanup-2026-12-03` (= `origin/main` `be30819`, lokal), Bundle,
  ZIP und entpackte Kopie unter `Documents/ISE_UseCase_3_Backup_2026-12-03_final`.
- Branch `fix/final-cleanup` (von `origin/main`), **noch nicht committet**. Verhalten unverändert,
  keine Vertragsänderung, keine neuen Abhängigkeiten.
- **Kommentare (A):** Docstrings für alle Request-Bodies, Router-Methoden und Endpunkte in
  `api_v03.py`, für die Vertragsmethoden und Hilfsfunktionen in `orchestrator_v03.py` und für
  `CustomerAgent`/`CustomerReply` in `customer_v03.py`. Kopfkommentar in `frontend/src/main.tsx`.
  Veralteter Hinweis „später `api_v03.py`“ in `core_factory.py` korrigiert.
- **Toter Code:** CSS-Klassen `.spinner` und `.verlauf__titel` entfernt (`session.css`).
  `@keyframes drehen` bleibt, die Ladekarten nutzen es. CSS-Bundle 43,07 → 42,87 kB.
- **Performance:** `SessionScreen.tsx` – `setDraft` in den `useCallback`-Abhängigkeiten,
  damit der React Compiler die Gesprächsansicht wieder optimiert. Lint-Warnungen 5 → 3.
- **Robustheit:** `llm_client.py` (gemeinsam) und `voice.py` schließen HTTP-Fehlerantworten.
  `ResourceWarning` durch HTTPError im Testlauf 3 → 0.
- **Duplikat:** `api_v03.options()` ermittelt Gruppe und Trainingsfokus einmal je Fall.
  Ausgabe vorher/nachher byte-identisch verglichen.
- Geplant, ausgeführt und bestanden: 275 Python-Tests (Testadapter) und 67 Frontend-Tests nach
  jeder Kategorie, Produktionsbuild, Lint ohne Fehler. Live: `demo_v03.py --live` mit Blablador
  (Einigung nach 3 Runden, ca. 11 s).
- **Offen, braucht Paulines Zustimmung (nur Kommentare):** Docstrings in `contract_v03.py`,
  `llm_client.py` (`Blablador`/`Groq`), `evaluation_v03.py` (`_evaluate`), `coach_v03.py`,
  `fixture_v03.py`, `model_access_v03.py`; Kopfkommentare in `ModelAccessDialog.tsx`,
  `OverallFeedbackScreen.tsx`, `useLearningProfile.ts`.
- **Nur notiert:** 7 ungenutzte SVGs in `frontend/src/assets/figma/`, 10 Porträt-PNGs je ~700 kB,
  Übungstexte in `frontend/src/practice.ts`, ein Test hinterlässt ein `TemporaryDirectory`.
  Altlasten unverändert: `app.py`, `index.html`, `lernprofil.py`, `Umsetzungskonzept.docx`.
- Für Pauline: Ihre Dateien sind unverändert. In `llm_client.py` kam nur `exc.close()` hinzu.

## 03.12.2026 – Web-App für die Abgabe nachgeprüft

- Branch `fix/abgabe-webapp`. README und Abnahme führen über den Windows-Start
  der Web-App und verlinken Figma und Architektur. Die Streamlit-Abnahme bleibt
  als historischer Nachweis erhalten.
- Der Bewertungs-Agent korrigiert eine ungültige Modellausgabe einmal auf
  demselben Abschluss-Snapshot. Die Belegprüfung bleibt strikt. Bei einem
  weiteren Fehler erscheint der manuelle Neuversuch.
- Fallvarianten stellen sich nach der Servicebegrüßung mit ihrem Namen vor.
  „Experte“ gibt das Anliegen erst auf die passende Frage frei. Der Leitfaden
  verweist bei fehlender Personenakte auf die Angaben im Gespräch. Die
  Auswertung zeigt in diesem Fall „Stimmungsverlauf“. Kein neuer API-Vertrag.
- Geplant, ausgeführt und bestanden: 275 Python-Tests und 67 Frontend-Tests
  mit Testadaptern, Produktionsbuild sowie zwei Chromium-Durchläufe.
  Training bei 1440 px und Simulation bei 390 px jeweils über vier Runden mit
  lokaler HTTP-API, absichtlich ungültiger erster Bewertung, erfolgreicher
  automatischer Korrektur und einem bestätigten Originalzitat.
- Für Lucas: den Windows-Start und den ausgewählten Demo-Dialog mit echtem
  Modell auf dem Abgabe-Commit durchspielen. Diese Kombination wurde im
  letzten Nachtest mit Testadaptern geprüft.


## 03.12.2026 – Fallempfehlungen auf das neue Figma-Briefing übertragen

- Review-Branch `person-b/fallempfehlungen` auf `main` (`2c3fb8e`, PR #32).
  Vorschläge aus Gesamtfeedback und Lernprofil öffnen den konkreten Fall
  mit dem empfohlenen Kriterium. Die freie Fallauswahl nutzt weiterhin
  Lucas’ gruppierte Karten. Die Variantenwahl im Briefing ist freiwillig.
- Das Briefing behält Leitfaden, Moduswahl und Mikrofonhinweis. Generierte
  Fälle zeigen den Gruppentitel und erben Rubrik und Stimmungslogik ihres
  Hauptfalls. Sie haben keine eigene Personenakte und kein Porträt. „Neue
  Variante“ in der Auswertung führt mit der vorbereiteten Variante ins
  Briefing. Das Gespräch startet erst nach Bestätigung.
- Geplant, ausgeführt und bestanden: 270 Python-Tests und 65 Frontend-Tests
  mit Testadaptern sowie der Produktionsbuild. Chromium mit lokaler
  HTTP-API und Beispielkunde bei 1440 und 390 Pixel geprüft, von der
  Empfehlung über die Variantenwahl bis zur ersten Kundenantwort.
- Lucas hat die sechs Prüfschritte mit Blablador auf dem integrierten Stand
  abgenommen. Befunde und Ergebnisse stehen im [Review zu PR #34](https://github.com/duaan88/ISE_UseCase_3/pull/34#pullrequestreview-6177580292).

## 03.12.2026 – Freiwillige Variantenwahl im Web-Briefing

- Lokal in `person-b/fallempfehlungen`. Das Briefing zeigt „Neue Variante“
  bei den vier Hauptszenarien. `GET /options` liefert die Verfügbarkeit.
  Bei einem Übungsvorschlag wird der empfohlene Fokus übernommen. Ein
  Variantenwechsel behält Fokus, Modus und Schwierigkeit bei.
- Die Oberfläche zeigt den Trainingsfokus und eine abbrechbare Ladekarte nach
  Figma 07d/08d. Nach einem Fehler ist ein Neuversuch möglich. Der
  Standardfall bleibt auswählbar und die Sitzung beginnt erst bei
  „Gespräch starten“. Die Fallakte bleibt vor Beginn verborgen.
- Geplant, ausgeführt und bestanden: 263 Python-Tests und 58 Frontend-Tests
  mit Testadaptern sowie der Produktionsbuild. Chromium-Prüfung bei 1440
  und 390 Pixel mit echtem HTTP-Ablauf und lokalem Kundenmodell bis zur
  ersten Antwort der ausgewählten Variante.
- Für Lucas bleibt das Python-Aufrufformat v0.3 gleich. Die Live-Prüfung
  mit Blablador steht aus.

## 03.12.2026 – Fallvarianten für alle vier Hauptszenarien

- Lokal in `person-b/fallempfehlungen`. `scenarios_v03.py` ergänzt je sechs
  Varianten für Begünstigtenwechsel, abgelehnte BU-Leistung und unklaren
  Todesfall im Ausland. Einschließlich Auszahlungsverzögerung gibt es 24.
  `GET /scenario-variants/{scenario_id}` wählt sie nach Trainingsfokus aus.
- `evaluation_v03.py` und `coach_v03.py` verwenden die Rubrik und Regeln der
  Vorlage. Im BU-Fall nennt die Formulierungshilfe den Ablehnungsgrund erst,
  wenn er im Gespräch offengelegt wurde.
- Geplant, ausgeführt und bestanden: 263 Python-Tests und 56 Frontend-Tests
  mit Testadaptern sowie der Produktionsbuild. Der API-Test prüft die Auswahl
  aller 24 Varianten und je Hauptszenario einen Dialog in beiden Modi mit
  Hinweisfreigabe, Abschluss und passender Rubrik.
- Für Lucas bleibt das Python-Aufrufformat v0.3 gleich. Die freiwillige
  Variantenwahl im Briefing und die Live-Prüfung mit Blablador stehen aus.

## 03.12.2026 – Fallvarianten für Auszahlung nach Todesfall

- Lokal in `person-b/fallempfehlungen`. `scenarios_v03.py` kombiniert zwei
  fiktive Personas mit je einem Anliegen zu Empathie, Anliegen klären und
  nächster Schritt. Profile variieren Beziehung, Ton, Ungeduld und Abschied.
- `GET /scenario-variants/bereavement_payout` in `api_v03.py` liefert eine
  stabile Fall-ID für den normalen Gesprächsstart. Bei erneutem Anfordern mit
  der bisherigen Varianten-ID wechselt die Persona. `evaluation_v03.py` und
  `coach_v03.py` übernehmen Rubrik und Auszahlungsregeln der Vorlage.
- Geplant, ausgeführt und bestanden: 263 Python-Tests und 56 Frontend-Tests
  mit Testadaptern sowie Produktionsbuild. Geprüft sind Fokuswahl, Wechsel
  der Persona, Hinweisfreigabe, individuelle Reaktion auf Stillstand und
  Feedback in beiden Modi. Ein externer Modelltest steht aus.
- Für Lucas bleibt das Python-Aufrufformat v0.3 gleich. Die neue Auswahl-API
  bereitet den nächsten Schritt vor: freiwillige Variantenwahl im Briefing.

## 03.12.2026 – Freiwillige Fallempfehlungen im Gesamtfeedback

- Lokal auf `person-b/fallempfehlungen` ab `main` (`069ac1a`). Gesamtfeedback
  und Lernprofil zeigen je empfohlenem Kriterium einen passenden Fall aus
  dem vorhandenen Pool mit Persona und Begründung. Ohne Empfehlung ist eine
  eigene Fokuswahl möglich. Die freie Fallauswahl bleibt jederzeit verfügbar.
- `evaluation_v03.py` pflegt die Zuordnung; `GET /options` liefert sie als
  `practice_cases`. `OverallFeedbackScreen.tsx` verwendet die bestehende
  Rangfolge. Die Auswahl öffnet das Briefing. Erst die Startaktion legt
  eine Sitzung an. Empfehlungsaufrufe und Profil brauchen keine Zusatzdaten.
- Geplant, ausgeführt und bestanden: 259 Python-Tests und 56 Frontend-Tests
  mit Testadaptern sowie der Produktionsbuild. Die Ablauftests prüfen
  Empfehlungen und Fokuswahl ohne automatischen Gesprächsstart.
- Für Lucas ergeben sich zusätzliche Metadaten unter `GET /options`. Der
  Python-Vertrag v0.3 und die Szenario-Engine wurden für Schritt 1 beibehalten.
  Nächster Schritt im Plan sind variable Fälle für „Auszahlung nach Todesfall“.
## 03.12.2026 – Modellzugang im Gespräch wechseln

- Review-Branch `person-b/modellzugang` auf Basis von `main` (`2c3fb8e`, PR #32).
  Das Schlüsselsymbol in Lucas’ Gesprächsleiste öffnet den Dialog über Training
  und Simulation. Das × schließt ihn und setzt den Fokus zurück.
- `model_access_v03.py` und `api_v03.py` prüfen Blablador oder Groq per kurzer
  Modellprobe und halten den bestätigten Zugang im Arbeitsspeicher je App-Besuch.
  Neue Übungen nutzen denselben Zugang. Ein fehlgeschlagener Wechsel behält
  den bisherigen Anbieter bei. Der Gesprächsverlauf bleibt erhalten.
- Planung, Ausführung und Ergebnis: 269 Python-Tests und 64 Frontend-Tests
  mit Testadaptern bestanden, Produktionsbuild erfolgreich. In Chromium
  zusätzlich Training bei 1440 Pixel und Simulation bei 390 Pixel geprüft.
  Der Modellwechsel im Browser lief über die lokale HTTP-API mit Testtransport.
- Für Lucas bleibt das Python-Aufrufformat v0.3 gleich. Die API hat zwei neue
  Modellzugangsaufrufe und nutzt eine flüchtige Besuchs-ID für die Modellauswahl.
  Lucas hat Windows-Start und Anbieterwechsel mit Blablador und Groq im
  [Review zu PR #33](https://github.com/duaan88/ISE_UseCase_3/pull/33#pullrequestreview-6177247695) geprüft.

## 03.12.2026 abends – Lucas (A): Web-App nach überarbeitetem Figma v6

- **Backup vorher:** Tag `backup/webapp-2026-12-03` (= `origin/main` `069ac1a`, lokal), Bundle/ZIP/lauffähige
  Kopie unter `Documents/ISE_UseCase_3_Backup_2026-12-03` (259/259 Python-Tests in der Kopie).
- Branch `person-a/figma-neu` (von `origin/main`), **noch nicht committet**. Analyse und Status je Punkt:
  [FIGMA_ABGLEICH_2026-12-03.md](FIGMA_ABGLEICH_2026-12-03.md).
- **Backend (A):** neu `fallakten_v03.py` (Szenario-Gruppen, Trainingsfokus/Dauer, 13 fiktive Personenakten,
  Stimmungswörter). `/options` liefert je Fall `group`, `focus`, `minutes`, `case_file`. Kunden-Agent bekommt
  `eigene_stammdaten` (nur auf Nachfrage nennen). **Vertrag additiv:** `SessionView.customer_mood` und
  `mood_history` (aus Ärger 1–5 abgeleitet, Stufe bleibt verborgen). `docs/API.md` nachgezogen.
- **Frontend:** Szenario-Karten mit „+N Personas“ und Zufallsvariante; Briefing mit Trainingsfokus,
  Leitfaden-Overlay, „Anderer Fall“, „Mikrofon bereit“; Gespräch Training mit Leitfaden links (abhakbar),
  Stimmungs-Chip, Live-Untertitel (Tonlage grau kursiv), Personenakte/Verlauf rechts; Simulation mit Akte-Leiste;
  Ende-Overlays 17c–17f, Beenden-Dialog nach Figma, „Erst auflegen“ (13f); Auswertung mit Medaille,
  Kriterien-Chips, Stimmungsverlauf, „Im Gespräch ansehen“, „Zum Dashboard / Neue Variante / Erneut üben“.
- Bewusst weiter nicht umgesetzt: Lernvideos, Lernpfad, Login/Einführung, Name „Max“, „Ab hier neu üben“;
  Texteingabe bleibt (MUST).
- Tests: Python geplant/ausgeführt/bestanden **266/266** (7 neu, Testadapter); Vitest **62/62** (7 neu), Build ok,
  Lint ohne neue Warnungen. Browserprüfung mit lokalem Beispielkunden (Training, Simulation, Akte, Dialoge);
  Auswertungsseite nur per Vitest geprüft (ohne Modell-Key kein Feedback).
- **Auswirkungen auf B (Pauline):** Vertragsfelder `customer_mood`/`mood_history` (additiv, Streamlit unverändert
  lauffähig); im PR abstimmen. Nächster Schritt: Live-Test mit Blablador (Akte-Daten im Gespräch, Stimmung).

## 03.12.2026 abends – Lucas (A): Befunde Pauline 1, 2, 3, 5b

- Branch `person-a/pauline-befunde` (Worktree `../ISE_UseCase_3_befunde`, von `main` = `db82099`).
- **1 Audio:** `voice.speak` ohne Plattencache; `api_v03.SessionRouter` hält MP3s je Sitzung/Nachricht im
  Speicher und verwirft sie mit der Sitzung; `Cache-Control: no-store`; `.voice_cache` wird beim API-Start
  geleert (`voice.purge_legacy_cache`). Hinweis zu ElevenLabs im Briefing (nur mit `cloud_voice`) und in Streamlit.
- **2 Limit:** 12 Runden bleiben (DECISIONS); `/options` liefert `turn_limit`, Briefing zeigt „höchstens 12 Runden“.
  Neue Tests: Einigung in Runde 12, fehlgeschlagene/wiederholte Übertragungen zählen nicht.
- **3 Bezeichnungen:** Figma-Namen in `scenarios_v03` (`DIFFICULTY_LABELS`, `TRAINING_MODE_LABELS`,
  `DISPLAY_TITLES`); `frontend/src/figmaLabels.ts` gelöscht; Streamlit nutzt `TRAINING_MODE_LABELS`.
- **5b Nur-Audio:** Simulation blendet Kundentext aus, solange die Stimme funktioniert; „Zu Text wechseln“ und
  automatischer Text-Fallback bei Audiofehler (`useVoice.audioFailed`).
- Tests geplant/ausgeführt/bestanden: Python **259/259** (Testadapter, ohne Blablador/ElevenLabs),
  Vitest **55/55**, Build ok.
- Auswirkungen auf B: `/options`-Namen geändert (IDs gleich) und neues Feld `turn_limit` → bitte im PR prüfen.
  Offen: Teambestätigung 12 Runden, Figma-Beschriftung (Figma-Team).

## 03.12.2026 abends – Lucas (A): Web-App näher an Figma v6 (Texte, Pause, Simulationshintergrund)

- Branch `person-a/figma-abgleich` (Worktree `../ISE_UseCase_3-figma`, von `main` = `467d51f`). Nur Frontend.
- Simulation (Figma 14): eine ruhige Grundfarbe statt rosa Farbflecken (wirkten wie Emotionshinweis; Wunsch Lucas).
  Training behält die farbige Bühne der Persona. `farbfleck-sim-*.svg` entfernt.
- Texte nach Figma: Beenden-Dialog mit Dativ („mit Herrn Richter“, vorher „mit Herr“), Simulation „Nur Audio – hör
  aufmerksam zu“ bei eingeschalteter Stimme, Hinweis „Dein Mikrofon ist stumm – … hört dich nicht.“ (13c/14b),
  Aufgelegt-Text je Modus (17c/17f), „Ziel erreicht – … hat sich verabschiedet“ (17d), „Gesprächslimit erreicht“ (17e),
  Ladekarte mit „Feedback-Coach“ (18), Briefing mit Figma-Leitfaden (6 Schritte, auch in der Simulation) und
  Figma-Modustexten (08/08b), ohne Personenakte/Fallinfos, die es nicht gibt.
- Neu: Pause (Figma 16, Training, Zeit steht) bzw. Halten (Figma 16b, Simulation, Zeit läuft) mit Dialog,
  „Fortsetzen“/„Zurück zur Kundin“ und „Gespräch beenden“. Reine Anzeige; ohne Ungeduld-Satz aus 16b (Kern kennt die
  Wartezeit nicht).
- Bewusst weiter weggelassen (Gruppe C): Personenakte, Leitfaden-Leiste, Stimmungs-Chip, Fallinfos, Lernpfad u. a.
- Tests: Vitest geplant/ausgeführt/bestanden **51/51** (2 neu: Pause/Training, Halten/Simulation mit Dativ; 2 angepasst:
  Aufgelegt-Text, Leitfaden im Simulations-Briefing), Build ok. Browser (lokaler Kunde): Simulationshintergrund,
  Briefing, Pause und Beenden-Dialog geprüft. Python nicht betroffen.
- Auswirkungen auf B: keine Backend-Änderung; Paulines Test zum Simulations-Briefing an Figma 08b angepasst.

## 03.12.2026 abends – Lucas (A): Spaß-Fall „Keksdose nach Einbruch gestohlen“ (Karl Krümel)

- Branch `person-a/keksdose` (Worktree `../ISE_UseCase_3-keks`, von `main` = `180353a`).
- Neuer Demo-Fall `household_cookie_jar` (Hausrat): fiktives Keksmonster „Karl Krümel“ meldet einen Einbruch,
  gestohlen wurde die Keksdose. Verdeckter Hinweis auf Nachfrage zum Hergang: Fenster nur gekippt, keine
  Aufbruchspuren. Richtig: Schaden aufnehmen, Anzeige und Stehlgutliste anfordern, Prüfung durch die
  Schadenabteilung mit Rückmeldezeit, keinen Ersatz zusagen (kritische Regel `pruefung_und_zusagen`).
  Dateien: `scenarios_v03.py`, `wissen/synthetisch_v03.json` (Rubrik `kruemel-hausrat-0.1`), `demo_v03.py`,
  `frontend/src/personas.ts` (Initialen „KK“, kein Bild), Tests.
- Name bewusst eigene Figur statt „Krümelmonster“ (geschützte Sesamstraßen-Figur), Vorschlag Lucas offen bestätigt.
- Stimme: `ELEVENLABS_VOICE_HOUSEHOLD_COOKIE_JAR`. Lucas' Wunschstimmen (5 IDs, inkl. Krümel) sind Library-Stimmen
  und brauchen den Starter-Tarif (`paid_plan_required`); bis dahin Standardstimme.
- Tests: Python geplant/ausgeführt/bestanden **252/252** (3 neu in `test_api_v03.CookieJarTests`, Listen ergänzt),
  Vitest **49/49**, Build ok. Live (Blablador `alias-fast`): guter Verlauf → Einigung, 4× Feedback, davon 3× „Gezeigt“
  stimmig (9–11 s) und 1× `MODEL_OUTPUT_INVALID` (bekannter gelegentlicher Fehler, Neuversuch); Zusage-Verlauf →
  kritischer Befund erkannt.
- Auswirkungen auf B: neuer Fall in Paulines Dateien (Fallliste, Rubrikprofile); bitte im PR prüfen.

## 03.12.2026 abends – Lucas (A): Sprachmodus Stufe 2 (ElevenLabs) in der Web-App

- Branch `person-a/stimme-stufe2` (Worktree `../ISE_UseCase_3-stimme`, von `main` = `1e6842c`).
- Neu: `GET /api/v03/sessions/{id}/messages/{message_id}/speech` in `api_v03.py` (liefert `voice.speak` als MP3,
  nur für Kundennachrichten), `/options` mit `cloud_voice`. Frontend: `speakCloud` (`voice/speech.ts`),
  `useVoice` versucht zuerst die Cloud-Stimme, sonst Browser-Stimme. Doku: API.md, DECISIONS.md, Kurzentwurf.
- Stimmen (kostenloser Tarif, nur premade über API): Claudia = Bella, Richter = Adam, Braun = Bill, Engel = Eric,
  übrige = River; als `ELEVENLABS_VOICE_*` in der Benutzer-Umgebung (Lucas' Laptop).
- Tests: Python geplant/ausgeführt/bestanden **249/249** (5 neu in `test_api_v03.SpeechTests`, nachgebildete Stimme),
  Vitest **48/48** (3 neu: `speakCloud`, Rückfall, Abbrechen), Build ok.
  Live (Blablador `alias-fast` + ElevenLabs Eleven v3): 4 Fälle, Runde 1,8–5,9 s + Stimme 2,8–4,6 s = 5–9 s.
  Browser (Port 5174): MP3 geladen (200), „spricht“ endet nach dem Abspielen, keine Konsolenfehler.
- Offen: Klang durch Lucas/Team beurteilen; Rückfall live (ohne Key) nur per Unit-Test geprüft.
- Auswirkungen auf B: keine (Streamlit unverändert; neue Personas nutzen die Standardstimme).

## 03.12.2026 – Lange Gespräche für main

- `person-b/lange-gespraeche` mit `main` (`45061f2`, PR #26) abgeglichen.
  Die Web-App bietet zwölf Personas. Die Gesprächslogik erlaubt bis zu zwölf
  Runden und berücksichtigt persona-spezifische Warnungen und Abschiede.
- Geplant, ausgeführt und bestanden auf dem zusammengeführten Code:
  244 Python-Tests und 45 Frontend-Tests mit Testadaptern sowie Produktionsbuild.
- Für Lucas bleibt die vollständige Live-Abnahme der Gesprächsdynamik mit
  Blablador offen. Die Schnittstelle v0.3 behält dieselben Vertragsfelder.

## 03.12.2026 – Abnahmestand für Lucas auf GitHub

- `person-b/lange-gespraeche` auf Basis von `main` (`a1b597c`) enthält die längeren
  Gespräche, individuelle Abbrüche sowie zwölf auswählbare Personas einschließlich
  der zuletzt ergänzten PDF-Fälle. Lucas kann diesen Stand separat auschecken.
- Für die Abnahme sind ein vollständiger Dialog mit externem Anbieter und die
  Prüfung der kritischen Feedbackbelege in den neuen Fällen offen.

## 03.12.2026 – PDF-Abgleich für Szenario 1 und 2

- Lokal auf `person-b/lange-gespraeche`, abgeglichen mit `main` (`a1b597c`, PR #23).
  Quelle: „Personas Szenario 1 und 2 – Trainingsbot“, S. 2–13. Bernd Krause,
  Daniel Hoffmann, Julia Brandt und Martin Vogt als eigene Varianten ergänzt.
  Claudia Meier: 120.000 Euro und Todeszeitpunkt auf gezielte Nachfrage ergänzt.
  Thomas Richters Fallakte und Fachfrage entsprechen der Vorlage.
- Fallkonfiguration, Einzelfeedback-Rubriken, Web-Auswahl und Terminal-Demos
  ergänzt. Rechtsfragen bleiben Fallfragen für die zuständige Fachabteilung.
  Auswirkungen auf Lucas: vier neue Fälle in derselben Engine, kein neues Vertragsfeld.
- Geplant, ausgeführt und bestanden: 236 Python-Tests und 40 Frontend-Tests,
  Produktionsbuild sowie Browserprüfung mit lokalem Kundenmodell für alle vier
  PDF-Varianten. Geprüft sind auch die verdeckten Fakten, Einigung und kritische
  Zusagen. Live-Abnahme mit externem Anbieter steht aus.

## 03.12.2026 – Vier zusätzliche Bot-Personas

- Lokal auf `person-b/lange-gespraeche` ab `main` (`8752421`). Laura Fischer
  (unverheirateter Partner), Julia Weber (Kinder und Vertraulichkeit), Andreas Schmitt
  (geschäftlicher Zeitdruck) und Sandra Keller (Trauer und offene Nachweise) sind in
  beiden Modi als eigene Varianten auswählbar. Quelle: vier im Chat bereitgestellte
  fiktive Bot-Steckbriefe vom 03.12.2026.
- Fallkarten, Belegprüfung, Rubriken und Terminal-Demos ergänzt. Gezielte Nachfragen
  legen Zusatzfakten offen. Reservierte Angaben können nicht vor ihrer Freigabe über
  die Modellantwort in den Verlauf gelangen. Jede neue Persona hat eigene Warnungen,
  Abschiede und Verhaltensregeln. In der Web-App stehen auf den neuen Karten Initialen.
- Geplant, ausgeführt und bestanden: 233 Python-Tests und 32 Frontend-Tests,
  Produktionsbuild sowie Browserprüfung der vier neuen Karten und der Freigabe
  der Versicherungssummen (Desktop und Mobilbreite). Verwendung lokaler Kundensimulation
  und Testadapter für Anbieter. Externer Modelltest steht aus.
- Auswirkungen auf Lucas: vier neue Fallkonfigurationen in derselben Engine. Keine
  Änderung der Vertragsfelder. Die weiteren Falltests nutzen die vorhandene Demo-Regie.

## 03.12.2026 – Persona-spezifische Gesprächsabbrüche

- Lokal auf `person-b/lange-gespraeche`, mit `main` (`8752421`, PR #22) abgeglichen.
  `scenarios_v03.py` und `orchestrator_v03.py`: Eigener Abschied bei anhaltendem
  Stillstand nach zwei Warnstufen und bei offenem Anliegen am Rundenlimit. Richter
  legt ohne Fortschritt zuerst auf, Braun zuletzt. Fälle mit echter Klärung können
  bis Runde 12 laufen. Die individuellen Abschiede bei starker Eskalation bleiben.
- Geplant, ausgeführt und bestanden: 230 Python-Tests mit lokalem Kundenmodell
  und Testadaptern. HTTP-Tests prüfen die Abschiede aller vier Personas bei Stillstand,
  Eskalation und Rundenlimit sowie die späte Einigung. Im Browser mit lokalem
  Beispielmodell geprüft: Claudia legt im Training nach Runde 11 auf; in der
  Simulation ist ihr individueller Abschied in Runde 12 am Limit sichtbar.
- Auswirkungen auf Lucas: zusätzliche Abbruchregel im Orchestrator. Der externe
  Modelltest für die Warnstufen steht aus. Keine zusätzlichen API-Felder.

## 03.12.2026 – Längere Gespräche und Ungeduld je Persona

- Lokal auf `person-b/lange-gespraeche` ab `main` (`a4d13f4`). Vor der Änderung
  blieben alle vier Demo-Personas nach Runde 3 aktiv und endeten in Runde 6 am Limit.
  Die Demo-Fälle haben jetzt bis zu zwölf Runden, mit derselben Abschlusslogik.
- `scenarios_v03.py`, `orchestrator_v03.py` und `customer_v03.py` führen Ungeduld
  bei Stillstand in zwei Stufen. Richter reagiert am frühesten, Braun am
  spätesten. Die Fachlogik bleibt im Kern; den alten Hinweis auf sechs Runden in
  der Web-App ersetzt die Beschreibung der Text- und Spracheingabe.
- Geplant, ausgeführt und bestanden: 228 Python-Tests und 28 Frontend-Tests,
  Produktionsbuild und Browserprüfung mit lokalem Beispielkunden. HTTP-Tests
  decken alle vier Personas, drei Presets und beide Modi ab, einschließlich
  Klärung und Einigung in Runde 10. Die Browserläufe mit Claudia erreichten
  in Training und Simulation das reguläre Ende in Runde 12.
- Auswirkungen auf A: neue Regieanweisungen im Kunden-Agenten; Review von Lucas
  und Dialogtest mit einem externen Modell stehen aus. Schnittstelle v0.3 unverändert.

## 03.12.2026 – Live-Abnahme des Lernprofils und Reihenfolge der Übungstipps

- Lucas hat `person-b/gesamtfeedback-verlauf` auf `aad0dd7` live mit Blablador
  abgenommen. Einzelbewertungen, Verlauf, Zustimmung, Neuladen und Löschen stimmen.
- Für die Empfehlung zählt die letzte bewertbare Beobachtung pro
  Kriterium und Modus. Ältere Bewertungen bleiben im Verlauf und dienen als
  Entscheidung bei Gleichstand. Lucas' Beispiel empfiehlt jetzt „Anliegen klären“,
  während „Nächster Schritt“ in Training und Simulation als verbessert erscheint.
- Der Branch enthält `main` einschließlich PR #24 und #25. Bei einem bestätigten,
  wiederholbaren `MODEL_OUTPUT_INVALID` versucht die Web-App die Bewertung einmal
  automatisch erneut. Schlägt auch der Neuversuch fehl, ist ein manueller Versuch möglich.
- Für Richter gibt der Coach fallgeprüfte Formulierungsbeispiele. Er nennt die
  fehlende Angabe zur Rückenbehandlung erst, nachdem Richter sie im Dialog genannt hat.
- Geplant, ausgeführt und bestanden auf dem abgeglichenen Stand: 234 Python-Tests,
  37 Frontend-Tests mit Testadaptern und Produktionsbuild. Lucas' Bewertungskombination
  ist als Regressionstest abgedeckt und wurde auf dem vorigen Stand im Browser geprüft.
- Nächster Schritt für die Demo ist ein Richter-Durchlauf mit Blablador auf `main`.
  Die neue Korrektur ist mit Testadaptern verifiziert. Für Lucas' Gesprächslogik und
  das Speicherformat des Lernprofils sind keine Folgeänderungen erforderlich.

## 03.12.2026 – Gesamtfeedback mit Lernverlauf

- Branch `person-b/gesamtfeedback-verlauf` nach Abgleich mit `main` (`a1b597c`, PR #23)
  für die separate Abnahme auf GitHub.
- `evaluation_v03.py` verdichtet die vorhandenen Einzelbewertungen zu früheren
  und neueren Vergleichen je Modus und priorisiert aktuelle Übungsfelder.
  `OverallFeedbackScreen.tsx` zeigt die Entwicklung, Stichprobengrößen und
  Übungsschritte im vorhandenen Lernprofil nach Figma v6. Einwilligung,
  Löschbarkeit und gespeicherte Profildaten bleiben wie bisher.
- Geplant, ausgeführt und bestanden: 227 Python-Tests und 29 Frontend-Tests mit
  Testadaptern, Produktionsbuild und Browserprüfung mit vorbereiteten
  Profildaten und echter HTTP-Aggregation (1440 und 390 Pixel).
- Kein neuer Modellaufruf und keine Änderung am Gesprächsablauf von Lucas.
  Nächster Schritt: Abnahme des veröffentlichten Branchs.

## 03.12.2026 – Auswertung bei kritischen Befunden (PR #25)

- `person-a/auswertung-kritisch` nach PR #24 mit `main` abgeglichen. In der
  Web-Auswertung haben kritische Befunde Vorrang vor Lob. Die Überschrift
  „Hier lohnt sich Übung“ erscheint mit einem blauen Hinweissymbol.
- Prüfung auf dem PR-Stand: 231 Python-Tests mit Testadaptern, 34 Frontend-Tests
  und Produktionsbuild. Im Browser mit lokalem Testadapter zusätzlich die
  Gegenproben Daniel und Martin und einen positiven Kontrolllauf mit Claudia
  auf Basis von `person-b/lange-gespraeche` geprüft.
- Auswirkungen auf Lucas: Die Gegenproben aus der Live-Abnahme liefern eine
  konsistente Auswertungsanzeige. Die Abnahme der Gesprächsdynamik läuft separat.

## 03.12.2026 abends – Lucas (A): Vorschlag gegen Feedback-Abbruch (Bereich B, Review durch Pauline)

- Branch `fix/belege-filtern`, PR an Pauline. `evaluation_v03.py`:
  - (A) Ungültige Beleg-IDs (Kundenbeiträge, erfundene IDs) werden aussortiert statt den Bericht zu verwerfen.
    Bleibt kein gültiger Beleg, ist der Bericht weiterhin ungültig. „Keine Gelegenheit“ mit Beleg bleibt ungültig.
    Angezeigt werden nach wie vor nur bestätigte Servicebeiträge im Originaltext.
  - (B) Der Auftrag an den Bewertungs-Agenten nennt die erlaubten `evidence_ids` (nur Servicebeiträge).
  - Nach Review Pauline: Für **kritische Modellbefunde** bleibt die Prüfung streng (jede ungültige ID → ungültig,
    Neuversuch greift). Sonst könnte z. B. die Begrüßung allein als Beleg für eine zugesagte BU-Rente übrig bleiben.
- Tests: Python geplant/ausgeführt/bestanden **231/231** (5 neu in `test_belege_filtern.py`, Testadapter,
  davon 1 Regressionstest aus dem Review).
  Live (Blablador `alias-fast`): 4 von 4 Feedbacks zu `beneficiary_change` ohne Abbruch, 11–25 s (vorher 2 von 5 abgebrochen).
  Kleine Stichprobe.
- Auswirkungen auf B: Änderung der Belegprüfung braucht Paulines Zustimmung. Vertrag unverändert.

## 03.12.2026 abends – Lucas (A): Live-Test mit Blablador-Key

- Branch `person-a/live-test` (von `main` = `8752421`), noch nicht committet.
- **Messung** (Blablador `alias-fast`, 18 Durchläufe über die HTTP-Schicht + 2 im Browser, je 3 Runden, Schwierigkeit mittel):
  Kundenrunde **3–7 s** (Mittel ≈ 4,5 s; im Browser bis 20 s, als parallel gemessen wurde), Feedback
  (Bewertung + Coach) **21–37 s**. Das Ausweichmodell wurde nur einmal gebraucht (Bewertung: 40 s Timeout → `alias-qwen38-quick` 90 s Timeout
  → `MODEL_UNAVAILABLE` nach 130 s, `retryable`).
  → **Stufe 2 (ElevenLabs) nicht sinnvoll**: Die Runde liegt schon ohne Stimme über den geforderten 2–3 s.
- **Live geprüft, in Ordnung:** Servicekraft eröffnet, „denkt nach“ sofort sichtbar; Antworten 1–3 Sätze, fallpassend;
  Markierungen sichtbar und nicht vorgelesen (wie entschieden); Vorlesen in der Simulation läuft („spricht“); Eskalation
  nach Beleidigungen → „hat aufgelegt“ (17c) → Feedback; Belege (Runde + Zitat), kritischer Befund (Engel: Fristzusage),
  Coach-Tipp, „nicht bewertbar“-Zeile; Gesamtfeedback (B) zählt Training/Simulation korrekt.
- **Behoben:** Die Auswertung zeigte immer „Gut gemacht!“, auch bei „0 von 3 Kriterien gezeigt“ nach Eskalation. Neu
  `frontend/src/screens/summaryTitle.ts`: Überschrift nach Stufen („Gut gemacht!“ / „Gute Ansätze“ / „Hier lohnt sich
  Übung“ / neutral). Entscheidung Lucas. Abweichung vom festen Figma-Text.
- **Offen (B, Pauline):** In 2 von 5 Feedbacks zu `beneficiary_change` kam `MODEL_OUTPUT_INVALID`
  („Beleg verweist nicht auf einen bestätigten Servicebeitrag“, `evaluation_v03.py` `evidence()`): Das Modell zitiert
  eine ID, die nicht zu `trainee` gehört. Der ganze Bericht wird verworfen; „Erneut versuchen“ hilft. Vorschlag:
  einmal automatisch neu bewerten oder ungültige IDs verwerfen, wenn das Kriterium danach noch belegt ist. Nicht geändert,
  weil Bereich B und Belegregel.
- Beobachtungen ohne Änderung: `*schluchzt*` auch in nüchternen Momenten (Heinrich, mittel); Kunde erfindet teils
  Vertragsnummern („123456789“).
- Tests: Vitest geplant/ausgeführt/bestanden **32/32** (4 neu), Build ok. Python nicht erneut ausgeführt (keine
  Backend-Änderung). Live-Prüfung mit Blablador `alias-fast` siehe oben.
- Noch durch Lucas am Laptop: Mikrofon mit echtem Modell, Klang der Browser-Stimme.
- Auswirkungen auf B: Befund `MODEL_OUTPUT_INVALID` oben; Streamlit unverändert.

## 03.12.2026 spätnachmittags – Lucas (A): Mikrofon live bestätigt, Übergabe Live-Test

- PR #21 (Startseite, Feedback-Meldung ohne Key) gemergt; `main` = `a4d13f4`.
- Live geprüft (Lucas, Laptop, Chrome/Edge): Spracheingabe über das Mikrofon funktioniert.
- Nächster Schritt: vollständiger Durchlauf mit Blablador-Key (Feedback, Antwortzeiten), siehe
  [handover/UEBERGABE_2026-12-03_Live-Test.md](handover/UEBERGABE_2026-12-03_Live-Test.md).


## 03.12.2026 nachmittags – Lucas (A): Startseite, klare Meldung bei Feedback ohne Key

- Branch `person-a/api-v03` (PR #21, mit `main` nach PR #20 abgeglichen). Neu `frontend/src/screens/StartScreen.tsx` (Figma 05 reduziert,
  siehe DECISIONS.md), Navigation „Start“/„Szenarien“/„Lernprofil“ (mit Paulines Lernprofil zusammengeführt).
- Feedback „funktioniert nicht“: Ursache war kein Modell-Key im Backend (lokaler Beispielkunde). `api_v03.py`
  meldet beim Feedback jetzt „Feedback nicht verfügbar: BLABLADOR_API_KEY … nicht eingerichtet“ mit
  `retryable = false`; das Frontend zeigt dann keinen Neuversuch-Knopf. `docs/API.md` ergänzt.
  Für echtes Feedback Key setzen (README) und Backend neu starten.
- Tests: Python `test_api_v03` 22/22 (1 neu), Vitest 23/23 (Startseite, Feedback ohne Key).
- Auswirkungen auf B: keine (Streamlit unverändert).

## 03.12.2026 – Web-App abgeglichen, Servicekraft eröffnet das Gespräch

- `person-b/webapp-gespraechsdynamik` mit `main` (`06053b1`, einschließlich PR #19)
  abgeglichen. Der Sprachmodus mit Mikrofon-Dauerbetrieb bleibt verfügbar. In Training
  und Simulation startet die Sitzung mit leerem Verlauf. Die Web-App fordert die
  Servicekraft zur Begrüßung und Vorstellung auf. Erst der erste Servicebeitrag
  löst eine Kundenantwort aus. Der Orchestrator sorgt für dieselbe Reihenfolge
  in Web-App, Streamlit und Terminal-Demo. Die Sitzungsschnittstelle hat dieselben Felder.
- Geplant, ausgeführt und bestanden: 225 Python-Tests mit Testadaptern, 27 Frontend-Tests,
  Produktionsbuild und Browserprüfung mit lokalem Kundenmodell im Training und in der Simulation.
- Laut Rückmeldung ist Lucas' Live-Abnahme des Web-App-Stands `4671f2c` erfolgreich.
  PR #11 wurde zuerst in `main` übernommen (`d511903`). Beim anschließenden Abgleich
  der Web-App trat nur hier ein Konflikt auf. Beide Einträge bleiben erhalten.
- Auf dem gemeinsamen Stand geplant, ausgeführt und bestanden: 225 Python-Tests
  mit lokalen Modelladaptern, 27 Frontend-Tests und Produktionsbuild.

## 03.12.2026 – Bewertungsregeln in PR #11 aktualisiert

- PR #11 mit `main` (`06053b1`) abgeglichen. Pflichtfeld `critical_findings`, die
  Rubriken für Richter und Engel sowie die aktuelle Streamlit- und Coach-Prüfung
  zusammengeführt. Kein Vertragswechsel.
- Geplant, ausgeführt und bestanden: 212 Python-Tests mit Modelladaptern, einschließlich
  der Kontrollen für fehlende, leere und belegte Befunde. Live-Prüfung mit Anbieter offen.

## 03.12.2026 mittags – Lucas (A): Mikrofon im Dauerbetrieb mit Auto-Senden

- Branch `person-a/api-v03`, noch nicht committet. `frontend/src/voice/useVoice.ts`: Mikrofon bleibt nach
  einem Klick an, sendet nach 1,5 s Sprechpause automatisch, ruht während Kundenantwort/Vorlesen/Dialog
  und hört danach weiter zu; Aus nur per Klick. Knopf: an = Figma 13 (blau), aus = Figma 13c (stumm).
  W9 geändert (ENTSCHEIDUNGEN_FRONTEND.md, DECISIONS.md, README).
- Vorher: PR #17 (Layout + Sprachmodus) und #18 (Startdatei) gemergt.
- Tests: Vitest 22/22 (Mikrofon-Test auf Auto-Senden und Weiterhören umgestellt). Echte Erkennung nur
  manuell in Chrome/Edge prüfbar.
- Auswirkungen auf B: keine.


## 03.12.2026 – Lucas (A): Sprachmodus Stufe 1 im Web-Frontend, bildschirmfüllendes Layout

- Branch `person-a/api-v03` (PR #15). Neu `frontend/src/voice/` (`speech.ts`, `useVoice.ts`): Mikrofon füllt
  das Antwortfeld (Figma 13/13c), Vorlesen per Browser-Stimme mit Tonlage aus Markierungen, Zustände
  „hört zu“/„denkt nach“/„spricht“, Datenschutzhinweis vor der ersten Aufnahme. Entscheidung siehe
  [DECISIONS.md](DECISIONS.md) (03.12.). Vorher: Layout skaliert mit der Fenstergröße (`uiScale.ts`).
- Tests: Vitest 22/22 (7 neu: Markierungen, Stimmenwahl, Erkennung, Mikrofon-Ablauf, fehlende Erkennung).
  Kein Backend-Test nötig (keine Backend-Änderung). Echte Spracherkennung/-ausgabe nur manuell prüfbar.
- Nächster Schritt: Live-Test mit Mikrofon in Chrome/Edge; optional Stufe 2 (ElevenLabs über API-Schicht).
- Auswirkungen auf B: keine.

## 03.12.2026 – Kundenreaktion bei Beleidigungen und variable Informationslast

- `person-b/webapp-gespraechsdynamik` basiert auf dem Abnahmestand `6899140`. Eindeutig
  an die Kundenperson gerichtete Beleidigungen erhöhen den Ärger und senken Vertrauen.
  Unterhalb der Eskalationsschwelle setzt die Persona eine Grenze. Auf Stufe 5 gilt die
  Auflegeregel der vier Demo-Fälle. Zitierte und klar verneinte Formulierungen sollen
  keine Eskalation auslösen. Keine zusätzlichen Kundenmodellaufrufe und kein Vertragswechsel.
- Der Kunden-Agent unterscheidet die Informationslast deutlicher. Bei hoher Last bekommen
  die vier Personas unterschiedliche Spielanweisungen. Bekannte Nebenaspekte können
  gelegentlich ablenken. Gezielte Rückfragen führen zurück zum Thema. Verdeckte Fakten
  bleiben bis zur regulären Freigabe geschützt.
- Geplant, ausgeführt und bestanden: 225 Python-Tests mit lokalen Modelladaptern. Damit
  geprüft sind Erkennung, Deeskalation, Auflegen und der übergebene Modellkontext.
  Für A offen: Live-Test der Antwortvariation. Ein separater, einmaliger Systemhinweis
  im Training ist ein Vorschlag. Anzeige und Sitzungsvertrag vor Umsetzung gemeinsam
  abstimmen. Lernprofil und Trainingsfokus fließen hier noch nicht in die Eingabe ein.
- Der neuere Sprachmodus aus PR #17 liegt auf `main` und wird beim späteren
  Zusammenführen mit diesem Arbeitsstand geprüft.

## 03.12.2026 – Web-App mit main nach PR #16 abgeglichen

- `person-b/webapp-figma-abgleich` mit `main` (`b9cbbcb`) zusammengeführt. Fünf Konflikte
  in `App.test.tsx`, `ui.tsx`, `personas.ts`, `SessionScreen.tsx` und `session.css` gelöst.
  Die Simulation verwendet Lucas’ Atemkreis und Hintergrund. Persona-Namen, freiwilliges
  Feedback beim Auflegen, Neuversuch, Gesamtfeedback und Lernprofil bleiben im gemeinsamen Stand.
- Tests geplant, ausgeführt und bestanden: 221 Python-Tests und 18 Frontend-Tests mit
  Testadaptern, Produktionsbuild und Chromium bei 1440 × 900 und 390 × 844 mit API-Testdaten.
  Die Browserläufe prüften Training, Simulation, Abschluss, Auswertung und Lernprofil.
- Vor Merge nach `main`: Lucas prüft Windows-Start, einen Dialog samt Feedback mit echtem
  Modell, Simulation, Auflegen, Neuversuch und Lernprofil. Kein Vertragswechsel. PR #11
  ist ein separater Abgleich.

## 02.12.2026 – Vorabnahme: Gesprächsende und Wiederholung in der Web-App

- Auf `person-b/webapp-figma-abgleich` zuerst acht freie Dialogverläufe mit lokalem
  Beispielmodell gespielt. Alle vier Fälle erreichen per passendem Vorschlag die Einigung
  und legen bei Eskalation auf. Heinrich und Markus bleiben in den zusätzlich geprüften
  Grenzfällen im Gespräch. Korrigiert: vorangestellte Rückrufzeit und umgangssprachliche
  Wiederanforderung von Unterlagen bei Claudia, „Widerruflich heißt …“ bei Heinrich.
- Danach Web-App mit Vite, FastAPI und Chromium unter Linux gestartet. Modellfehler einmal
  im Kunden-Testadapter ausgelöst, dann manuell und automatisch wiederholt. Beide Versuche
  verwenden dieselbe Anfrage-ID, bestätigen genau einen Servicebeitrag und leeren das Textfeld.
  Der Browser prüfte zusätzlich, dass ein Replay dieselbe Sitzung zurückgibt. Korrigiert:
  Die Gesprächsuhr startet den Countdown nicht mehr neu.
- Tests geplant, ausgeführt und bestanden: 221 Python-Tests, 18 Frontend-Tests,
  Produktionsbuild sowie die lokalen Dialog- und Browserprüfungen. Diese Umgebung stellte
  keinen Modellzugang bereit. Live-Anbieter und `start_webapp.bat` unter Windows stehen
  für die gemeinsame Abnahme aus. Kein Vertragswechsel für A.

## 02.12.2026 – Gesprächsende nach den vier Persona-Steckbriefen

- Auf `person-b/webapp-figma-abgleich` beendet der Orchestrator die vier Demo-Fälle bei
  Stufe 5 mit dem jeweiligen Abschlusssatz, ohne weiteren Kunden-Modellaufruf. Die Auslöser
  richten sich nach den Steckbriefen (S. 4, 6, 8, 10): Abwiegeln oder erneute Anforderung
  bei Claudia, Rechtfertigung oder unerklärter Jargon bei Richter, Überforderung durch
  Jargon oder Ungeduld bei Braun, aufdringliche Nachfragen oder eine Auszahlungszusage
  bei Engel. Mustererkennung ist vorläufig. Der bestehende Endgrund `escalation` und der
  freiwillige Feedbackabruf bleiben erhalten. Die Web-App zeigt beim Auflegen die Persona.
- Geplant und ausgeführt: Python-Suite und Frontend-Suite mit Testadaptern, Produktionsbuild.
  Bestanden: 220 Python-Tests und 18 Frontend-Tests sowie TypeScript-/Vite-Build.
  Die Tests prüfen alle vier personaabhängigen Eskalationen und den freiwilligen Feedbackabruf.
  Live-Abnahme offen. Für A ist keine Vertragsänderung nötig.
- Vorschlag für die Arbeit an Varianten: Pro Fallakte ein primäres Übungsziel (Empathie,
  Anliegen klären oder nächster Schritt), stimmige Fakten und Hinweisregeln, einen
  überprüfbaren guten Abschluss, Eskalationssignale und je einen positiven und negativen
  Testdialog festhalten. Ein späterer Vorschlag im freiwilligen Lernprofil kann an den
  bereits ermittelten Übungsfokus anknüpfen. „Keine Gelegenheit“ bleibt bei der Ermittlung
  des Übungsfokus unberücksichtigt. Auswahlmechanik und neue Fallakten sind noch offen.

## 02.12.2026 – Pauline (B): Vier Szenarien mit auswählbaren Kundenpersonas

- Auf `person-b/webapp-figma-abgleich` zeigen die vier Szenariokarten und das Briefing die
  zugehörige Persona aus der [Persona-Unterlage](lecture/2026_Use%20Case%203%20-%20Personas.pdf),
  S. 3–10: Claudia Meier, Thomas Richter, Heinrich Braun und Markus Engel. Die Karten
  wählen jeweils die vorhandene Fall-Persona-Kombination. Die API-IDs bleiben unverändert.
- Figma v6, Frames 06, 07d, 08d und 13e: „Neue Variante“ behält Thema und Schwierigkeit bei
  und zeigt am Beispiel Klaus Wagner eine andere Person, ein anderes Anliegen und einen
  anderen Gesprächsverlauf. Vorschlag für die Abstimmung mit A: Bei vier Themen bleiben
  und je Thema zunächst wenige fachlich geprüfte Varianten mit stimmigen Angaben und
  passenden Bewertungsregeln anbieten. Das freiwillige Lernprofil kann Variante oder
  Übungsfokus empfehlen. Der Personenname allein ändert keinen Fall.
- Geplant und ausgeführt: Backend- und Frontend-Suite, Build und Browser-Ablauf mit
  Testadaptern. Bestanden: 217 Python-Tests, 17 Frontend-Tests und Produktionsbuild.
  API- und Web-Tests decken den Start aller vier Fälle ab. Live-Abnahme mit Modellanbieter offen.
  Für Varianten sind Fallakte, Hinweise und Rubrik mit A und B abzustimmen.

## 02.12.2026 – Pauline (B): Visueller Abgleich mit den Figma-Frames

- Auf `person-b/webapp-figma-abgleich` die Figma-Seite „v6 – Hackathon“ (`278:2054`)
  lesend geprüft. Verglichen: Szenario (06), Briefing (08/08b), Profil (11/11b),
  Training/Simulation (13/14), Beenden (17), Laden und Auswertung (18/19).
- Web-App: Sparten und Trauerfallhinweise in den Karten, Sparte im Briefing,
  „Mein Fortschritt“ im Auswertungskopf, Profilverwaltung rechts, Warnsymbol im
  Bestätigungsdialog, Ladeanzeige ohne geschätzten Fortschrittswert und kompakter
  Gesprächsaufbau am Handy. Fallwahl, freiwilliges Feedback und lokale Einwilligung
  laufen weiter über die bestehenden Aufrufe. Keine Vertragsänderung für A.
- Offen: Die Figma-Asset-URLs liefern in der Ausführungsumgebung HTTP 403. Die grafische
  Atemkreis- und Hintergrundvariante für die Simulation sowie weitere Grafikdetails
  sind deshalb nicht übernommen. Figma selbst wurde ausschließlich gelesen.
- Tests geplant: Frontend-Suite, Build und Chromium mit API-Testdaten. Ausgeführt und
  bestanden: 13 Frontend-Tests, TypeScript/Vite-Build und Browser-Durchlauf bei
  1440 × 900 und 390 × 844. Live-Abnahme mit Modellanbieter steht aus.

## 02.12.2026 – Pauline (B): Web-Oberfläche mit Figma v6 abgeglichen

- Branch `person-b/webapp-figma-abgleich` baut auf dem Lernprofil (`70a39b9`) auf. Grundlage
  sind der versionierte Abgleich für Figma-Seite `278:2054` und die Entscheidungen W2–W4.
  Falltitel, Schwierigkeitsstufen und Modus heißen in der Web-App wie in Figma. Die
  Fall-, Modus- und Preset-IDs sowie die Serverantworten bleiben gleich.
- Training zeigt Leitfaden und Verlauf. Simulation zeigt die letzte Kundenäußerung und
  behält Texteingabe und freiwilliges Feedback. Lernprofil ist über die schmale Navigation
  erreichbar und verwendet zum Löschen den vorhandenen Figma-Dialog. Auf schmalen
  Bildschirmen ordnet sich die Navigation horizontal an.
- Tests geplant: Frontend-Suite und Produktionsbuild. Ausgeführt und bestanden: 13
  Frontend-Tests mit simulierten API-Antworten, TypeScript-/Vite-Build. Für A gibt es keine
  Vertrags- oder Backendänderung.
- Offen: Direkter visueller Vergleich. Der Browser konnte den Prototyp wegen eines
  Verbindungs-/Zugriffsfehlers nicht laden. Für die Abnahme sind Exporte mindestens der
  Frames 06, 08/08b, 11/11b, 13/14, 17 und 19 hilfreich. Weitere Mockup-Funktionen richten
  sich nach der Projektabgrenzung in `FRONTEND_ABGLEICH.md`.

## 02.12.2026 – Pauline (B): Freiwilliges Lernprofil und Abgleich zur Web-Abnahme

- `person-b/webapp-lernprofil` baut auf dem Gesamtfeedback (`55f1ede`) auf. In der
  Szenarioauswahl lässt sich das Lernprofil freiwillig aktivieren, nach einem Neustart öffnen
  und samt Einwilligung löschen. Die Web-App nutzt dafür den vorhandenen Endpunkt für
  Gesamtfeedback. Details zum Browser-Speicher in [DECISIONS.md](DECISIONS.md).
- Im Gesamtfeedback und im Lernprofil steht, wie sich Übungsfokus und Stärken ergeben.
  Die versionierte Fallrubrik in `wissen/synthetisch_v03.json` operationalisiert Empathie,
  Anliegenklärung und nächsten Schritt. Die Einzelauswertung enthält Originalzitate der
  Servicekraft. Schwierigkeit und emotionale Reaktion sind getrennt von der Bewertung.
- Für A und B bei der Live-Abnahme: Bei Claudia in derselben Schwierigkeit offene Klärungsfrage,
  konkrete empathische Anerkennung und Abwiegeln vergleichen. Die Regie führt Ärger und
  Vertrauen getrennt; Klärung kann Vertrauen erhöhen, obwohl Ärger gleich bleibt. Aktuell
  arbeiten die Regeln mit Formulierungsmustern. „Sie müssen eben warten“ wurde im
  Regeltest beispielsweise nicht als Abwiegeln erkannt. Sorge oder Trauer sind kein separater
  dynamischer Zustand und die Wirkung im Kundentext hängt noch vom Modell ab.
- Gemeinsam zu prüfen: Übung ohne Lernprofil bewerten, Lernprofil aktivieren, danach eine
  Übung bewerten und die Seite neu laden. Lernprofil muss die neue Bewertung noch zeigen,
  Gesamtfeedback startet leer. Nach Löschen ist das Profil leer und wieder deaktiviert.
  Der Orchestrator- und Sitzungsvertrag ist unverändert. Mehrdimensionale Emotionsregeln
  und die live hörbare bzw. lesbare Reaktion mit Person A abstimmen.
- Tests geplant: Python-Suite und Web-App-Abläufe. Ausgeführt und bestanden: 216 Python-Tests
  mit Testadaptern, 12 Frontend-Tests mit simuliertem Backend, TypeScript-/Vite-Build.
  Die Live-Abnahme mit Modellanbieter steht aus.

## 02.12.2026 – Pauline (B): Gesamtfeedback im Web-Frontend

- Branch `person-b/webapp-gesamtfeedback` auf Basis von `main` (`c42dc76`). In der Fallauswahl und der Einzelauswertung führt „Gesamtfeedback“ zur Übersicht für den aktuellen Besuch.
- `frontend/src/state/useTraining.ts` sammelt nur Kriterienbewertungen abgeschlossener Übungen mit freiwillig abgerufenem Feedback, einmal je Sitzung. „Neue Übung“ behält die Bewertungen bis zum Neuladen der Seite.
- `POST /api/v03/overall-feedback` fasst Training und Simulation in `evaluation_v03.py` deterministisch zusammen. Gesprächsbeiträge und Belegzitate bleiben außerhalb der Übersicht. Der Endpunkt braucht keinen weiteren Modellaufruf. Für Person A gibt es keine Änderung am Orchestrator- oder Sitzungsvertrag.
- Tests ausgeführt und bestanden: 215 Python-Tests mit Testadaptern, 11 Frontend-Tests mit simuliertem Backend, TypeScript-/Vite-Build. Offen: Live-Abnahme der Web-App mit Modellanbieter. Ein dauerhaftes, freiwilliges Lernprofil ist ein eigener Folgeschritt.

## 02.12.2026 spät – Lucas (A): Web-Frontend `frontend/` (React + Vite + TS) nach Figma v6

- Branch `person-a/api-v03`, **nicht committet**. Neu: `frontend/` mit API-Client (`src/api`), Regeln für
  `request_id` (`src/state/requests.ts`), Ablauf-Hook `useTraining`, Screens Fallwahl (06), Briefing (08),
  Gespräch mit Beenden-/Fehlerdialog (13/15), Ladekarte (18) und Auswertung (19); Assets aus Figma in
  `src/assets/figma/`. `.claude/launch.json` startet `api-lokal` (Port 8000, `API_LOCAL_CUSTOMER=1`) und `frontend` (5173).
- Umgesetzt nach W1–W14: Beenden mit/ohne Feedback + Abbruch + „Weiter üben“ (W5), ein Auto-Neuversuch nach 10 s (W6),
  Programmstufen im Balkenlayout (W7), ehrliche Ladetexte (W8), Textfeld unten (W9), „Gut gemacht!“ (W11),
  Datenschutztext (W13), Ergebniszeile (W14). Gruppe C bewusst weggelassen; Persona-Bilder auf Karten/Bühne sind
  reine Anzeigedaten (`src/personas.ts`, Teil von C10 → **bitte bestätigen**).
- Tests: Vitest geplant/ausgeführt/bestanden 11/11 (Client, request_id, Ablauf mit nachgebildetem Backend);
  Python 212/212 unverändert. Browser: gegen `api_v03` mit lokalem Kunden Start → Runde → Beenden → Feedback-Fehler
  (kein Key) ok; Auswertung mit Beispiel-Bewerter (nur Scratch, nicht im Repo) ok; Abbruch, Erneut üben, Testing ok.
- 03.12.: Frames nachgezogen – Beenden-Dialog 17/17b (plus „ohne Feedback“/Abbruch nach W5), „… hat aufgelegt“
  17c bei `end_reason = escalation` (Feedback freiwillig), Briefing 08b (Icon), Testing-Ansicht nach 14 (Atem-Kreis,
  letzte Äußerung, kein Verlauf/Avatar). Vitest 13/13 (2 neu); Browser: 08b, 14, 17b geprüft, 17c nur per Test.
- Nächster Schritt: Commit/PR auf Auftrag; Sprachmodus Stufe 1 (Mikrofon füllt Textfeld); Anzeigenamen W2–W4 mit Pauline;
  README „So starten“. Live-Test mit Blablador-Key steht aus.

## 02.12.2026 abends – Lucas (A): HTTP-Schicht `api_v03.py` für das Web-Frontend

- Branch `person-a/api-v03` (Basis `origin/main` 45d3997, noch nicht committet): neu `api_v03.py`
  (FastAPI, Endpunkte 1:1 nach `docs/API.md`, ein Orchestrator je Fall, Routing-Abgleich, Fehlerformat
  `error`/`current`, Key nur aus der Umgebung, `API_LOCAL_CUSTOMER`, CORS) und `test_api_v03.py`.
  `scenarios_v03.TRAINING_MODE_LABELS` (Anzeigenamen der Modi für `/options`), `httpx` in `requirements.txt`.
- Entscheidungen: Web-Frontend nach Figma v6 mit React + FastAPI ([DECISIONS.md](DECISIONS.md)),
  Widersprüche W1–W14 in [ENTSCHEIDUNGEN_FRONTEND.md](ENTSCHEIDUNGEN_FRONTEND.md), Abgleich in
  [FRONTEND_ABGLEICH.md](FRONTEND_ABGLEICH.md). Figma-Link in CLAUDE.md/AGENTS.md auf v6.
- Backup vor dem Umbau: lokaler Tag `backup/backend-2026-12-02` (= 45d3997), Bundle/ZIP unter
  `Documents/ISE_UseCase_3_Backup_2026-12-02` (191/191 Tests in der entpackten Kopie).
- Tests (Testadapter, ohne Netz): geplant gesamte Suite; vorher 191/191; nachher 212/212 (21 neu in
  `test_api_v03.py`). Live: `uvicorn` mit `API_LOCAL_CUSTOMER=1`, Optionen → Start → Runde → Verwerfen ok.
- Nächster Schritt: `frontend/` (Vite + React + TS) nach Plan in FRONTEND_ABGLEICH.md, Abschnitt 6;
  Anzeigenamen W2–W4 (Schwierigkeit, „Simulation“, Falltitel) in `scenarios_v03.py`.
- Auswirkungen auf B: W2–W4 ändern Anzeigenamen in Streamlit und Titel in B-Tests → Abstimmung Pauline.

## 02.12.2026 abends – Gesamtstand und nächste Schritte (Lucas, A)

**Auf `main` (`a6cb251`, seit PR #14 `45d3997`):** vier Allianz-Fälle (Claudia, Richter, Heinrich, Engel) mit Fallakten,
Fachfragen und Rubriken; drei LLM-Agenten (Kunde, Bewertung, Coach), deterministische Regie im
Orchestrator; Blablador (mit Ausweichmodell) und Groq; Sprachmodus (ElevenLabs, noch nie live
getestet); Streamlit mit Key-Eingabe. Tests auf `main`: 191/191 (Testadapter, ohne Netz).

**Offene PRs:** #11 (Pauline) „Bewertung bei Richter und Engel absichern“.

**Mit dem Team zu klären (noch keine Entscheidung):** Konsistenz der Modellantworten.
- Befund: Python-Ebene ist konsistent (ein Fall je Sitzung, freigegebene Fakten bleiben, Hinweis
  und Fachfrage nur einmal). Formulierung und Inhalt der Modellantworten sind nicht garantiert
  gleich; es ist keine `temperature` gesetzt; Kundenantworten werden nicht auf erfundene Zahlen
  geprüft (live einmal „Geld kommt noch diese Woche“).
- Vorschläge: (1) niedrige `temperature` (Kunde/Coach ~0,3, Bewertung ~0,1), (2) Zahlenprüfung
  der Kundenantworten gegen freigegebene Fakten und Verlauf, (3) Regressionstest „dieselbe Frage
  dreimal“ für alle vier Fälle.

**Nächste Schritte bis Abgabe Fr 04.12., 11:45:**
1. Live-Test Text (Blablador/Groq): Richter und Engel glaubwürdig? Erkennt der Bewertungs-Agent
   die Modellregeln? Passen die Coach-Tipps?
2. ElevenLabs-Hörtest (Voice-ID, Tonlage-Anweisungen), Sprachmodus in Streamlit mit Mikrofon.
3. Sprachmodus-Plan Aufgabe 4: Audiodateien für Testgespräche, README „So testen Sie“,
   DECISIONS-Eintrag zum Sprachmodus (Markierungen statt `customer_mood`).
4. Abgabepflichten: Autorenangaben im Code, Systeminfo-Skript aus ILIAS, Bildschirmvideo.
5. `docs/API.md` am 02.12. auf Stand gebracht (Anbieter, Zeitverhalten, vier Fälle);
   `api_v03.py` seit 02.12. abends umgesetzt (siehe oben).

## 02.12.2026 – Live-Abnahme für den aktuellen Streamlit-Stand vorbereitet

- Der Feedback-Fix auf `person-b/feedback-absichern` umfasst Bewertungs-Agent und Coach. Die [Live-Abnahme](ABNAHME.md#live-abnahme-auf-dem-aktuellen-main) enthält Windows-Start, alle vier Demo-Fälle, beide Textanbieter, reguläre und kritische Kontrollen, Fehler und Wiederholung, Sitzungswechsel sowie Mikrofon und Vorlesen.
- Tests geplant / ausgeführt / bestanden: 191 / 191 / 191 mit Streamlit AppTest und lokalen Testadaptern. A und B führen die Live-Abnahme mit dem neuesten `main`-Commit durch. Die Prüfungen, die PR #11 voraussetzen, bleiben bis zu dessen Merge ausstehend.

## 02.12.2026 – Feedback-Fix mit dem Coach-Agenten abgeglichen

- Auf `person-b/feedback-absichern` sind die Konflikte mit `main` (`a6cb251`, Coach-Agent aus PR #12) aufgelöst. Bewertungs-Agent und Coach verlangen deutsche Texte und teilen für Claudia die Vorgabe zur Rückrufzeit bei offener Auszahlung. Eine erkennbare Empfehlung zur Auszahlungsfrist in einem Coach-Tipp oder Beispiel wird verworfen. Die Bewertung bleibt in diesem Fall abrufbar.
- Tests geplant / ausgeführt / bestanden: 191 / 191 / 191 (Streamlit AppTest und lokale Testadapter, ohne echte Anbieter). Geprüft sind die deutsche Sprachvorgabe, das zulässige Rückrufbeispiel, die abgelehnte Zahlungsfrist im Tipp und im Beispiel sowie der flüchtige Verlauf.
- Offen für A und B: die Sprache und fachliche Qualität von Bewertung und Coach bei der Live-Abnahme prüfen. PR #11 bleibt eine separate Änderung für Richter und Engel.

## 02.12.2026 – Feedback und flüchtigen Gesprächsverlauf geprüft

- Auf `person-b/feedback-absichern` fordert der Bewertungs-Agent alle Freitextfelder auf Deutsch an. Für Claudia gelten getrennte Vorgaben zur Rückrufzeit, offenen Auszahlung und zeitlichen Reihenfolge. Der Validator fängt die im Live-Test beobachtete Empfehlung einer Auszahlungsfrist in Verbesserungen und Übungsschritt ab.
- Tests geplant / ausgeführt / bestanden: 155 / 155 / 155 (Streamlit AppTest und lokale Testadapter, ohne echte Anbieteraufrufe). Die Integration prüft für beide Fälle und Anbieter, dass der Agent frühere Beiträge erhält und die nächste Übung ohne alten Verlauf oder alten Hinweis beginnt.
- Review PR #9 auf `bd91373`: 10 / 10 / 10 gezielte Falltests bestanden. Zwei zusätzliche Gegenproben geben zu viele Fakten frei: Claudias Hausrate bei einer Frage nach der Auszahlungshöhe, Heinrichs Angaben zur Enkelin bei einer Frage zur Widerruflichkeit. Für A sind engere Fragemuster und Negativtests offen.
- Als Nächstes das Feedback mit echten Anbietern erneut prüfen. Vorschlag für das spätere freiwillige Lernprofil: nach Einwilligung nur Kriterien-ID und Bewertungsstufe speichern, daraus einen Übungsfokus ableiten und das Profil löschbar machen. Die Umsetzung folgt nach Textabnahme und HTTP-Schicht. Der Vertrag v0.3 bleibt unverändert.
## 02.12.2026 – PR #11 mit dem Coach-Agenten abgeglichen

- Auf `person-b/pr9-bewertung` verlangt der Bewertungs-Agent für Richter und Engel das Feld `critical_findings`. Eine ausdrücklich leere Liste ist zulässig. Fehlt das Feld, kann Streamlit das Feedback erneut anfordern. Die Rubriken `richter-bu-0.2` und `engel-pruefung-0.2` präzisieren, was im Text belegt werden kann und welche Erklärung oder Weiterleitung noch keine Zusage ist.
- PR #11 ist mit `main` (`a6cb251`, Coach-Agent aus PR #12) abgeglichen. Der Testbericht für den Coach enthält eine ausdrücklich leere Befundliste. Die Auswertung des Pflichtfelds sowie die Coach-Pipeline behalten ihre bisherige Logik.
- Tests geplant / ausgeführt / bestanden: 188 / 188 / 188 (Streamlit AppTest und lokale Testadapter, ohne echte Anbieter). Offen für A und B: [kritische Modellbefunde und Coach-Tipps live prüfen](ABNAHME.md#kritische-modellbefunde-bei-richter-und-engel). Die Prüfung der Fragemuster für Claudia und Heinrich sowie die Arbeiten auf `person-b/feedback-absichern` sind separate Aufgaben.

## 02.12.2026 – Lucas (A): Coach-Agent

- Gemergt über PR #12 (`a6cb251`), Branch `person-a/coach-agent`: neu `coach_v03.py`
  (Fokus, Coach-Aufruf, harte Prüfung, `evaluate_and_coach`), `contract_v03.Coaching` und
  `Feedback.coaching` (additiv), `validate_feedback` setzt `coaching: None`, `core_factory` nutzt die
  Coach-Pipeline, Streamlit-Abschnitt „Coach: Übungstipp“ (B-Datei, Review Pauline).
- Tests (Testadapter, ohne Netz): geplant gesamte Suite; vorher 175/175; nachher 188/188
  (12 in `test_coach_v03.py`, 1 Streamlit-Test; `test_core_factory` auf `evaluation_model` angepasst).
- Offen: Live-Test der Coach-Tipps; Coach während des Gesprächs nicht umgesetzt.

## 02.12.2026 – Lucas (A): Szenarien Thomas Richter und Markus Engel

- Branch `person-a/fallakten` (PR #9, Commit 3b2f115):
  - `scenarios_v03.py`: `bu_rejection` (Richter) und `suspected_fraud` (Engel) nach Persona-Unterlage
    S. 5–6 und 9–10, neu `calming_words`; `DEMO_SCENARIO_IDS` mit vier Fällen.
  - `demo_v03.py`: Demo-Beiträge für beide Fälle (Einigung mit lokalem Modell).
  - `wissen/synthetisch_v03.json`: Profile `richter-bu-0.1`, `engel-pruefung-0.1` (Entwurf, Review B).
  - `evaluation_v03.py`: Modellregeln in `CRITICAL_RULES` (`source`, `description`), Auftrag an den
    Agenten, harte Validierung der Modellbefunde.
  - Angepasst (B-Tests): `test_streamlit_core_v03.py` (vier Fälle, Profile), `test_modulgrenzen.py`.
- Tests (Testadapter, ohne Netz): geplant gesamte Suite; vorher 156/156; nachher 173/173
  (9 neu in `test_demo_cases_v03.RichterEngelTests`, 8 in `test_kritische_modellbefunde.py`).
- Offen: Live-Test (erkennt das Modell die Regeln?), Review Pauline für Rubrik und Bewertung.

## 02.12.2026 – Lucas (A): Fallakten von Claudia und Heinrich vervollständigt

- Branch `person-a/fallakten` (PR #9, Commit bd91373):
  - Claudias Hinweis: „Todesbescheinigung meines Mannes“ (Befund aus `docs/ABNAHME.md`).
  - Neu `RequestFact`/`facts_on_request` in `scenarios_v03.py`: weitere Fakten der Fallakte erst
    nach gezielter Nachfrage (Claudia: Vertrag LV 1004-5583, Hausrate 1.150 € fällig am 1.;
    Heinrich: Enkelin Lena Braun, 19; Geburtsdatum/Anschrift erkennbar fiktiv).
  - Neu `expert_question`: Orchestrator hängt die Fachfrage aus dem Bot-Steckbrief einmal an den
    Haupthinweis an (Claudia: Teil vorab; Heinrich: Anfechtung/Pflichtteil). Nicht bei Eskalation
    oder Rundenlimit.
  - Heinrichs Persona: „liest ungenau und fragt zwei- bis dreimal nach“.
- Tests (Testadapter, ohne Netz): geplant gesamte Suite; vorher 151/151; nachher 156/156
  (5 neue in `test_demo_cases_v03.py`).
- Auswirkungen auf B: neue Tests in `test_demo_cases_v03.py` (Review Pauline); Rubrik unverändert.
  Offen: Heinrichs fallspezifische Eskalation, Prüfregel für Rechtsrat, Szenarien Richter/Engel,
  „100 Nachrichten“ statt 6 Runden.

## 02.12.2026 – Aktionen in Streamlit vereinfacht

- Auf `person-b/streamlit-sitzung` sendet „Beispielantwort senden“ im festen Testgespräch die angezeigte Nachricht direkt. Bei einem laufenden Feedbackabruf aktualisiert Streamlit dessen Status automatisch. Senden, Beenden, Abbrechen, freiwilliger Feedbackabruf, Feedback-Wiederholung und „Neue Übung“ bleiben in ihren jeweiligen Zuständen verfügbar.
- Tests geplant / ausgeführt / bestanden: 153 / 153 / 153, 0 übersprungen (Streamlit AppTest und lokale Testadapter, ohne echte Anbieteraufrufe). Geprüft sind die vereinfachten Testgespräche, laufendes Feedback und der Übergang zum fertigen Bericht. Der Orchestrator-Vertrag bleibt v0.3.
- Nächster Schritt für A und B: die kürzere Bedienfolge bei der Demo-Abnahme mitprüfen.

## 02.12.2026 – API-Key und Antwortfeld in Streamlit

- Auf `person-b/streamlit-sitzung` hält Streamlit den Modell-Key je Anbieter im Arbeitsspeicher der App-Sitzung und erlaubt den Wechsel über „API-Key ändern“. Nach erfolgreichem Senden leert sich das Antwortfeld. Bei einem wiederholbaren Sendefehler bleibt der Entwurf erhalten.
- Tests geplant / ausgeführt / bestanden: 152 / 152 / 152, 0 übersprungen (Streamlit AppTest und lokale Testadapter, ohne echte Anbieteraufrufe). Geprüft sind Wiederverwendung des Keys, Anbietertrennung, Key-Wechsel sowie das Antwortfeld nach Erfolg und nach Timeout.
- Die [Live-Rückmeldung](ABNAHME.md#nachtest-auf-dem-zusammengeführten-stand) zu Claudia und Heinrich ist dokumentiert. Für A und B bleiben die Rollenperspektive bei Claudia, Rückruffrist statt Auszahlungsfrist im Feedback und durchgehend deutsches Feedback zur fachlichen Nachprüfung offen.

## 02.12.2026 – Integrationsbranch mit main abgeglichen

- `person-b/integration-text-sprache` enthält die Fallkarten und Bewertungsrubriken aus PR #5, die Streamlit-Key-Eingabe und Groq sowie den Sprachmodus und das Blablador-Ausweichmodell aus `main` (`302c59a`, PR #6 und #7). Bei Blablador bleibt das Ausweichmodell aktiv, Groq nutzt nur Groq. Der Orchestrator-Vertrag bleibt v0.3.
- Tests geplant / ausgeführt / bestanden: 151 / 151 / 151, 0 übersprungen (Streamlit AppTest und lokale Testadapter ohne echte Anbieteraufrufe). Geprüft sind auch der Wiederholungsweg nach einem Modellfehler und die korrekte Anbieterwahl in Streamlit und der Terminal-Demo.
- Der Groq-Live-Test unter Windows auf `f47d8c5` ist in [ABNAHME.md](ABNAHME.md) dokumentiert. Nächster Schritt für A und B: Review des Integrations-PRs sowie Live-Wiederholung mit dem zusammengeführten Stand. PR #5 kann nach dem Merge des Integrations-PRs geschlossen werden.

## 02.12.2026 – Modell-Key direkt in Streamlit

- Auf `person-b/integration-text-sprache` fragen „Gesprächskern“ und „Live-Gespräch“ Anbieter und eigenen API-Key direkt in `streamlit_app.py` ab. Das Testgespräch bleibt ohne Key verfügbar. Eine neue Übung erfordert eine neue Eingabe.
- Tests geplant / ausgeführt / bestanden: 137 / 137 / 137, 0 übersprungen (Streamlit AppTest, nachgebildete Modell- und Sprachadapter). Geprüft sind Pflichtfeld, Anbieterwechsel, Schlüsselnutzung und Rückkehr zur Startseite.
- Nächster Schritt für A und B: Live-Dialog und freiwilliges Feedback mit Groq unter Windows abnehmen. Der Orchestrator-Vertrag und die Konsolenaufrufe brauchen keine Anpassung.

## 02.12.2026 – Anfragekennung für den Modellclient

- Auf `person-b/integration-text-sprache` sendet der gemeinsame Modellclient (`llm_client.py`) den Header `User-Agent: ISE-Telefontraining/1.0` für Groq und Blablador. Beim Windows-Diagnosetest gegen die Groq-Modellliste antwortete dieselbe Anfrage mit der Python-Standardkennung mit HTTP 403 und mit der Trainingsapp-Kennung mit HTTP 200.
- Tests geplant / ausgeführt / bestanden: 136 / 136 / 136, 0 übersprungen (lokale Testadapter und nachgebildete HTTP-Antworten). Die vorhandenen HTTP-Tests prüfen die Kennung für beide Anbieter.
- Nächster Schritt für A und B: den Groq-Chat in Streamlit mit dem aktualisierten Stand live prüfen und bei Erfolg nach Gesprächsabschluss freiwilliges Feedback abrufen.

## 02.12.2026 – Zweiter Modellanbieter für den Textdialog

- Auf `person-b/integration-text-sprache` (gemeinsamer Stand von PR #5 und #6): Groq als zweite Text-API in `llm_client.py`, `core_factory.py`, Streamlit und den Konsolenaufrufen. Blablador bleibt Standard. Klarer Wechsel per Umgebungsvariable, ohne automatische Weitergabe an einen zweiten Anbieter.
- Tests geplant / ausgeführt / bestanden: 136 / 136 / 136, 0 übersprungen (Streamlit 1.67.0, nachgebildete HTTP- und Modellantworten, ohne Blablador, Groq und ElevenLabs). Kunden-Agent und Bewertung für beide Anbieter in Streamlit geprüft.
- Nächster Schritt für A und B nach der Pause: einen echten Dialog mit freiwilligem Feedback und Antwortzeiten für den zweiten Anbieter protokollieren. [Einrichtung und Gratisoptionen](MODELLANBIETER.md).

## 02.12.2026 – Textdialog und Sprachmodus lokal zusammengeführt

- Auf `person-b/integration-text-sprache` sind PR #5 (`8904706`) und PR #6 (`721b6aa`) lokal zusammengeführt. `customer_v03.py` verbindet die Antworten aus PR #5 mit den Tonlage-Markierungen aus PR #6. Die bisherigen Fortschrittseinträge beider PRs bleiben erhalten.
- Tests geplant / ausgeführt / bestanden: 132 / 132 / 132, 0 übersprungen (Streamlit 1.67.0, lokale Adapter, ohne Blablador und ElevenLabs).
- Die Live-Abnahme wird zurückgestellt. Offen sind Mikrofon, automatische Wiedergabe und echte Anbieteraufrufe. Die Reihenfolge für die GitHub-Integration stimmen A und B ab. Die Hackathon-Unterlage verlangt außerdem, dass der Prototyp schnell auf mindestens zwei Modellanbieter umgestellt werden kann. Siehe [Übergabe Sprachmodus](handover/UEBERGABE_2026-12-02_Sprachmodus.md).

## 02.12.2026 – Lucas (A): Live-Test Blablador und Ausweichmodell

- Live-Test (`demo_v03.py --live`, Diagnose `diag_runden.py`): `alias-fast` hängt bei einzelnen
  Anfragen (>120 s); `alias-qwen38-quick` zuverlässig (13–18 s je Runde, Einigung, Markierungen
  `*seufzt*`/`*leise*` live bestätigt). Einmal erfand `alias-fast` einen Termin („Geld kommt
  noch diese Woche“) → Falltreue beobachten.
- Branch `person-a/ausweichmodell` (auf `person-a/sprachmodus`): `FallbackModel` und
  `blablador_model` in `llm_client.py`, genutzt von `core_factory` und `CustomerAgent.from_environment`.
- Tests (Testadapter, ohne Netz): geplant gesamte Suite; vorher 127/127; nachher 140/140 bestanden (neu `test_llm_client.py`
  12 Tests, `test_v03.FromEnvironmentTests` 1 Test, angepasste Zeitlimit-Tests).
- Nächster Schritt: Live-Test mit Ausweichmodell (Lucas im Terminal), dann PR nach PR #6.

## 02.12.2026 – Lucas (A): Sprachmodus (PR #6), Übergabe

- Erledigt auf `person-a/sprachmodus` (PR #6, offen): Tonlage-Markierungen im Kunden-Agenten,
  `voice.py` (ElevenLabs Stimme + Erkennung, Zwischenspeicher), Sprachmodus in Streamlit
  (Review Pauline erfolgt). Plan `docs/superpowers/plans/2026-12-02-sprachmodus.md`: Aufgaben 1–3 erledigt.
- Nächster Schritt: siehe `docs/handover/UEBERGABE_2026-12-02_Sprachmodus.md`, Abschnitt 4
  (PR #5/#6 zusammenführen, Konflikt in `customer_v03.py`; erster Live-Test; Voice-ID;
  Hörtest; zweiter LLM-Provider ist Abgabepflicht).
- Tests (`python -m unittest discover -q`, Streamlit installiert, Testadapter, ohne Blablador und
  ohne ElevenLabs): geplant gesamte Suite; vorher (`main` 1c9ec3b) 101 ausgeführt / 101 bestanden;
  nachher 127 ausgeführt / 127 bestanden, 0 übersprungen. Nicht getestet: echte Anbieter,
  Mikrofon-Widget, Autoplay im Browser.
- Auswirkungen auf B: `streamlit_app.py` hat Sprachmodus-Funktionen (`voice_offer`,
  `speak_latest`, `apply_recording`); PR #5 kollidiert mit PR #6 nur in
  `ExampleCustomerModel.antwort` (Lösung im Übergabeprotokoll).

## 02.12.2026 – Fallkarten und Rubriken für Claudia und Heinrich

- In PR #5: neue Fallkarten und Freigabe- und Abschlussregeln in `scenarios_v03.py`, Bewertungsprofile mit Quellenangabe in `wissen/synthetisch_v03.json`. Streamlit bietet die beiden Fälle im Gesprächskern und im Live-Gespräch an. Der alte Fixture-Pfad bleibt für den Test ohne API-Key erhalten.
- Geplant / ausgeführt / bestanden: 106 / 106 / 106, 0 übersprungen. Python 3.12.14, Streamlit 1.67.0, lokale Testadapter, ohne Blablador. Nachweise im [Abnahmeprotokoll](ABNAHME.md).
- Nächster Schritt für A und B: Fallregeln und Rubriken anhand der Unterlage abgleichen und beide Fälle live abnehmen. Individuell wählbare Schwierigkeitsdimensionen bleiben ein Folgeschritt.

## 02.12.2026 – Fallgrundlage für Demo und MUST-Abnahme

- PR #4 ist auf `main` gemergt (`1c9ec3b`). Das [Abnahmeprotokoll](ABNAHME.md) in PR #5 nutzt die neue Fallgrundlage und hält bisherige Testergebnisse getrennt fest.
- Bestätigt: Claudia Meier und Heinrich Braun. Auf `person-b/fallkonzept` (Basis PR #5) sind Auswahl und variable Dialogverläufe dokumentiert. A setzt die Fallkarten und Regeln um, B leitet Rubrik und Integrationstests ab. Danach folgen gemeinsame Live-Abnahme und Figma-Abgleich. Individuell wählbare Schwierigkeitsdimensionen bleiben ein Folgeschritt.
- Anwendungstests für diese Dokumentationsänderung: 0 geplant / 0 ausgeführt / 0 bestanden.

## 01.12.2026 – Person B: MUST-Abnahme mit Testadaptern

- Auf `person-b/must-abnahme` (lokal, Basis PR #4, `11aa98f`) ist das [Abnahmeprotokoll](ABNAHME.md) vorbereitet.
- Geplant / ausgeführt / bestanden: `main` 89 / 89 / 89, PR #4 101 / 101 / 101, zusätzliche Streamlit-Durchläufe auf `main` 9 / 9 / 9. Lokale Testadapter, Streamlit 1.67.0, kein Blablador-Aufruf.
- Die technischen Durchläufe betrafen Petra, Nora und Samir. Die Fallgrundlage für die Demo ist im Eintrag vom 02.12.2026 aktualisiert. Modellqualität und Antwortzeiten sowie der Figma-Abgleich der Lade- und Retry-Darstellung sind offen.

## 01.12.2026 – PR #4: Zwei Klarstellungen zum API-Entwurf

- Lokal auf `fix/pr4-api-klarstellungen` (Basis `11aa98f`): [API.md](API.md) beschreibt den
  Unterschied zwischen Transportwiederholung und neuem Bewertungsversuch nach `failed`.
  Die Bereinigung der HTTP-Sitzungszuordnung ist als Vorschlag in [DECISIONS.md](DECISIONS.md) festgehalten.
- Nächster Schritt für A und B: Entwurf im PR abstimmen. Lucas übernimmt die beschriebenen
  API-Tests bei der Implementierung. Pauline nutzt beim Frontend dieselben Retry-Regeln.
- Anwendungstests: 0 geplant / 0 ausgeführt / 0 bestanden für diese reine Dokumentationsänderung.
  Die API-Testfälle sind in der Spezifikation für die Umsetzung geplant.

## 01.12.2026 – Lucas (A): Architekturreview und Aufräumen, Teil 1

**Erledigt**
- PR #3 gemergt: Code von A und B liegt jetzt auf `main`. `person-a/backend-v03` ist inhaltlich
  vollständig enthalten und überholt. Vertragsstand v0.3 = `contract_v03.py` auf `main`
  (inkl. `critical_findings`).
- Branch `fix/architektur-aufraeumen` (noch nicht committet):
  - `.github/CODEOWNERS` – Zuständigkeiten A/B/gemeinsam.
  - `docs/ARCHITEKTUR.md` – Bausteine, Importgraph, Ablauf Runde/Feedback,
    Morphologische Box für v0.3, bekannte Schwachstellen.

- Umbauschritt 1 erledigt (gleicher Branch, PR #4):
  - `llm_client.py` (Blablador, `Modell`, `Modellfehler`, `Modellausgabefehler`) und
    `pruefregeln.py` (`auszahlungszusage`, `zusage_beleg`) aus `training.py` herausgelöst;
    `training.py` exportiert alle Namen weiter.
  - `customer_v03`, `orchestrator_v03`, `scenarios_v03`, `evaluation_v03`, `referenzvergleich`,
    `streamlit_app` importieren direkt aus den neuen Modulen.
  - Testadapter-Ziel `training.urlopen` → `llm_client.urlopen` in `test_v03.py`,
    `test_training.py`, `test_person_b_v03.py`; `training.Blablador.antwort` →
    `llm_client.Blablador.antwort` in `test_streamlit_core_v03.py`. Testlogik unverändert.
  - Neu: `test_modulgrenzen.py` (Re-Exporte, kein Altkern-Import im v0.3-Kern, Prüfregel).

- Umbauschritt 2 erledigt (gleicher Branch, PR #4):
  - Neu `core_factory.py`: `build_core` (aus `streamlit_app.py` verschoben, unverändert) und
    `build_blablador_core` (Modellwahl und Zeitlimits 30 s / 90 s, bisher in `streamlit_app.py`).
  - `streamlit_app.py` ruft nur noch `build_blablador_core` auf; Import weiterhin erst bei Bedarf.
  - Neu `test_core_factory.py`: Rubrik je Fall, Modelle und Zeitlimits für Live und Gesprächskern.

- Umbauschritte 3 und 4 erledigt (Freigabe Lucas nach Absprache mit Pauline, PR #4):
  - `beispiele/person_b_v03/` gelöscht (bytegleich mit `beispiele/v03/`); `fixture_v03.py`
    lädt `beispiele/v03/` und nennt den Fall der Testgespräche (`SCENARIO_ID`).
  - `scenarios_v03.py`: `DIFFICULTY_LABELS`, `DIMENSION_LABELS`, `critical_rule(scenario_id)`.
  - `evaluation_v03.py`: `CRITERION_LABELS`, `CRITICAL_RULES`; kritischer Befund nutzt die Regel
    der Fallkarte statt des Vergleichs mit `payout_missing`. Ergebnis unverändert.
  - `streamlit_app.py`: keine festen Fall-IDs, Titel oder Befundtexte mehr.
  - Tests: `test_modulgrenzen.FallbezugTests` (4 Tests) und
    `test_person_b_v03.StreamlitTests.test_kritische_befunde_nutzen_regel_der_fallkarte`.

- `docs/API.md` als Entwurf angelegt (vor der Umsetzung von `api_v03.py`): Endpunkte 1:1 zu den
  Orchestrator-Aufrufen, `GET /options` für Auswahl und Anzeigenamen, Fehler mit HTTP-Status,
  Regeln für `expected_version`/`request_id`, Konfiguration, Zeitverhalten, geplanter
  `customer_mood`. Regeln zu Wiederholung, `VERSION_CONFLICT` und `INVALID_STATE` direkt am
  Orchestrator geprüft (lokales Modell).

**Nächste Schritte (Umbauplan, je Schritt Freigabe)**
1. ~~`pruefregeln.py` und `llm_client.py` aus `training.py` herauslösen.~~ erledigt
2. ~~`build_core` aus `streamlit_app.py` nach `core_factory.py`.~~ erledigt
3. ~~Doppelte Fixtures entfernen.~~ erledigt
4. ~~Fallbezüge/Bezeichnungen aus `streamlit_app.py` verschieben.~~ erledigt
5. Altbestand (`app.py`, `index.html`, `lernprofil.py`, alte Demos) nach `legacy/`.
6. Statusdokumente im Code-Ordner in `docs/` zusammenführen.
Nicht vor dem Hackathon: Paketstruktur, Ersatz von `FixtureOrchestrator`, Entfernen des Altkerns.

**Offene Fragen**
- ~~Ist `Pauline2207` Paulines GitHub-Konto?~~ Ja (Lucas, 01.12.).
- ~~Wer verantwortet `api_v03.py` und `frontend/`?~~ `api_v03.py`: Lucas; Web-Frontend:
  Backend-Team A + B nach Figma, Figma-Team nur in Figma. Siehe `docs/DECISIONS.md`.
- `docs/API.md`: Entwurf liegt vor. Entschieden (Lucas, 01.12.): ein Orchestrator je Fall,
  siehe `docs/DECISIONS.md`. Noch zu bestätigen: HTTP-Status je Fehlercode; neue Variablen
  `API_LOCAL_CUSTOMER` und `API_ALLOWED_ORIGINS`.

**Tests** (`python -m unittest discover -q` in `ISE_Telefontraining_B/`, Testadapter, ohne Blablador)
- geplant: gesamte Suite vor und nach den Änderungen
- ausgeführt: 89 · bestanden: 85 · übersprungen: 4 (vorher und nachher gleich)
- Umbauschritt 1, mit installiertem `requirements-streamlit.txt` (Streamlit 1.67, Testadapter,
  ohne Blablador): vorher 89 ausgeführt / 89 bestanden; nachher 93 ausgeführt / 93 bestanden,
  0 übersprungen. `python demo_v03.py` (lokales Beispielmodell) läuft bis `agreement`.
- Umbauschritt 2, gleiche Umgebung: vorher (`0ab0c80`) 93 ausgeführt / 93 bestanden;
  nachher 96 ausgeführt / 96 bestanden, 0 übersprungen.
- Umbauschritte 3 und 4, gleiche Umgebung: vorher (`62f76ca`) 96 ausgeführt / 96 bestanden;
  nachher 101 ausgeführt / 101 bestanden. Ohne Streamlit: 101 ausgeführt, 96 bestanden,
  5 übersprungen (Streamlit-Tests).

**Auswirkungen auf B**
- B-Dateien `evaluation_v03.py`, `streamlit_app.py`, `referenzvergleich.py` importieren jetzt aus
  `pruefregeln` bzw. `llm_client`; in B-Tests wurde nur das Patch-Ziel umgestellt.
  Neue Patches für Blablador bitte auf `llm_client.urlopen` setzen.
- `streamlit_app.py` (B) enthält kein `build_core` mehr; Kern bitte über `core_factory` bauen.
- CODEOWNERS fordert Reviews von Pauline für B-Dateien und gemeinsame Dateien an.
- Schritte 3 und 4 haben B-Dateien geändert (`fixture_v03.py`, `evaluation_v03.py`,
  `streamlit_app.py`, `test_person_b_v03.py`, `docs/PERSON_B_V03.md`); Testgespräche liegen
  nur noch in `beispiele/v03/`. Neue Bezeichnungen bitte in `CRITERION_LABELS`/`CRITICAL_RULES`.
