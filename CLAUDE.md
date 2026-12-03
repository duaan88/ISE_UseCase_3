# CLAUDE.md – ISE Use Case 3 · Trainingssystem für herausfordernde Telefonate

> Diese Datei liest Claude Code zu Beginn jeder Session. Kurz halten (< 150 Zeilen).
> Gilt für das ganze Team → Änderungen per Commit. Inhaltlich konsistent halten mit `AGENTS.md` (Codex).

## Kontext
- Mastermodul Information Systems Engineering (ISE), Uni Hohenheim. Hackathon **02.–04.12.2026**.
- Use Case 3 (Allianz-Kundenservice): Ein KI-Kunde simuliert schwierige Gespräche
  (z. B. verzögerte Auszahlung, Trauerfall). Servicekräfte üben im Text-Dialog und
  rufen danach **freiwillig** belegtes KI-Feedback ab.
- Ziel: vorführbarer Proof of Concept auf **TRL 3** mit GenAI-basiertem Multiagentensystem
  und einfacher Oberfläche. Kein Fine-Tuning, kein produktiver Login, kein Hosting/Betrieb.
- Team: **Lucas (Person A)** – Szenario-Engine, Kunden-Agent, Schwierigkeit, Orchestrator,
  Short-Term Memory. **Pauline (Person B)** – Bewertungs-Agent, Rubrik, Belegvalidierung,
  Wissenskomponente, Streamlit, Integrationstests. Separates **Figma-Team** für den UX-Prototyp.
  Gemeinsam: Vertragsänderungen, Testdaten, End-to-End-Abnahme, Figma-Abgleich, Demo.
- Bewertung (Kick-off, Folie 25): lauffähiges, **kommentiertes** Backend + Figma-Prototyp 75 %
  (u. a. Eignung/Nachvollziehbarkeit der Orchestrierung, Komplexität, Performance, UX/UI),
  Pitch mit Live-Demo 15 %, Einzelbericht 10 %.
- Personas (fiktiv): Lea Schneider (Berufseinsteigerin), Thomas Berger (erfahren).

## Scope (Priorität strikt einhalten)
- **MUST:** zwei fiktive Fälle mit Presets easy/medium/hard, mehrzügiger Textdialog in
  Streamlit, anonymer Direktstart, LLM-Kunden-Agent, zentraler Orchestrator, flüchtiger
  Verlauf, Abschluss und Abbruch, freiwilliges Einzelgesprächsfeedback mit Belegen,
  Fehlerbehandlung, Funktionstests.
- **SHOULD** (erst nach stabilem Kern): Training/Testing auf derselben Engine, Coach im Training,
  individuelle Schwierigkeit, freiwilliges löschbares Lernprofil mit Einwilligung, einfache Sprache.
- **Teamziel (nach MUST, vor weiteren SHOULDs):** Web-Frontend nach Figma-Design, über eine
  HTTP-Schicht mit dem Backend verbunden. Streamlit bleibt als Ausweich-Demo lauffähig.
  [Mit Team bestätigen und in DECISIONS.md festhalten.]
- **Danach: Sprachmodus** im Web-Frontend, in Stufen. Text bleibt jederzeit Fallback.
  [Mit Team bestätigen.]
  - Stufe 1 (Ziel): Spracherkennung und Vorlesen über den Browser; Stimmung über Tempo/Tonhöhe.
  - Stufe 2 (nur wenn Blablador-Antwortzeit ≈ 2–3 s und Kapazität frei): ausdrucksstarke
    Cloud-Stimme, aufgerufen in der API-Schicht.
  - Die Stimmung der Stimme kommt aus dem Ärger-Wert (1–5) des Orchestrators. Dafür ein Feld
    `customer_mood` in der `SessionView` ergänzen (Vertragsänderung, A + B gemeinsam).
  - Kundenantworten kurz halten (1–3 Sätze); Zustand „denkt nach“ sofort anzeigen.
- **CAN:** Gesamtfeedback, Dashboard, generierte Fälle. **Nicht umsetzen:** Echtzeit-
  Speech-to-Speech-Modelle (umgehen Orchestrator, Hinweisfreigabe und Belege).
- Neue Ideen außerhalb dieser Liste: nicht umsetzen, sondern als Vorschlag nennen.

## Architektur (Stand: Vertrag v0.3)
- Deterministischer **Python-Orchestrator** steuert Zustände, Hinweisfreigabe, Abschluss,
  Fehler. **Kunden-Agent** formuliert einmal pro Runde, **Bewertungs-Agent** läuft nur auf Abruf.
- Modelle über **Blablador** (`BLABLADOR_API_KEY`, optional `BLABLADOR_MODEL`). CrewAI ist
  zurückgestellt, nur bei belegtem Zusatznutzen wieder aufnehmen.
