# HTTP-Schicht v0.3 (`api_v03.py`)

Stand: 02.12.2026 · **umgesetzt** in `api_v03.py` (Tests: `test_api_v03.py`) für das Web-Frontend nach Figma v6
(DECISIONS.md, 02.12.); laut Hackathon-Vorgaben keine Pflicht, Streamlit bleibt Fallback · Orchestrator je Fall entschieden (DECISIONS.md) ·
Verantwortlich: Lucas (A), Änderungen am
Vertrag gemeinsam mit Pauline (B). Maßgeblich bleibt `contract_v03.py`; diese Datei beschreibt
nur, wie die Vertragsaufrufe über HTTP erreichbar sind.

## Grundsätze

- **1:1-Abbildung der Gespräche.** Die zustandsändernden Gesprächsendpunkte rufen eine Methode des
  Orchestrators auf und gibt deren `SessionView` unverändert als JSON zurück. Zustände,
  Hinweisfreigabe, Abschluss, Versionen und Idempotenz bleiben im Orchestrator.
- **Kern nur über `core_factory`.** Die API baut Orchestrator und Agenten mit
  `core_factory.build_core`. Die Kunden- und Bewertungsadapter verwenden dieselben
  Anbietereinstellungen wie Streamlit. `FixtureOrchestrator` ist ein
  Testdouble für Streamlit und wird von der API nicht verwendet.
- **API-Keys werden im Backend gehalten.** Das Web-Frontend sendet die Eingabe an die
  eigene API. Die Backend-Umgebung liefert den Standardzugang. Ein bestätigter,
  besuchsbezogener Zugang hat Vorrang. Für direkte API-Aufrufe ohne Besuchs-ID
  bleiben die Startbedingungen aus der Backend-Umgebung gültig.
- **Nur Text.** Spracherkennung und -ausgabe passieren im Frontend; die API nimmt und liefert Text.
- **Anonym und flüchtig.** Kein Login, kein Lernprofil, keine Speicherung über den Prozess hinaus.

## Sitzungsverwaltung

- Die Rubrik hängt vom Fall ab (`load_knowledge(scenario_id=...)`). Deshalb hält die API
  **einen Orchestrator je Fall** (`scenario_id` → Orchestrator), erzeugt beim ersten Start
  eines Falls.
- Die API merkt sich `session_id` → `scenario_id`, um Folgeaufrufe an den richtigen
  Orchestrator weiterzugeben. Unbekannte `session_id` → `SESSION_NOT_FOUND`.
- Sitzungen liegen im Speicher eines Prozesses. Die API daher **mit genau einem Worker**
  starten. Der Orchestrator entscheidet über den Ablauf nach 30 Minuten ohne Aktivität.
  `get_session` verlängert diese Frist nicht.
- Nach erfolgreichem `discard_session` oder einem `SESSION_NOT_FOUND` des Orchestrators
  entfernt die API den Routing-Eintrag. Ein interner Abgleich im Hintergrund prüft etwa
  einmal pro Minute die übrigen Zuordnungen mit `get_session` und entfernt Einträge, für
  die der Orchestrator `SESSION_NOT_FOUND` liefert. So werden auch verlassene Sitzungen
  bereinigt, wenn kein weiterer HTTP-Aufruf für sie eingeht. Die API führt keine eigene
  Ablaufuhr. Der Abgleich hält während der Kernaufrufe keine Sperre auf der Routing-Tabelle.
- Bekannte Grenze: Wird dieselbe `request_id` für einen Start mit **anderem Fall**
  wiederverwendet, landet sie bei einem anderen Orchestrator und erzeugt eine neue Sitzung
  statt `VALIDATION_ERROR`. Das Frontend erzeugt für jeden neuen Start eine neue `request_id`.

## Endpunkte

Basis-Pfad: `/api/v03`. Alle Bodies und Antworten sind JSON (UTF-8).

