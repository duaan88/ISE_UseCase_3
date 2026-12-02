# Entwurf: Sprachmodus mit ausdrucksstarker Cloud-Stimme

Stand: 02.12.2026 · Status: **Entwurf, wartet auf Freigabe** · Verfasser: Claude für Lucas (A)

## Absicht und Warum

Die Übung soll sich wie ein echtes Telefonat anfühlen: Die Servicekraft spricht, die Kundin
antwortet hörbar, und ihre Tonlage (Weinen, Zögern, Ärger) ist in der Stimme zu hören, nicht
nur als Text. Der Text-Chat bleibt vollständig erhalten und ist der Ausweg, wenn Mikrofon,
Stimme oder Anbieter ausfallen.

Bezug: Allianz-Baustein „Tonlage im Chat“ (Personas-PDF, Folie 1: Weinen als „*schluchzt*“,
Zögern als „…“, Unterbrechen als kurze Folgenachricht). Jury-Kriterien: Komplexität,
Nachvollziehbarkeit der Architektur, Backend-Performance, Live-Demo (Hackathon-Intro, Folie 10).

## Ziele

1. Kundenantworten werden mit ausdrucksstarker deutscher Stimme vorgelesen; die Tonlage folgt
   Markierungen im Kundentext.
2. Die Servicekraft kann per Mikrofon antworten; die Erkennung liefert Text für `submit_turn`.
3. Text-Chat funktioniert unverändert, auch ohne jeden Sprach-Key.
4. Prüfende können die Abgabe in drei Stufen testen (siehe „Abgabe und Testbarkeit“).

## Nicht-Ziele

- Keine Änderung an Vertrag v0.3, Orchestrator oder Bewertungs-Agent.
- Kein Feld `customer_mood` (Tonlage kommt über Markierungen im Text, siehe Ansatz).
- Kein Echtzeit-Sprache-zu-Sprache-Modell, kein Streaming, kein Unterbrechen während die
  Kundin spricht.
- Keine Bewertung von Stimme, Pausen, Sprechtempo der Servicekraft: weiter „nicht bewertbar“,
  weil nur das Transkript vorliegt.
- Umstellung auf die Allianz-Szenarien und der zweite LLM-Anbieter sind eigene Vorhaben.
- Kein Web-Frontend (laut Hackathon-Intro Folie 10/11 nicht verlangt).

## Anti-Ziele (wäre ein Fehlschlag, auch wenn es technisch läuft)

- Die Demo hängt an der Stimme: Fällt ElevenLabs aus, muss der Text-Chat ohne Neustart weiterlaufen.
- Keys im Code, im Repo (öffentlich!) oder im ILIAS-ZIP.
- Aufnahmen der Servicekraft werden gespeichert.
- Tests verbrauchen Credits.

## Rahmenbedingungen

- Kern verarbeitet nur Text; Sprache nur am Rand (CLAUDE.md, Architektur).
- Abgabe Fr 04.12., 11:45. Pitch mit Live-Demo um 13:00.
- Prüfende haben einen eigenen Blablador-Key (abgeklärt mit Tech Support, 02.12.).
- ElevenLabs-Tarif: Starter (30 000 Credits/Monat, ca. 30 Min. Audio) empfohlen; kostenlos
  nur ca. 10 Min. Abschluss und Zahlung erledigt das Team selbst.
- Streamlit 1.67 bietet `st.audio_input` (Mikrofon) und `st.audio(..., autoplay=True)`.
- Repo ist öffentlich: keine Allianz-Inhalte ohne Freigabe, keine Keys.

## Ansätze (betrachtet)

| Ansatz | Abwägung | Entscheidung |
|---|---|---|
| A) ElevenLabs für Stimme (Eleven v3, Audio-Anweisungen) und Erkennung (Scribe) | ein Account, sehr ausdrucksstark, Erkennung gut auf Deutsch; Kontingent knapp, v3 noch Alpha | **gewählt (Lucas, 02.12.)** |
| B) Fish Audio (Stimme) + Groq Whisper (Erkennung) | ausdrucksstark, Erkennung großzügig kostenlos; zwei Dienste, Stimme nur ca. 7 Min. kostenlos | Ausweich, falls A auf Deutsch nicht überzeugt |
| C) OpenAI/Azure-Stimme mit Stil-Anweisung | ein Account; meist kostenpflichtig, nicht geprüft | verworfen |
| Kostenlose Browser-/lokale Stimme | kein Weinen in der Stimme möglich | verworfen (Lucas: Cloud-Stimme gewünscht) |

Tonlage-Übergabe: **Markierungen im Kundentext** statt neuem Vertragsfeld. Vorteil: keine
Vertragsänderung unter Zeitdruck; dieselbe Markierung erfüllt im Chat den Allianz-Baustein und
steuert in der Stimme den Ausdruck.