- Schnittstelle A ↔ B ist **`contract_v03.py`** (Python-Aufrufe, kein HTTP). Maßgeblich sind
  `contract_v03.py`, `PHASE_B_PERSON_A.md`, die gemeinsamen Fixtures und Tests.
  Vertragsänderungen nur gemeinsam und mit angepassten Tests auf beiden Seiten.
- Anonymer Modus: kein Login, kein Lernprofil, keine dauerhafte Speicherung.
- **Frontend-fähig bleiben:** Fachlogik nur im Orchestrator bzw. den Agenten, nie in
  `streamlit_app.py` oder im Web-Frontend. Beide Oberflächen sind dünne Clients.
- **HTTP-Schicht** `api_v03.py` (FastAPI): bildet die Orchestrator-Aufrufe 1:1 als Endpunkte ab,
  ohne eigene Logik; ein serverseitiger Orchestrator verwaltet Sitzungen über `session_id`;
  Fehler als `code`/`message`/`retryable`. Beschrieben in `docs/API.md`.
  Änderungen am Vertrag immer in `contract_v03.py`, `docs/API.md` und den Tests nachziehen.
- API-Keys nur im Backend. Das Web-Frontend spricht nie direkt mit Blablador.
- **Sprache nur am Rand:** Spracherkennung und -ausgabe im Frontend (bzw. API-Schicht), nie im
  Orchestrator. Der Kern verarbeitet immer Text; Vertrag und Bewertung bleiben unverändert.
  Stimme, Pausen und Sprechtempo bleiben „nicht bewertbar“, solange nur Transkripte vorliegen.
  Audio-Verarbeitung durch Browser/Anbieter in der Datenschutz-Notiz festhalten.
- Morphologische Box: Architekturentscheidungen den elf Orchestrierungsdimensionen zuordnen
  (Teilprozess, Agent, Agentengruppe).

## Code & Befehle
- Anwendungscode liegt in `ISE_Telefontraining_B/` (alle Befehle dort ausführen). Python 3.10+.
- Stand 30.11.: Code liegt auf den Branches `person-a/backend-v03` und `person-b/streamlit-ui`
  (B enthält A-Stand plus B-Arbeit). `main` enthält nur Doku. **Vor jeder Arbeit Git-Stand prüfen.**
- Installieren: `python -m pip install -r requirements-streamlit.txt` (+ `requirements.txt` für alle Tests)
- Starten: `python -m streamlit run streamlit_app.py --browser.gatherUsageStats false`
- Terminal-Demo: `python demo_v03.py` · live: `python demo_v03.py --live`
- Tests: `python -m unittest discover -q`
- HTTP-Schicht (geplant): `python -m uvicorn api_v03:app --reload` · Web-Frontend (geplant): `frontend/`
- Veraltet, nicht weiterentwickeln: `app.py`, `index.html` (FastAPI-Prototyp, alter Vertrag),
  `lernprofil.py` (älteres SQLite-Modul), `Umsetzungskonzept.docx` (CrewAI-Konzept mit vier Agenten).

## Wichtige Quellen im Repo
- `docs/PROGRESS.md` – aktueller Stand, nächste Schritte, offene Fragen. **Immer zuerst lesen.**
- `docs/DECISIONS.md` – Entscheidungen mit Begründung.
- `docs/handover/` – Übergabeprotokolle aus früheren Chats. Teilweise **älter als der Git-Stand**:
  bei Widerspruch gilt der Code im Repo, dann das neueste Protokoll.
- `docs/lecture/` – Kursunterlagen. Zuerst den Graphify-Report nutzen. Kursvorgaben mit
  Folie/Seite belegen (z. B. Kick-off Folien 19–21, 25, 31; Techstack; Morphologische Box).

## Fachliche Leitplanken
- Alle Fälle, Rubriken und Testdaten sind **synthetisch und vorläufig**. Keine echten Kundendaten.
- Allianz-Unterlagen erst nach Freigabe einarbeiten, versioniert, mit Quellenangabe.
  Unternehmensinhalte nicht ohne Prüfung an eine externe Modell-API senden.
- Feedback nur mit überprüfbaren Belegen (Nachrichten-ID + Originalzitat aus `trainee`-Beiträgen).
  Nicht Beobachtbares (Stimme, Pausen, Sprechtempo im Textmodus) als „nicht bewertbar“ ausweisen.
- Schwierigkeit (Fall) und Gesprächsleistung (Bewertung) strikt getrennt halten.
- Kritische Befunde (z. B. unbelegte Leistungszusagen) separat mit Beleg und Unsicherheit.