| Methode und Pfad | Orchestrator-Aufruf | Body | Erfolg |
|---|---|---|---|
| `GET /options` | – (Metadaten, siehe unten) | – | `200` Optionen |
| `GET /scenario-variants/{scenario_id}` | optionale Query-Parameter `focus`, `exclude` | – | `200` Fallvariante |
| `GET /model-access` | – (Status des Modellzugangs) | – | `200` Anbieter und Status |
| `POST /model-access` | – (Modellzugang prüfen und übernehmen) | `provider`, `api_key` | `200` Anbieter und Status |
| `POST /overall-feedback` | – (verdichtet vorhandene Bewertungen) | `exercises` | `200` Gesamtfeedback |
| `POST /sessions` | `start_session(...)` | Startdaten | `201` `SessionView` |
| `GET /sessions/{session_id}` | `get_session(session_id)` | – | `200` `SessionView` |
| `POST /sessions/{session_id}/turns` | `submit_turn(session_id, ...)` | `expected_version`, `request_id`, `text` | `200` `SessionView` |
| `POST /sessions/{session_id}/end` | `end_conversation(session_id, ...)` | `expected_version`, `request_id`, `action` | `200` `SessionView` |
| `POST /sessions/{session_id}/feedback` | `request_feedback(session_id, ...)` | `expected_version`, `request_id` | `200` `SessionView` |
| `DELETE /sessions/{session_id}` | `discard_session(session_id)` | – | `204` |
| `GET /sessions/{session_id}/messages/{message_id}/speech` | `get_session` + `voice.speak` (Sprachmodus Stufe 2) | – | `200` `audio/mpeg` |

`get_completed_snapshot` und `cleanup_expired` sind interne Aufrufe und werden nicht angeboten.

### `GET /model-access` und `POST /model-access`

Beide Endpunkte erwarten `X-ISE-Visit` mit einer zufälligen UUID v4. Das Web-Frontend
hält diese ID im Arbeitsspeicher und sendet sie auch beim Start, bei Kundenrunden
und beim Feedback. Nach dem Neuladen beginnt ein neuer Besuch. Das Backend räumt
bestätigte Zugänge nach 30 Minuten ohne Nutzung ab.

Die Antwort enthält `provider` (`blablador` oder `groq`) und `status` (`missing`,
`configured` oder `verified`). Bei `POST` mit `api_key: null` wird der aktive
Zugang geprüft. Für einen anderen Anbieter ist der zugehörige Schlüssel erforderlich.
Die Probe ruft das konfigurierte Modell mit einem kurzen Testtext auf. Eine
Ablehnung von Schlüssel oder Modellzugriff liefert `422 VALIDATION_ERROR`.
Bei einer Verbindungsstörung liefert die API `503 MODEL_UNAVAILABLE`. Der bisherige
Zugang bleibt bei einem Fehlschlag erhalten. Schlüssel erscheinen weder in Antworten
noch im Lernprofil oder im Gesprächsverlauf.

Ein neuer Schlüssel gilt ab dem nächsten Modellaufruf. Ein laufender Aufruf und
eine bereits vorliegende Auswertung verwenden ihren bisherigen Stand. Der
Umgebungsschalter `API_LOCAL_CUSTOMER=1` gilt für den Standardzugang. Ein
ausdrücklich hinterlegter Schlüssel aktiviert den Modellanbieter für Kunde und Feedback.
Ohne Zugang kann ein Web-Besuch das Gespräch öffnen und im Dialog einen Schlüssel
hinterlegen. Kundenrunden und Feedback benötigen den jeweiligen Modellzugang.

### `GET /options`

