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

**Nächste Schritte (Umbauplan, je Schritt Freigabe)**
1. `pruefregeln.py` und `llm_client.py` aus `training.py` herauslösen (Re-Exporte behalten).
2. `build_core` aus `streamlit_app.py` nach `core_factory.py` (auch für `api_v03.py`).
3. `beispiele/person_b_v03/` entfernen, `fixture_v03.py` auf `beispiele/v03/` umstellen (B).
4. Fallbezüge/Bezeichnungen aus `streamlit_app.py` in Wissen bzw. Szenarien verschieben (B).
5. Altbestand (`app.py`, `index.html`, `lernprofil.py`, alte Demos) nach `legacy/`.
6. Statusdokumente im Code-Ordner in `docs/` zusammenführen.
Nicht vor dem Hackathon: Paketstruktur, Ersatz von `FixtureOrchestrator`, Entfernen des Altkerns.

**Offene Fragen**
- Ist `Pauline2207` Paulines GitHub-Konto? (In CODEOWNERS so angenommen.)
- Wer verantwortet `api_v03.py` und `frontend/`? Danach CODEOWNERS ergänzen.
- `docs/DECISIONS.md` und `docs/API.md` fehlen noch.

**Tests** (`python -m unittest discover -q` in `ISE_Telefontraining_B/`, Testadapter, ohne Blablador)
- geplant: gesamte Suite vor und nach den Änderungen
- ausgeführt: 89 · bestanden: 85 · übersprungen: 4 (vorher und nachher gleich)

**Auswirkungen auf B**
- CODEOWNERS fordert Reviews von Pauline für B-Dateien und gemeinsame Dateien an.
- Schritte 3 und 4 ändern B-Dateien und brauchen Paulines Zustimmung.