## Entwurf

### Datenfluss einer Runde mit Sprache

```
Mikrofon (st.audio_input) ──► voice.transcribe(audio) ──► Text im Antwortfeld (editierbar)
                                                              │ „Antwort senden“
                                                              ▼
                                       Orchestrator.submit_turn(text)  (unverändert)
                                                              │
                                   SessionView: neue Kundennachricht mit Markierungen
                                                              ▼
              Chat zeigt Text inkl. *schluchzt*   +   voice.speak(text, scenario_id) ──► st.audio(autoplay)
```

### 1. Markierungen im Kundentext (`customer_v03.py`, A)

- Prompt des Kunden-Agenten ergänzen: Tonlage passend zu Ärger-Wert und Gesprächsdynamik mit
  einer kleinen, festen Menge an Markierungen ausdrücken, höchstens zwei je Antwort:
  `*schluchzt*`, `*seufzt*`, `*zögert*`, `*laut*`, `*leise*`, sowie `…` für Zögern.
  Unterbrechen: kurzer Satzabbruch mit `—`.
- Markierungen bleiben im Nachrichtentext (Vertrag unverändert; `text` ist weiterhin String).
- Validierung: unbekannte `*…*`-Markierungen entfernt der Kunden-Agent vor der Rückgabe
  (kein Fehler, damit die Runde nicht scheitert).
- `ExampleCustomerModel` erhält je eine Markierung in den emotionalen Antworten, damit Tests
  und Demo ohne Modell Tonlage zeigen.
- Der wörtlich eingesetzte Fallhinweis bleibt ohne Markierung.

### 2. Sprachschicht `voice.py` (neu, Rand der Architektur)

- `voice_available() -> bool`: `ELEVENLABS_API_KEY` gesetzt.
- `speak(text, scenario_id) -> bytes | None`:
  - Markierungen → ElevenLabs-Audio-Anweisungen (Tabelle unten), `…` und `—` bleiben im Text.
  - Stimme je Fall: `scenario_id` → `voice_id` (Tabelle im Modul, per Umgebungsvariable
    `ELEVENLABS_VOICE_<SCENARIO_ID>` überschreibbar).
  - Modell per `ELEVENLABS_TTS_MODEL` (Standard: Eleven v3).
  - Zwischenspeicher: Schlüssel = Hash aus Text, Stimme, Modell; Ablage in
    `ISE_Telefontraining_B/.voice_cache/` (gitignored). Treffer → kein API-Aufruf.
  - Fehler (Netz, Kontingent, 4xx/5xx) → `None` und Protokollmeldung; nie Ausnahme in die UI.
- `transcribe(audio_bytes) -> str`: ElevenLabs Speech-to-Text (Scribe), Sprache Deutsch.
  Fehler → `VoiceError` mit kurzer Meldung; die UI zeigt sie und lässt Texteingabe zu.
- HTTP über `urllib` wie `llm_client.py` (keine neue Abhängigkeit), Zeitlimit 20 s.
- Aufnahmen der Servicekraft werden nur im Speicher verarbeitet, nie geschrieben.

Abbildung Markierung → Audio-Anweisung (vorläufig, beim Hörtest feinjustieren):

| Markierung | Anweisung an Eleven v3 |
|---|---|
| `*schluchzt*` | `[crying]` |
| `*seufzt*` | `[sighs]` |
| `*zögert*` | `[hesitates]` |
| `*laut*` | `[angry]` |
| `*leise*` | `[whispers]` |

### 3. Kern-Zusammenbau

Keine Änderung an `core_factory.py`; die Sprachschicht hängt nicht am Orchestrator.

### 4. Streamlit (`streamlit_app.py`, B)

- Startbildschirm: Schalter „Sprachmodus“ nur sichtbar, wenn `voice_available()`; sonst Hinweis
  „Sprachmodus nicht eingerichtet – Text-Chat aktiv“.
- Datenschutzhinweis vor der ersten Aufnahme: Aufnahme wird zur Erkennung an ElevenLabs
  gesendet und nicht gespeichert; nur fiktive Angaben sprechen.
- Streamlit lädt bei jeder Aktion neu. Deshalb (Call von Claude):
  - Gesprochen wird nur die **neueste** Kundennachricht, und nur einmal: Die App merkt sich
    `spoken_message_id` in `st.session_state`. Die Eröffnung der Kundin (`…-m001`) wird beim
    Start ebenso gesprochen.
  - Eine Aufnahme wird nur einmal erkannt: Die App merkt sich den Hash der letzten Aufnahme.