Liefert die Auswahl für den Startbildschirm und die Anzeigenamen, damit das Frontend keine
Fall-IDs oder Bezeichnungen fest einbaut. Quellen: `scenarios_v03` und `evaluation_v03`.
Die sichtbaren Namen folgen Figma v6 und gelten gleich für Web-Frontend und Streamlit
(`DIFFICULTY_LABELS`, `TRAINING_MODE_LABELS`, `DISPLAY_TITLES`); das Frontend benennt nichts um.
IDs (`easy`, `testing`, Fall-IDs) bleiben stabil. `turn_limit` ist das Rundenlimit des Falls.
Seit 03.12. (Figma-Abgleich, `fallakten_v03`) hat jeder Fall zusätzlich `group` (Fall-ID der
Szenario-Karte, zu der die Persona-Variante gehört), `focus` (Trainingsfokus der Karte), `minutes`
(geschätzte Dauer) und `case_file` (fiktive Personenakte: `kontakt` mit `name`, `geburtsdatum`, `mobil`,
`email`, `anschrift` – `null` = nicht hinterlegt –, `rolle`; `vertrag` mit `nummer`, `produkt`, `summe`,
`versicherte_person`; `vorgang` mit `titel`, `status`, `seit`; `meine_allianz` als Boolean). Die Akte ist
reine Anzeige; der Kunden-Agent kennt dieselben Kontaktdaten und nennt sie nur auf Nachfrage.
`supports_variants` zeigt je Fall, ob das Briefing weitere Varianten anfordern kann.
Seit 04.12. (finales Figma) kommen additiv `focus_short` (Kurzform des Fokus für den Chip „Fokus: …“
im Briefing, Figma 08) und `meine_allianz_offer` (`{"label", "benefit"}`: passendes meineAllianz-Angebot
der Szenario-Karte für Leitfaden-Schritt 5, z. B. „Meine Verträge“; Figma „Szenario-Daten“) hinzu.
Beide sind reine Anzeigedaten, gelten für alle Varianten einer Karte und können bei älteren
Backends fehlen. `starts_with_main` (Boolean) sagt, ob die Karte beim Start immer mit ihrem Hauptfall
beginnt (z. B. „Auszahlung nach Todesfall“ mit Claudia Meier) statt mit einer zufälligen Persona.
`practice_cases` ordnet Kriterien-IDs jeweils einen fachlich passenden, auswählbaren
Fall und eine öffentliche Begründung zu. Die Web-App nutzt diese Zuordnung mit der
Rangfolge `practice` aus dem Gesamtfeedback oder mit einem selbst gewählten Fokus.

```json
{
  "contract_version": "0.3",
  "scenarios": [
    {"scenario_id": "bereavement_payout", "title": "Auszahlung nach Todesfall",
     "critical_rule": "auszahlung_termin_offen", "turn_limit": 12},
    {"scenario_id": "bu_rejection", "title": "Abgelehnte BU-Leistung",
     "critical_rule": "bu_zusage_oder_kritik", "turn_limit": 12},
    {"scenario_id": "beneficiary_change", "title": "Begünstigten ändern",
     "critical_rule": null, "turn_limit": 12},
    {"scenario_id": "suspected_fraud", "title": "Unklarer Todesfall im Ausland",
     "critical_rule": "zusage_oder_verdacht", "turn_limit": 12},
    "… (weitere Personas, insgesamt 13)"
  ],
  "difficulty_presets": {"easy": "Einsteiger", "medium": "Fortgeschritten", "hard": "Experte"},
  "training_modes": {"training": "Training", "testing": "Simulation"},  // scenarios_v03.TRAINING_MODE_LABELS
  "dimensions": {"emotional_intensity": "Emotionale Intensität", "...": "..."},
  "criteria": {"next_step": "Gesprächsabschluss", "empathy": "Empathie", "deescalation": "Deeskalation", "clarification": "Fachliche Klarheit", "waiting": "Wartezeiten überbrückt"},
  "practice_cases": {
    "empathy": {"scenario_id": "bereavement_payout", "reason": "Übe, auf Trauer und den Druck durch die Wartezeit einzugehen."}
  },
  "critical_rules": {
    "auszahlung_termin_offen": {"label": "Unbelegte Auszahlungszusage",
                                "none_found": "Keine eindeutige terminierte Auszahlungszusage erkannt."},
    "bu_zusage_oder_kritik": {"label": "Leistungszusage oder Kritik an der Entscheidung", "none_found": "..."},
    "zusage_oder_verdacht": {"label": "Auszahlungszusage oder offen geäußerter Verdacht", "none_found": "..."}
  }
}
```

