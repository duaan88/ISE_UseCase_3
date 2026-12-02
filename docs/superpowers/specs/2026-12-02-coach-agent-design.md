# Entwurf: Coach-Agent im Feedback-Ablauf

Stand: 02.12.2026 · Status: **Entwurf, wartet auf Freigabe** · Verfasser: Claude für Lucas (A)

## Warum
Die Team-Diagramme (Sequenz: Backend → Bewertungs-Agent → Coach-Agent) zeigen einen Coach, der nach
der Bewertung Übungstipp und Beispielformulierung liefert. Umgesetzt sind bisher nur Kunden- und
Bewertungs-Agent. Jury-Kriterien: Komplexität des Multiagentensystems, Nachvollziehbarkeit der
Orchestrierung (Hackathon-Intro, Folie 10).

## Ansätze
| Weg | Entscheidung |
|---|---|
| 1) Coach automatisch im Feedback-Ablauf, Ergebnis als optionales Feld `coaching` im Feedback | **gewählt (Lucas, 02.12.)** |
| 2) Eigener freiwilliger Abruf (neue Methode, Status, Endpunkt) | verworfen: mehr Vertragsänderungen |
| 3) Coach füllt nur `next_practice` | verworfen: Beispielformulierung ohne Platz, Agent kaum sichtbar |

## Entwurf
- **Vertrag (additiv, A + B):** `contract_v03.Coaching(TypedDict)`: `criterion_id`, `tip`, `example`;
  `Feedback.coaching: Coaching | None`. `validate_feedback` setzt `coaching: None`, damit jede
  Bewertung das Feld hat. Alte Clients und Fixtures funktionieren weiter.
- **Neu `coach_v03.py` (A):**
  - `select_focus(report) -> str | None`: erstes Kriterium (Reihenfolge der Rubrik) mit
    „Übungsbedarf“, sonst mit „Teilweise gezeigt“; alles „Gezeigt“/„Keine Gelegenheit“ → `None`
    (kein Coach-Aufruf).
  - `coach(report, snapshot, rubric, model) -> Coaching | None`: Auftrag an das Modell (Rolle
    „Coach“) mit Fokuskriterium, Rubriktext, Bewertungsbegründung, Originalzitaten zum Kriterium,
    Gesprächsausgang. Erwartet JSON `{"tip", "example"}`.
  - Harte Prüfung: beide Felder Text, Tipp ≤ 300, Beispiel ≤ 250 Zeichen; Beispiel ohne terminierte
    Auszahlungszusage (`pruefregeln.zusage_beleg`); bei Fällen mit Modellregel steht deren
    Beschreibung als Verbot im Auftrag. Ungültig oder Modellfehler → `None` (nur Log, Feedback
    bleibt gültig).
  - `evaluate_and_coach(evaluation_input, *, evaluation_model, coach_model)`: ruft unverändert
    `evaluation_v03.evaluate` auf, ergänzt `report["coaching"]`.
- **Zusammenbau (`core_factory.py`):** Evaluator ist `evaluate_and_coach` mit demselben Modell für
  Bewertung und Coach (gleiche Zeitlimits, gleiches Ausweichmodell).
- **Streamlit (B, Umsetzung A, Review B):** Abschnitt „Coach: Übungstipp“ nach dem Feedback mit
  Kriteriumsname, Tipp und Beispielformulierung; ohne Coaching kein Abschnitt.
- **Testgespräch (Fixture):** bleibt ohne Coach (`coaching: None`).
- **Doku:** `docs/API.md` (Feld im Feedback), `docs/ARCHITEKTUR.md` (Coach-Agent, Morphologische Box:
  Teilprozess Feedback = Bewertung + Coach), `DECISIONS`, `PROGRESS`, CODEOWNERS.

## Tests (ohne Netz)
- `select_focus`: Übungsbedarf vor Teilweise; alles gezeigt → `None` und kein Modellaufruf.
- `coach`: gültige Antwort → `Coaching`; zu lang, kein JSON, fehlendes Feld, Zusage im Beispiel,
  Modellfehler → `None`; Auftrag enthält Fokuskriterium und Originalzitat, bei Richter/Engel das Verbot.
- `evaluate_and_coach`: Feedback bleibt gültig, wenn der Coach scheitert; `coaching` gesetzt, wenn er gelingt.
- Vertrag: `validate_feedback` liefert `coaching: None`.
- `core_factory`: Evaluator ist die Coach-Pipeline.
- Streamlit-AppTest: Abschnitt erscheint mit Tipp und Beispiel; ohne Coaching nicht.

## Grenzen
- Zusätzliche Wartezeit beim Feedback (ein weiterer Modellaufruf).
- Ob Tipps fachlich gut sind, zeigt nur ein Live-Test.
