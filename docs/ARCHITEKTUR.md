# Architektur v0.3 – Trainingssystem für herausfordernde Telefonate

Stand: 01.12.2026, Code auf `main` nach PR #3. Diese Datei beschreibt den **v0.3-Kern** in
`ISE_Telefontraining_B/`. `ISE_EINORDNUNG.md` im Code-Ordner beschreibt noch den älteren Kern
aus `training.py` (Regie-, Kunden-, Bewertungs- und Coach-Rolle, SQLite-Lernprofil) und ist
für v0.3 nicht mehr maßgeblich.

## Überblick

Ein deterministischer Python-Orchestrator steuert jede Sitzung. Zwei LLM-Agenten formulieren
nur Texte bzw. strukturierte Bewertungen; alle Zustandsentscheidungen trifft Python.

| Baustein | Datei | Art | Zuständig |
|---|---|---|---|
| Vertrag (Typen, Fehler, Aufrufe) | `contract_v03.py` | Schnittstelle | A + B |
| Orchestrator (Sitzungen, Versionen, Idempotenz, Abschluss, Fehler) | `orchestrator_v03.py` | deterministisch | A |
| Fallregeln je Runde (Ärger, Vertrauen, Offenlegung, zulässiger nächster Schritt) | `scenarios_v03.py` (`evaluate_turn`) | deterministisch | A |
| Fallkarten | `faelle.py` | Daten | A |
| **Kunden-Agent** | `customer_v03.py` (`CustomerAgent`) | LLM, einmal pro Runde | A |
| **Bewertungs-Agent** inkl. Belegprüfung | `evaluation_v03.py` (`evaluate`, `validate_feedback`) | LLM auf Abruf + Python-Prüfung | B |
| **Coach-Agent** (Übungstipp, Beispielformulierung) | `coach_v03.py` (`select_focus`, `coach`, `evaluate_and_coach`) | LLM nach der Bewertung + Python-Prüfung | A |
| Rubrik und Fallreferenzen | `wissen/synthetisch_v03.json` | Daten | B |
| Zusammenbau des Kerns (Agenten, Rubrik je Fall, Zeitlimits) | `core_factory.py` (`build_core`, `build_blablador_core`) | Verdrahtung, für Streamlit und API | A + B |
| Oberfläche | `streamlit_app.py` | dünner Client | B |
| HTTP-Schicht (geplant) | `api_v03.py`, beschrieben in `docs/API.md` | 1:1-Abbildung der Vertragsaufrufe, Kern über `core_factory` | A (API.md: A + B) |
| Web-Frontend nach Figma (geplant) | `frontend/` | dünner Client über `api_v03.py` | A + B |
| Testdouble ohne Modell | `fixture_v03.py` (`FixtureOrchestrator`) | Test/Demo | B |
| Modellzugang: Blablador-Client, `Modell`-Schnittstelle, Fehlertypen | `llm_client.py` | Infrastruktur | A + B |
| Prüfregel „terminierte Auszahlungszusage“ | `pruefregeln.py` | deterministisch, von Fallregeln und Bewertung genutzt | A + B |
| Altkern (alte Rollen, Coach, Lernprofil-Anbindung) | `training.py` | Altbestand; exportiert die beiden Module oben weiter | A + B |

## Abhängigkeiten (Importe)

```mermaid
graph LR
  UI[streamlit_app] --> FX[fixture_v03]
  UI -.zur Laufzeit.-> CF[core_factory]
  CF --> OR[orchestrator_v03]
  CF --> CU[customer_v03]
  CF --> EV[evaluation_v03]
  CF --> LC
  FX --> EV
  OR --> CO[contract_v03]
  OR --> CU
  OR --> SC[scenarios_v03]
  OR --> LC[llm_client]
  CU --> CO
  CU --> SC
  CU --> LC
  SC --> CO
  SC --> FA[faelle]
  SC --> PR[pruefregeln]
  EV --> SC
  EV --> PR
  TR[training, Altbestand] --> LC
  TR --> PR
  TR --> FA
```

Der Orchestrator kennt den Bewertungs-Agenten nicht direkt: `core_factory.build_core` übergibt
ihn als `evaluator` zusammen mit der Rubrik. So bleibt die Grenze A ↔ B der Vertrag.
Der v0.3-Kern importiert nichts mehr aus `training.py` (abgesichert durch `test_modulgrenzen.py`).
Gemeinsam geänderte Stellen sind jetzt nur `contract_v03.py`, `llm_client.py` und `pruefregeln.py`.

## Ablauf einer Dialogrunde (`submit_turn`)

```mermaid
sequenceDiagram
  participant UI as Oberfläche
  participant O as Orchestrator
  participant S as Fallregeln (Python)
  participant K as Kunden-Agent (LLM)
  UI->>O: submit_turn(session_id, expected_version, request_id, text)
  O->>O: Länge, Version und Wiederholung prüfen
  O->>S: evaluate_turn → neuer Ärger/Vertrauen, Offenlegung, nächster Schritt zulässig?
  O->>O: Eskalation (Ärger 5) und Rundenlimit bestimmen
  O->>K: reply(sichtbare Fallinfos, Verlauf, Freigaben)
  K-->>O: {"text", "accepts_step"}
  O->>O: Ausgabe prüfen (Format, geschützte Begriffe, Zustimmung nur wenn zulässig)
  O->>O: ggf. Fallhinweis wörtlich einsetzen, Runde bestätigen, Version +1
  O->>O: Abschluss: escalation / agreement / turn_limit
  O-->>UI: SessionView
```