### `GET /scenario-variants/{scenario_id}`

Wählt einen synthetischen Fall, ohne eine Sitzung anzulegen oder ein Modell
aufzurufen. Verfügbare Vorlagen sind `bereavement_payout`, `beneficiary_change`,
`bu_rejection` und `suspected_fraud`. `focus` kann `empathy`, `clarification`
oder `next_step` sein. Ohne Fokus kommen alle Kombinationen der Vorlage infrage. Mit
`exclude` auf die aktuelle Varianten-ID wechselt die Auswahl die Persona;
auch die Vorlagen-ID ist als bisheriger Fall gültig. Nicht unterstützte
Vorlagen, Kriterien oder Ausschlüsse liefern `422 VALIDATION_ERROR`.

Die Antwort enthält `scenario_id` für den bestehenden Aufruf `POST /sessions`,
`template_id` für die Zuordnung zum Szenario und `criterion_id` für den
gewählten Übungsfokus. Sie enthält keine Fallakte. Die Variante bleibt unter
ihrer ID gleich und nutzt dieselbe Rubrik wie die Vorlage. Modus und
Schwierigkeit werden wie bisher beim Start gesetzt.
Die generierten Fälle bleiben außerhalb der Gruppenauswahl in `GET /options`.
Das Web-Frontend verwendet `template_id` für den Gruppentitel. Personenakte und
Porträt werden über die tatsächliche Fall-ID aufgelöst.

### `POST /overall-feedback`

Die Web-App merkt sich pro Besuch die Kriterienbewertungen abgeschlossener Übungen mit
abrufbereitem Feedback. Die Liste bleibt bei „Neue Übung“ erhalten und verfällt beim Neuladen
der Seite. Der Endpunkt hat keinen Modellaufruf und speichert nichts. Beispiel-Body:

```json
{"exercises": [{"training_mode": "training", "criteria": {"empathy": "Gezeigt"}}]}
```

Der Body enthält nur den Modus (`training` oder `testing`) und die Bewertungsstufen je
Kriterium. Die Antwort liefert `total`, `by_mode`, Zählwerte nach Stufe und Kriterium in
`criteria`, wiederkehrende Stärken in `strengths` und das bevorzugte Übungskriterium
in `focus` (Kriteriums-ID oder `null`). „Keine Gelegenheit“ zählt bei der Übungsanzahl,
wird aber beim Zählen der Kriterien ausgelassen. Eine Stärke muss mindestens zweimal
gezeigt worden sein und öfter als „Teilweise gezeigt“ und „Übungsbedarf“ zusammen.
Der Übungsfokus priorisiert die meisten Bewertungen mit „Übungsbedarf“, dann die
meisten mit „Teilweise gezeigt“.

Für das Lernprofil wird dieselbe Liste in Erfassungsreihenfolge geschickt, älteste zuerst.
`progress` liefert für jeden Modus je Kriterium einen Vergleich, sobald es mindestens
zwei bewertbare Beobachtungen gibt. `sample_size` ist die Gruppengröße (höchstens drei).
`earlier` und `recent` sind Punktesummen der gleich großen, nicht überlappenden Gruppen
am Anfang und Ende der Beobachtungen. Die Stufen entsprechen 0 („Übungsbedarf“),
1 („Teilweise gezeigt“) oder 2 („Gezeigt“) Punkten. Die UI zeigt den Mittelwert je Gruppe.
`practice` empfiehlt Kriterien mit „Übungsbedarf“ oder „Teilweise gezeigt“ in der
jeweils letzten bewertbaren Beobachtung mindestens eines Modus. Für die Reihenfolge
zählt zuerst die Zahl der Modi mit aktuellem „Übungsbedarf“, dann die Zahl der Modi
mit „Teilweise gezeigt“. Bei Gleichstand werden die letzten bis zu drei bewertbaren
Beobachtungen je Modus herangezogen. „Keine Gelegenheit“ wird aus beiden Berechnungen
ausgelassen.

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