## Figma & Web-Frontend
- Figma ist zusätzlich eine **eigene bewertete Abgabe** mit demselben fachlichen Ablauf:
  Fall/Schwierigkeit wählen → Dialog → Beenden/Abbruch → optional Feedback → Neue Übung.
- Gleiche Zustandsnamen, Bezeichnungen und Abläufe in Figma, Streamlit und Web-Frontend.
  Jeder `status` und Fehlerfall braucht eine Darstellung, inkl. Ladezustand (Kundenantwort
  bis 30 s) und „Erneut versuchen“ bei `MODEL_UNAVAILABLE`. Für den Sprachmodus zusätzlich
  Mikrofon-Button und Zustände „hört zu“ / „denkt nach“ / „spricht“ sowie Text-Fallback.
- Web-Frontend liegt in `frontend/` [Framework festlegen], ruft das Backend nur über einen
  zentralen API-Client gemäß `docs/API.md` auf. Backend-URL per Umgebungsvariable.
- Umsetzung Screen für Screen: Figma-Daten über den Figma-MCP nur für das verlinkte Frame
  abrufen, nie die ganze Datei. Design-Tokens und Basiskomponenten zuerst.
- Gültige Figma-Datei: [[Figma-Link]](https://www.figma.com/design/QR9f8HbvnXu7ws9GowrXd1/Allianz-Gespr%C3%A4chstrainer-%E2%80%93-Mockup-v1?node-id=278-2054) (Seite „v6 – Hackathon“, entschieden 02.12.)

## Coding Guidelines
Bias toward caution over speed; for trivial tasks, use judgment.

**1. Think before coding.** State assumptions explicitly. If multiple interpretations
exist, present them instead of picking silently. If something is unclear, stop and ask.

**2. Simplicity first.** Minimum code that solves the problem. No features, abstractions
or configurability beyond what was asked. A working simple solution beats a complete one.

**3. Surgical changes.** Touch only what the task requires. Match existing style. Remove only
orphans your own change created. Stay within the requesting person's area (A or B).

**4. Goal-driven execution.** State a brief plan (`step → verify: check`) and wait for
confirmation on new features. Existing tests must stay green. Write tests for core logic and
bug fixes. Code must be commented (graded criterion).

## Team-Workflow
- Feature-Branches (`person-a/...`, `person-b/...`, `fix/...`), Merge per Pull Request.
- Commit, Push und PR nur auf ausdrücklichen Auftrag. Kein Force-Push, keine destruktiven
  Git-Befehle ohne Freigabe. Fremde Änderungen nicht überschreiben.
- Keine Secrets, API-Keys oder `.env` committen.
- Tests immer als **geplant / ausgeführt / bestanden** berichten, mit Modell bzw. Testadapter.
  Nie Tests oder Commits behaupten, die nicht stattgefunden haben.

## Token-Effizienz
- Nur Dateien lesen, die für die Aufgabe nötig sind; zuerst Graphify-Report bzw. `PROGRESS.md`.
- Keine ganzen Dateien wiederholen, nur geänderte Stellen zeigen.
- Kurze Antworten, keine Zusammenfassung dessen, was gerade gesagt wurde.

## Session-Ende
`docs/PROGRESS.md` aktualisieren: erledigt (Branch/PR, Dateien), nächster Schritt,
offene Fragen/Blocker, Tests (geplant/ausgeführt/bestanden), Auswirkungen auf die andere Person.
Grundsatzentscheidungen zusätzlich in `docs/DECISIONS.md`. Einträge der anderen Person erhalten.

## Sprache
- Kommunikation: Deutsch. Code und Bezeichner: wie im bestehenden Code.

## graphify

This project has a knowledge graph at graphify-out/ with god nodes, community structure, and cross-file relationships.

Rules:
- When graphify-out/graph.json exists, run `graphify query "<question>"` before your first grep, search or source-file read for a codebase question, and put this rule in every subagent prompt that explores code. Read raw files only for lines the graph or an earlier read already located. Use `graphify path "<A>" "<B>"` for relationships and `graphify explain "<concept>"` for focused concepts. When the answer is under a Markdown heading, `graphify section "<heading>"` prints that section's text, so the .md need not be opened. These return a scoped subgraph, usually much smaller than GRAPH_REPORT.md or raw grep output.
- If graphify-out/wiki/index.md exists, use it for broad navigation instead of raw source browsing.
- Read graphify-out/GRAPH_REPORT.md only for broad architecture review or when query/path/explain do not surface enough context.
- After modifying code, run `graphify update .` to keep the graph current (AST-only, no API cost).
- A committed graphify-out/graph.json is rewritten whole on every build, so a large diff to it in a pull request is expected. Do not flag it as churn or suggest skipping the graph rebuild or its hooks.
