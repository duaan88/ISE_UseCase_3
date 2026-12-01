# HTTP-Schicht v0.3 (`api_v03.py`)

Stand: 01.12.2026 · Entwurf vor der Umsetzung (Orchestrator je Fall entschieden, siehe DECISIONS.md) · Verantwortlich: Lucas (A), Änderungen am
Vertrag gemeinsam mit Pauline (B). Maßgeblich bleibt `contract_v03.py`; diese Datei beschreibt
nur, wie die Vertragsaufrufe über HTTP erreichbar sind.

## Grundsätze

- **1:1-Abbildung, keine eigene Logik.** Jeder Endpunkt ruft genau eine Methode des
  Orchestrators auf und gibt deren `SessionView` unverändert als JSON zurück. Zustände,
  Hinweisfreigabe, Abschluss, Versionen und Idempotenz bleiben im Orchestrator.
- **Kern nur über `core_factory`.** Die API baut Orchestrator und Agenten mit
  `core_factory.build_blablador_core`, genau wie Streamlit. `FixtureOrchestrator` ist ein
  Testdouble für Streamlit und wird von der API nicht verwendet.
- **API-Keys nur im Backend.** Das Web-Frontend spricht nie direkt mit Blablador.
- **Nur Text.** Spracherkennung und -ausgabe passieren im Frontend; die API nimmt und liefert Text.
- **Anonym und flüchtig.** Kein Login, kein Lernprofil, keine Speicherung über den Prozess hinaus.

## Sitzungsverwaltung

- Die Rubrik hängt vom Fall ab (`load_knowledge(scenario_id=...)`). Deshalb hält die API
  **einen Orchestrator je Fall** (`scenario_id` → Orchestrator), erzeugt beim ersten Start
  eines Falls.
- Die API merkt sich `session_id` → `scenario_id`, um Folgeaufrufe an den richtigen
  Orchestrator weiterzugeben. Unbekannte `session_id` → `SESSION_NOT_FOUND`.
- Sitzungen liegen im Speicher eines Prozesses. Die API daher **mit genau einem Worker**
  starten. Nach 30 Minuten ohne Aktivität verwirft der Orchestrator die Sitzung
  (`SESSION_NOT_FOUND`).
- Bekannte Grenze: Wird dieselbe `request_id` für einen Start mit **anderem Fall**
  wiederverwendet, landet sie bei einem anderen Orchestrator und erzeugt eine neue Sitzung
  statt `VALIDATION_ERROR`. Das Frontend erzeugt für jeden neuen Start eine neue `request_id`.

## Endpunkte

Basis-Pfad: `/api/v03`. Alle Bodies und Antworten sind JSON (UTF-8).

| Methode und Pfad | Orchestrator-Aufruf | Body | Erfolg |
|---|---|---|---|
| `GET /options` | – (Metadaten, siehe unten) | – | `200` Optionen |
| `POST /sessions` | `start_session(...)` | Startdaten | `201` `SessionView` |
| `GET /sessions/{session_id}` | `get_session(session_id)` | – | `200` `SessionView` |
| `POST /sessions/{session_id}/turns` | `submit_turn(session_id, ...)` | `expected_version`, `request_id`, `text` | `200` `SessionView` |
| `POST /sessions/{session_id}/end` | `end_conversation(session_id, ...)` | `expected_version`, `request_id`, `action` | `200` `SessionView` |
| `POST /sessions/{session_id}/feedback` | `request_feedback(session_id, ...)` | `expected_version`, `request_id` | `200` `SessionView` |
| `DELETE /sessions/{session_id}` | `discard_session(session_id)` | – | `204` |

`get_completed_snapshot` und `cleanup_expired` sind interne Aufrufe und werden nicht angeboten.

### `GET /options`

Liefert die Auswahl für den Startbildschirm und die Anzeigenamen, damit das Frontend keine
Fall-IDs oder Bezeichnungen fest einbaut. Quellen: `scenarios_v03` und `evaluation_v03`.

```json
{
  "contract_version": "0.3",
  "scenarios": [
    {"scenario_id": "payout_missing", "title": "Mein Geld ist noch nicht da",
     "critical_rule": "auszahlung_termin_offen"}
  ],
  "difficulty_presets": {"easy": "Leicht", "medium": "Mittel", "hard": "Schwer"},
  "training_modes": {"training": "Training", "testing": "Testing"},
  "dimensions": {"emotional_intensity": "Emotionale Intensität", "...": "..."},
  "criteria": {"empathy": "Empathie", "clarification": "Anliegen klären", "next_step": "Nächster Schritt"},
  "critical_rules": {
    "auszahlung_termin_offen": {"label": "Unbelegte Auszahlungszusage",
                                "none_found": "Keine eindeutige terminierte Auszahlungszusage erkannt."}
  }
}
```

### `POST /sessions`

Body entspricht den Schlüsselwortargumenten von `start_session`:

```json
{
  "contract_version": "0.3",
  "request_id": "5f0c…",
  "scenario_id": "payout_missing",
  "difficulty_preset": "medium",
  "usage_mode": "anonymous",
  "training_mode": "training",
  "coach_enabled": false,
  "profile_id": null,
  "consent_to_store": false
}
```

Im anonymen Textablauf sind `usage_mode`, `coach_enabled`, `profile_id` und
`consent_to_store` fest; andere Werte führen zu `VALIDATION_ERROR`.

### Folgeaufrufe

- `turns`: `text` mit 1 bis 2 000 Zeichen. Die Antwort enthält Servicebeitrag **und**
  Kundenantwort; ein abgelehnter Beitrag ändert den Verlauf nicht.