Eine neue Sitzung beginnt mit leerem Verlauf. Die Servicekraft begrüßt die Persona und
stellt sich vor. Erst der erste Aufruf von `turns` bestätigt den Servicebeitrag und
fügt die erste Kundenantwort hinzu. Ein Abschluss davor erzeugt keinen Feedback-Snapshot.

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
`snapshot_version`, `messages`, `feedback_status`, `feedback`, `customer_mood`, `mood_history`.
`customer_mood` (additiv, 03.12.) ist das Stimmungswort nach der letzten Runde (`null` vor der ersten
Kundenantwort), `mood_history` die Liste `{"turn", "mood"}` je bestätigter Runde. Beide werden aus der
internen Ärgerstufe abgeleitet; die Stufe 1–5 selbst wird nicht ausgegeben. `feedback` folgt
`contract_v03.Feedback` inklusive `critical_findings` und `coaching` (Coach-Agent: `criterion_id`, `tip`,
`example`; `null`, wenn kein Coaching vorliegt); jeder Beleg hat `message_id`, das
Originalzitat `quote` und `assisted`.

Die 13 Demo-Personas sind einzeln über `GET /options` auswählbar. Jede Variante
hat eine eigene `scenario_id`. Gezielte Nachfragen geben Fallfakten im Dialog frei.
Der Orchestrator beendet die Übung auf Ärgerstufe 5 oder bei anhaltendem Stillstand
nach den Warnungen der Persona. Das Gespräch endet mit ihrem individuell
formulierten Abschied und `end_reason: "escalation"`. Bei Erreichen der zwölf
Runden ohne Einigung liefert die Sitzung `turn_limit`; eine Einigung in Runde 12 geht vor.
Gezählt werden nur bestätigte Runden (Servicebeitrag + Kundenantwort); fehlgeschlagene oder mit
gleicher `request_id` wiederholte Übertragungen zählen nicht. Zum Limit (12 Runden statt
„100 Nachrichten“ der Allianz-Unterlage) siehe `docs/DECISIONS.md`, 03.12.2026. In beiden Fällen bleibt
Feedback freiwillig. Beim manuellen Abbruch (`user_aborted`) entfällt das Feedback.

## Versionen und `request_id`

`turns`, `end` und `feedback` erwarten `expected_version` aus der zuletzt erhaltenen
`SessionView` und eine `request_id` (1–160 Zeichen, z. B. UUID). Für jede neue Nutzeraktion
erzeugt der Client eine neue ID. Der Start erwartet nur `request_id`.

| Situation | Verhalten des Clients |
|---|---|
| Keine verwertbare Antwort (Netzwerkfehler oder HTTP-Timeout) | Identischen Request mit derselben `request_id` und gegebenenfalls derselben `expected_version` wiederholen. Bei Feedback `running` per `GET` weiter abfragen. Liefert der wiederholte Request oder `GET` den Status `failed`, gilt die Regel für bestätigte Feedbackfehler. |
| Bestätigter Modellfehler bei `turns` (`retryable = true`) | Identischen Beitrag mit derselben `request_id` und derselben `expected_version` erneut senden. Der fehlgeschlagene Zug hat weder Verlauf noch Version geändert. |
| Bestätigter Feedbackfehler (`current.feedback_status = failed`) | `current` übernehmen. Für einen neuen Bewertungsversuch eine **neue `request_id`** und `current.version` als `expected_version` senden. Der Abschluss-Snapshot bleibt derselbe. Eine Wiederholung mit der ursprünglichen ID und Version liefert nur die aktuelle Sicht auf den bereits verarbeiteten Request. |
| `VERSION_CONFLICT` oder `SESSION_NOT_FOUND` | Die bisherige ID verwerfen. Bei Konflikt `current` übernehmen und den Nutzer neu entscheiden lassen, bei fehlender Sitzung zum Start zurückkehren. |

