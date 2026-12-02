# Arbeitsstand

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