Fehler kommen immer als `SessionError` mit `code`, `message`, `retryable` und, wo möglich,
dem aktuellen Stand (`current`) zurück. Eine abgelehnte Runde verändert den Verlauf nicht.

## Ablauf der Feedback-Abfrage (`request_feedback`)

1. Nur nach Abschluss mit mindestens einer bestätigten Serviceantwort (Snapshot vorhanden).
2. Orchestrator setzt `feedback_status = running` und gibt die Sperre frei.
3. Bewertungs-Agent erhält nur Schwierigkeit, Abschlussgrund, Nachrichten und Rubrik,
   nicht die interne Fallreferenz.
4. `validate_feedback` prüft jede Aussage: Nachrichten-ID muss eine `trainee`-Nachricht sein,
   Zitat wird aus dem Original übernommen. Kritische Befunde (unbelegte Auszahlungszusage)
   ermittelt Python mit Originalbeleg.
5. Ergebnis `ready` oder `failed` (dann „Erneut versuchen“ mit `retryable = true`).

## Morphologische Box (v0.3)

Quellen: `docs/lecture/Morphologische Box (1).pdf` S. 1 (Optionen) und
`docs/lecture/Ergaenzende Erklaerungen zur Morphologischen Box.pdf` S. 1–3 (Ebenen und
Begriffe). Die Optionsnamen folgen der Zuordnung in `ISE_EINORDNUNG.md`, angepasst an v0.3.

| Ebene | Dimension | Option | Begründung im Code |
|---|---|---|---|
| Teilprozess (Dialogrunde, Feedback) | Process specification | Imperative process modelling | Feste Schritte in `Orchestrator.submit_turn` / `request_feedback`. |
| Teilprozess | Execution constraints | Strict (Zustand) · Strict & Soft (Modelltexte) | Typen, Versionen, Abschluss hart in Python; Ton und Formulierung frei, Format geprüft. |
| Teilprozess | Participating agents | Dedicated | Dialogrunde: Kunden-Agent; Feedback: Bewertungs-Agent, danach Coach-Agent. Keine Laufzeitauswahl. |
| Agent (Kunde, Bewertung, Coach) | Role | Specialist | Kunde formuliert Reaktion; Bewertung ordnet Kriterien Stufen und Belege zu; Coach gibt Tipp und Beispielformulierung zum Fokuskriterium. |
| Agent | Tools | keine selbst aufrufbaren Tools | Agenten liefern nur JSON; Python entscheidet und speichert. |
| Agent | Additional knowledge base | Examples | Kunde: sichtbare Fallinfos (`visible_case`); Bewertung: Rubrik aus `wissen/`. |
| Agent | Memory | Short-term | Flüchtiger Verlauf je Sitzung im Orchestrator; kein Lernprofil im anonymen Modus. |
| Agent | System insights | Selected observations | Kunde sieht Ärger/Vertrauen und Freigaben; Bewertung nur den Snapshot. |
| Agentengruppe | Responsibility distribution | Preassigned | Aufgaben je Agent im Code festgelegt. |
| Agentengruppe | Rights distribution | Preassigned | Agenten schlagen vor; Python bestätigt Runde, Abschluss, Hinweis, Belege. |
| Agentengruppe | Interaction structure | Deterministic | Reihenfolge fest programmiert; kein Manager-Agent. |

Die frühere **Regie-Rolle** ist in v0.3 kein LLM-Agent mehr, sondern die Python-Funktion
`scenarios_v03.evaluate_turn`. Der **Coach-Agent** läuft seit 02.12.2026 im Feedback-Teilprozess nach dem Bewertungs-Agenten: Python wählt das Fokuskriterium (erst „Übungsbedarf“, dann „Teilweise gezeigt“), prüft Länge und verbotene Zusagen; scheitert der Coach, bleibt das Feedback ohne `coaching` gültig. Ein Coach während des Gesprächs ist weiter nicht umgesetzt.

## Bekannte Schwachstellen (Stand Architekturreview 01.12.2026)

- ~~`training.py` mischt Altkern und gemeinsam genutzte Teile.~~ Behoben: Modellzugang in
  `llm_client.py`, Prüfregel in `pruefregeln.py`. `training.py` ist nur noch Altbestand.
- `FixtureOrchestrator` bildet die Zustandslogik des Orchestrators ein zweites Mal nach.
- ~~`streamlit_app.py` enthält die Zusammensetzung des Kerns und feste Fallbezüge.~~ Behoben:
  Zusammenbau in `core_factory.py`; Bezeichnungen für Schwierigkeit und Dimensionen in
  `scenarios_v03.py`, für Kriterien und kritische Regeln in `evaluation_v03.py`; ob ein Fall
  eine kritische Regel hat, liefert `scenarios_v03.critical_rule` aus der Fallkarte.
- `evaluation_v03.py` enthält im Prompt und in der Zeitspannen-Prüfung noch fallbezogene
  Sonderregeln (`bereavement`, `payout_missing`); bewusst erst nach dem Hackathon.
- ~~`beispiele/v03/` und `beispiele/person_b_v03/` sind identische Kopien.~~ Behoben: nur noch
  `beispiele/v03/` (gemeinsam für A und B).