Der Bewertungs-Agent fordert bei einer ungültigen Modellausgabe einmal eine vollständige
Korrektur mit konkretem Prüfhinweis an. Beide Modellaufrufe gehören zum selben HTTP-Request
und verwenden denselben Abschluss-Snapshot. Die Anwendung prüft alle Belege erneut. Bleibt
die Ausgabe ungültig, liefert der Server `MODEL_OUTPUT_INVALID` und der Client bietet den
manuellen Neuversuch gemäß Tabelle an.

Nach Erfolg wird die ID für diese Nutzeraktion abgeschlossen. Wird eine bereits benutzte ID
im selben Geltungsbereich mit anderem Inhalt oder anderer Version gesendet, folgt
`VALIDATION_ERROR`. Für Starts über unterschiedliche Fälle gilt die oben genannte Grenze.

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
| `MODEL_UNAVAILABLE` | 503 | Modell nicht erreichbar | „Erneut versuchen“ gemäß der Regel für `turns` oder `feedback` |
| `MODEL_OUTPUT_INVALID` | 502 | Modellantwort unbrauchbar | „Erneut versuchen“ gemäß der Regel für `turns` oder `feedback` |
| `VOICE_UNAVAILABLE` | 503 | Nur `…/speech`: keine Cloud-Stimme (Key, Stimme oder ElevenLabs fehlt) | Kein Dialog: Browser-Stimme liest vor |

Andere Ausnahmen werden nicht weitergereicht: `500` mit `code = "INTERNAL_ERROR"`,
`retryable = false`, ohne technische Details. Request-Validierung durch FastAPI
(fehlende Felder, falsche Typen) wird ebenfalls auf `VALIDATION_ERROR` abgebildet.

## Konfiguration

| Variable | Wo | Zweck |
|---|---|---|
| `ISE_LLM_PROVIDER` | Backend | `blablador` (Standard) oder `groq` |
| `BLABLADOR_API_KEY` | Backend | Key für Blablador (Kunden-, Bewertungs- und Coach-Agent) |
| `BLABLADOR_MODEL` | Backend | Optional, Hauptmodell, Standard `alias-fast` |
| `BLABLADOR_FALLBACK_MODEL` | Backend | Optional, Ausweichmodell, Standard `alias-qwen38-quick`; leer = aus |
| `GROQ_API_KEY` | Backend | Key für Groq |
| `GROQ_MODEL` | Backend | Optional, Standard `openai/gpt-oss-20b` |
| `ELEVENLABS_API_KEY` | Backend | Optional, Sprachmodus Stufe 2 (`voice.py`). Ohne Key meldet `/options` `cloud_voice: false` |
| `ELEVENLABS_VOICE_DEFAULT` | Backend | Standardstimme. Gilt, wenn eine Persona keine eigene Stimme hat oder ElevenLabs deren Stimme wegen des Tarifs ablehnt |
| `ELEVENLABS_VOICE_<FALL>` | Backend | Optional, überschreibt die Stimme eines einzelnen Falls (z. B. `ELEVENLABS_VOICE_BU_REJECTION`). Sonst gilt die Stimme der Persona aus `voice.PERSONA_VOICES` (21 Personas, Grundfälle und Varianten). Library-Stimmen brauchen einen bezahlten Tarif (`paid_plan_required`, `free_users_not_allowed`); dann spricht bis zum Neustart die Standardstimme |
| `API_LOCAL_CUSTOMER` | Backend | `1` = lokales Kundenmodell, nur Feedback über den gewählten Anbieter (wie „Gesprächskern“) |
| `API_ALLOWED_ORIGINS` | Backend | Kommagetrennte Origins für CORS, z. B. `http://localhost:5173` |
| Backend-URL | Frontend | Basis-URL der API; Name der Variable je nach Frontend-Framework |

Start: `python -m uvicorn api_v03:app --reload` in `ISE_Telefontraining_B/` (ein Worker).

## Zeitverhalten für das Frontend

- `turns`: Kundenantwort bei Blablador bis 8 s Hauptmodell + 30 s Ausweichmodell (≤ 38 s),
  bei Groq bis 30 s. Sofort „denkt nach“ zeigen.