- `end`: `action` ist `"finish"` (Beenden) oder `"abort"` (Abbrechen).
- `feedback`: Nur nach `status = "completed"` mit `snapshot_version != null`. Der Aufruf
  wartet auf den Bewertungs-Agenten (bis etwa 90 s). Während er läuft, liefert
  `GET /sessions/{id}` `feedback_status = "running"`.

### Antwort `SessionView`

Genau die Felder aus `contract_v03.SessionView`: `contract_version`, `session_id`, `version`,
`usage_mode`, `training_mode`, `scenario_id`, `scenario_version`, `knowledge_version`,
`difficulty`, `coach_enabled`, `profile_id`, `consent_to_store`, `status`, `end_reason`,
`snapshot_version`, `messages`, `feedback_status`, `feedback`. `feedback` folgt
`contract_v03.Feedback` inklusive `critical_findings`; jeder Beleg hat `message_id`, das
Originalzitat `quote` und `assisted`.

## Versionen und `request_id`

Jede ändernde Aktion trägt `expected_version` (aus der zuletzt erhaltenen `SessionView`) und
eine `request_id` (1–160 Zeichen, z. B. UUID). Regeln für den Client, wie in
`streamlit_app.act`:

1. Für eine neue Nutzeraktion eine neue `request_id` erzeugen.
2. Schlägt der Aufruf fehl (Netzwerk, Timeout, `retryable = true`), **dieselbe** Aktion mit
   **derselben** `request_id` und derselben `expected_version` wiederholen. Der Orchestrator
   erkennt die Wiederholung und führt sie höchstens einmal aus.
3. Nach Erfolg, nach `VERSION_CONFLICT` und nach `SESSION_NOT_FOUND` die `request_id`
   verwerfen. Nach einem Fehler beim Feedback ebenfalls, weil der Fehlschlag die Version erhöht.
4. Bei `VERSION_CONFLICT` die mitgelieferte `current`-Ansicht übernehmen und den Nutzer neu
   entscheiden lassen.
5. Dieselbe `request_id` für eine andere Aktion → `VALIDATION_ERROR`.

## Fehler

Alle Fehler kommen als `SessionError` aus dem Kern und werden so ausgeliefert:

```json
{
  "error": {"code": "MODEL_UNAVAILABLE", "message": "Das Kundenmodell ist gerade nicht verfügbar.",
            "retryable": true},
  "current": { "...": "SessionView oder null" }
}
```

| `code` | HTTP | Bedeutung | Darstellung im Frontend |
|---|---|---|---|
| `VALIDATION_ERROR` | 422 | Ungültige Eingabe, Version oder `request_id` | Meldung am Eingabefeld |
| `SESSION_NOT_FOUND` | 404 | Sitzung verworfen oder abgelaufen | Zurück zum Start, „Neue Übung“ |
| `VERSION_CONFLICT` | 409 | Sitzung wurde inzwischen geändert | `current` übernehmen |
| `INVALID_STATE` | 409 | Aktion im aktuellen Zustand nicht erlaubt | `current` übernehmen, Meldung |
| `MODEL_UNAVAILABLE` | 503 | Modell nicht erreichbar | „Erneut versuchen“ (gleiche `request_id`) |
| `MODEL_OUTPUT_INVALID` | 502 | Modellantwort unbrauchbar | „Erneut versuchen“ |

Andere Ausnahmen werden nicht weitergereicht: `500` mit `code = "INTERNAL_ERROR"`,
`retryable = false`, ohne technische Details. Request-Validierung durch FastAPI
(fehlende Felder, falsche Typen) wird ebenfalls auf `VALIDATION_ERROR` abgebildet.

## Konfiguration

| Variable | Wo | Zweck |
|---|---|---|
| `BLABLADOR_API_KEY` | Backend | Pflicht für Kunden- und Bewertungs-Agent |
| `BLABLADOR_MODEL` | Backend | Optional, Standard `alias-fast` |
| `API_LOCAL_CUSTOMER` | Backend | `1` = lokales Kundenmodell, nur Feedback über Blablador (wie „Gesprächskern“) |
| `API_ALLOWED_ORIGINS` | Backend | Kommagetrennte Origins für CORS, z. B. `http://localhost:5173` |
| Backend-URL | Frontend | Basis-URL der API; Name der Variable je nach Frontend-Framework |

Start: `python -m uvicorn api_v03:app --reload` in `ISE_Telefontraining_B/` (ein Worker).

## Zeitverhalten für das Frontend

- `turns`: Kundenantwort bis 30 s (Zeitlimit des Kunden-Agenten). Sofort „denkt nach“ zeigen.
- `feedback`: bis etwa 90 s. Ladezustand zeigen; der HTTP-Client darf nicht früher abbrechen.

## Geplant, noch nicht Teil von v0.3

- `customer_mood` (Ärger 1–5) in `SessionView` für die Stimmung der Stimme im Sprachmodus.
  Vertragsänderung: nur gemeinsam (A + B), mit `contract_v03.py`, dieser Datei und Tests.

## Tests (bei der Umsetzung)

`test_api_v03.py` mit FastAPI-`TestClient` und Testadaptern statt Blablador: je Endpunkt der
Erfolgsfall, jede Fehlerzeile der Tabelle oben, Wiederholung mit gleicher `request_id`,
`VERSION_CONFLICT` mit `current`, und ein vollständiger Ablauf Start → Runden → Beenden →
Feedback → Verwerfen.
