# Arbeitsstand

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

**Nächste Schritte (Umbauplan, je Schritt Freigabe)**
1. ~~`pruefregeln.py` und `llm_client.py` aus `training.py` herauslösen.~~ erledigt
2. ~~`build_core` aus `streamlit_app.py` nach `core_factory.py`.~~ erledigt
3. `beispiele/person_b_v03/` entfernen, `fixture_v03.py` auf `beispiele/v03/` umstellen (B).
4. Fallbezüge/Bezeichnungen aus `streamlit_app.py` in Wissen bzw. Szenarien verschieben (B).
5. Altbestand (`app.py`, `index.html`, `lernprofil.py`, alte Demos) nach `legacy/`.
6. Statusdokumente im Code-Ordner in `docs/` zusammenführen.
Nicht vor dem Hackathon: Paketstruktur, Ersatz von `FixtureOrchestrator`, Entfernen des Altkerns.

**Offene Fragen**
- ~~Ist `Pauline2207` Paulines GitHub-Konto?~~ Ja (Lucas, 01.12.).
- ~~Wer verantwortet `api_v03.py` und `frontend/`?~~ `api_v03.py`: Lucas; Web-Frontend:
  Backend-Team A + B nach Figma, Figma-Team nur in Figma. Siehe `docs/DECISIONS.md`.
- `docs/API.md` fehlt noch (Voraussetzung für `api_v03.py`).

**Tests** (`python -m unittest discover -q` in `ISE_Telefontraining_B/`, Testadapter, ohne Blablador)
- geplant: gesamte Suite vor und nach den Änderungen
- ausgeführt: 89 · bestanden: 85 · übersprungen: 4 (vorher und nachher gleich)
- Umbauschritt 1, mit installiertem `requirements-streamlit.txt` (Streamlit 1.67, Testadapter,
  ohne Blablador): vorher 89 ausgeführt / 89 bestanden; nachher 93 ausgeführt / 93 bestanden,
  0 übersprungen. `python demo_v03.py` (lokales Beispielmodell) läuft bis `agreement`.
- Umbauschritt 2, gleiche Umgebung: vorher (`0ab0c80`) 93 ausgeführt / 93 bestanden;
  nachher 96 ausgeführt / 96 bestanden, 0 übersprungen.

**Auswirkungen auf B**
- B-Dateien `evaluation_v03.py`, `streamlit_app.py`, `referenzvergleich.py` importieren jetzt aus
  `pruefregeln` bzw. `llm_client`; in B-Tests wurde nur das Patch-Ziel umgestellt.
  Neue Patches für Blablador bitte auf `llm_client.urlopen` setzen.
- `streamlit_app.py` (B) enthält kein `build_core` mehr; Kern bitte über `core_factory` bauen.
- CODEOWNERS fordert Reviews von Pauline für B-Dateien und gemeinsame Dateien an.
- Schritte 3 und 4 ändern B-Dateien und brauchen Paulines Zustimmung.