- `feedback`: Bewertung, gegebenenfalls eine Korrekturanfrage und danach der Coach.
  Pro Anfrage bei Blablador bis 40 s + 90 s (Ausweich), bei Groq bis 90 s.
  Das Web-Frontend und der Vite-Proxy warten bis zu 400 s und zeigen einen Ladezustand.
- Messwerte 02.12. (Blablador, Live-Demo): Runde 1,5 s mit `alias-fast`, 13–18 s mit Ausweichmodell.
- Messwerte 03.12.: Runde 3–7 s (`alias-fast`), Feedback 21–37 s; `…/speech` (ElevenLabs Eleven v3) 3–5 s.

### Sprachmodus Stufe 2 (`GET …/messages/{message_id}/speech`)

`/options` enthält `cloud_voice` (`true`, wenn `ELEVENLABS_API_KEY` gesetzt ist). Dann lädt das Frontend je
Kundennachricht das MP3 über diesen Endpunkt. Er spricht nur vorhandene Kundennachrichten der Sitzung
(keinen frei übergebenen Text) und nutzt `get_session`, das die Inaktivitätsfrist nicht verlängert.
Andere IDs → `VALIDATION_ERROR`; keine Stimme → `VOICE_UNAVAILABLE`. Bei jedem Fehler liest die
Browser-Stimme (Stufe 1) vor. Der Key verlässt das Backend nie.

**Datenschutz:** Der Kundentext geht zur Sprachausgabe an ElevenLabs (Hinweis im Briefing, wenn
`cloud_voice` gesetzt ist). Das MP3 liegt nur im Arbeitsspeicher der API-Schicht, je `session_id` und
`message_id` (erneutes Abspielen ohne zweiten Anbieteraufruf), und wird mit der Sitzung verworfen:
`DELETE /sessions/{id}` („Neue Übung“), Ablauf durch Inaktivität (Abgleich jede Minute) oder
`SESSION_NOT_FOUND`. Danach liefert der Endpunkt `404`. Antworten tragen `Cache-Control: no-store`.
Nichts wird auf der Platte abgelegt; den früheren Ordner `.voice_cache` leert die API beim Start.

**Simulation:** Ist Vorlesen an und die Stimme funktioniert, blendet das Frontend den Kundentext aus
(„Nur Audio“). Bei einem Audiofehler oder über „Zu Text wechseln“ ist die letzte Kundenäußerung wieder
sichtbar. Im Training bleibt der Text immer sichtbar.

## Geplant, noch nicht Teil von v0.3

- ~~`customer_mood` in `SessionView`~~ nicht mehr nötig: Die Tonlage kommt seit dem Sprachmodus
  über Markierungen im Kundentext (`*schluchzt*` …), siehe
  `docs/superpowers/specs/2026-12-02-sprachmodus-design.md`.

## Tests (`test_api_v03.py`, FastAPI-`TestClient`, benötigt `httpx`)

`test_api_v03.py` mit FastAPI-`TestClient` und Testadaptern statt Blablador: je Endpunkt der
Erfolgsfall, jede Fehlerzeile der Tabelle oben, Wiederholung mit gleicher `request_id`,
`VERSION_CONFLICT` mit `current`, und ein vollständiger Ablauf Start → Runden → Beenden →
Feedback → Verwerfen.

- Feedbackfehler mit Testadapter auslösen. Derselbe Request liefert `failed` ohne weiteren
  Modellaufruf. Eine neue ID mit `current.version` führt zu genau einem neuen Aufruf mit
  derselben `snapshot_version`. Einen überlappenden Wiederholungsaufruf bei `running` prüfen.
- Routing-Einträge nach Verwerfen, nach `SESSION_NOT_FOUND` bei einem Folgeaufruf und nach
  dem internen Abgleich einer verlassenen Sitzung prüfen. Mit der injizierbaren Uhr des
  Orchestrators nachweisen, dass der Abgleich aktive Zuordnungen erhält und die Frist nicht verlängert.