- Im Gespräch:
  - `st.audio_input("Antwort sprechen")` → `transcribe` → Text landet im Antwortfeld;
    Servicekraft prüft und klickt „Antwort senden“ (bewusster Klick statt Auto-Senden, damit
    Erkennungsfehler korrigierbar sind und der Ablauf identisch zum Text-Chat bleibt).
  - Nach erfolgreicher Runde: `speak` für die neue Kundennachricht, `st.audio(autoplay=True)`.
    Zustandsanzeige „hört zu“ (Aufnahme), „denkt nach“ (Runde läuft), „spricht“ (Audio da).
  - `speak` liefert `None` → nur Text, Hinweis „Stimme gerade nicht verfügbar“.
- Chat zeigt Markierungen kursiv (`*schluchzt*` wird ohnehin als Markdown-Kursiv dargestellt,
  sofern Kundentexte als Markdown statt `st.text` gerendert werden – Entscheidung B).
- Testgespräch-Modus: spielt beigelegte Audiodateien ab (Stufe 1 unten), kein API-Aufruf.

### 5. Abgabe und Testbarkeit

| Stufe | Voraussetzung | Ergebnis |
|---|---|---|
| 1 | nur Python + Requirements | „Testgespräch“ mit Text **und** beigelegten Audiodateien der Kundenantworten |
| 2 | eigener Blablador-Key | Live-Gespräch und Feedback als Text-Chat |
| 3 | zusätzlich eigener ElevenLabs-Key | Live-Gespräch mit Sprache |

- Beigelegte Audiodateien: `beispiele/v03/audio/<fixture>/<message_id>.mp3`, einmalig mit
  `python voice.py --fixtures` erzeugt (Starter-Tarif: Weitergabe erlaubt; im kostenlosen Tarif
  Namensnennung nötig – vor dem Erzeugen prüfen).
- README-Abschnitt „So testen Sie“ mit den drei Stufen; Systeminfo-Skript aus ILIAS anpassen.
- Kurzes Bildschirmvideo eines Live-Sprachgesprächs als Absicherung in der Abgabe.

### 6. Tests (ohne Credits)

- `test_voice.py`: Markierungs-Abbildung; Zwischenspeicher-Treffer ohne HTTP; Fehler →
  `None`/`VoiceError`; Aufruf-Parameter (Stimme, Modell, Sprache) über gepatchtes
  `voice.urlopen`.
- `test_customer_v03`/`test_v03`: unbekannte Markierungen werden entfernt; erlaubte bleiben.
- Streamlit-AppTest: ohne `ELEVENLABS_API_KEY` kein Sprachschalter, Text-Chat unverändert;
  mit gepatchtem `voice` erscheint nach einer Runde ein Audio-Element.
- Manuell: Hörtest der fünf Markierungen auf Deutsch; Messung Zeit pro Runde
  (Erkennung + Kundenantwort + Stimme).

## Zuständigkeit (Vorschlag)

- `voice.py`, `test_voice.py`, Prompt/Markierungen in `customer_v03.py`: Lucas (A).
- Streamlit-Einbindung: Pauline (B) oder Lucas mit Paulines Review (CODEOWNERS).
- Hörtest und Stimmauswahl: gemeinsam, gern mit dem Figma-Team (Zustände „hört zu“/„denkt
  nach“/„spricht“ gleich benennen).

## Offen für den Umsetzenden (Calls von Claude, korrigierbar)

- Genaue Namen der Eleven-v3-Audio-Anweisungen und des Scribe-Modells aus der aktuellen
  ElevenLabs-Doku übernehmen; Tabelle oben ist vorläufig.
- Konkrete `voice_id` je Fall nach Hörtest.
- Ob `*…*`-Markierungen im Chat kursiv (Markdown) oder als Text erscheinen: Entscheidung B.
- Die festen Testgespräche in `beispiele/v03/` bleiben ohne Markierungen (gemeinsame Fixtures,
  Tests hängen daran); ihre Audiodateien klingen daher neutraler als Live-Antworten.
- Auto-Senden nach der Aufnahme ist bewusst nicht vorgesehen (Call von Claude, siehe Streamlit).

## Risiken

| Risiko | Gegenmaßnahme |
|---|---|
| Kontingent leer | Zwischenspeicher, Tests ohne Anbieter, Starter-Tarif, Text-Chat |
| Eleven v3 (Alpha) klingt auf Deutsch schlecht oder ist langsam | Hörtest heute; sonst Modell per Variable wechseln oder Ansatz B |
| Browser blockiert Autoplay | Abspielen folgt direkt auf Klick „Antwort senden“; sonst Play-Knopf sichtbar |
| Gesamtwartezeit zu lang | Messung; Kundenantworten kurz (1–3 Sätze); „denkt nach“ sofort anzeigen |
