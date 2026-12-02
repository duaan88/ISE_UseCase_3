# Arbeitsstand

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
