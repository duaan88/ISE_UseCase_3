# Sprachmodus Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Kundenantworten mit ausdrucksstarker ElevenLabs-Stimme vorlesen und Antworten der Servicekraft per Mikrofon erkennen, mit dem Text-Chat als jederzeit funktionierendem Ausweg.

**Architecture:** Der Kunden-Agent schreibt Tonlage-Markierungen (`*schluchzt*` …) in seinen Text. Ein neues Randmodul `voice.py` wandelt sie in Eleven-v3-Audio-Anweisungen um, ruft ElevenLabs für Sprachausgabe und -erkennung auf und speichert Audio zwischen. Streamlit nutzt `voice.py`; Vertrag, Orchestrator und Bewertung bleiben unverändert.

**Tech Stack:** Python 3.10+, `urllib` (keine neue Abhängigkeit), ElevenLabs REST (`/v1/text-to-speech/{voice_id}`, `/v1/speech-to-text`), Streamlit 1.67 (`st.audio_input`, `st.audio(autoplay=True)`), `unittest`.

**Spec:** `docs/superpowers/specs/2026-12-02-sprachmodus-design.md`

## Global Constraints

- Vertrag v0.3, `orchestrator_v03.py`, `evaluation_v03.py`, `core_factory.py` unverändert.
- Erlaubte Markierungen genau: `*schluchzt*`, `*seufzt*`, `*zögert*`, `*laut*`, `*leise*`; zusätzlich `…` und `—` im Text. Höchstens zwei Markierungen je Antwort.
- Keys nur aus Umgebungsvariablen: `ELEVENLABS_API_KEY`; optional `ELEVENLABS_TTS_MODEL` (Standard `eleven_v3`), `ELEVENLABS_STT_MODEL` (Standard `scribe_v3`), `ELEVENLABS_VOICE_DEFAULT`, `ELEVENLABS_VOICE_<SCENARIO_ID in Großbuchstaben>`.
- Kein Key, keine Allianz-Inhalte im Repo (Repo ist öffentlich). Aufnahmen der Servicekraft nie auf Platte schreiben.
- Zwischenspeicher: `ISE_Telefontraining_B/.voice_cache/` (gitignored).
- HTTP-Zeitlimit 20 s. Fehler der Sprachausgabe → `None`, nie eine Ausnahme in die UI.
- Tests verbrauchen keine Credits: jeder HTTP-Aufruf über gepatchtes `voice.urlopen`.
- Code kommentiert, mit Autorenangabe je Abschnitt (Hackathon-Intro Folie 11), z. B. `# Autor: Lucas (A)`.
- Tests ausführen in `ISE_Telefontraining_B/`: `python -m unittest discover -q` (für Streamlit-Tests vorher `python -m pip install -r requirements-streamlit.txt`).

## Review Focus

1. **Leerer oder nur aus Markierungen bestehender Kundentext** (z. B. `*schluchzt*`): Sprachausgabe darf nicht abstürzen; `speak` liefert Audio oder `None`, Chat zeigt den Text. → Test in Task 2.
2. **Kein Stimmen-ID für einen Fall** (weder fallbezogene noch Standard-Variable): kein API-Aufruf, `speak` liefert `None`, App bleibt im Text. → Test in Task 2.
3. **Leere oder unverständliche Aufnahme** (Erkennung liefert leeren Text): Antwortfeld bleibt leer, Hinweis „Nichts verstanden – bitte erneut sprechen oder tippen“, kein `submit_turn`. → Test in Task 2 (`transcribe` wirft `VoiceError`) und Task 3.
4. **Streamlit lädt neu nach jeder Interaktion**: dieselbe Kundennachricht wird nicht erneut gesprochen, dieselbe Aufnahme nicht erneut erkannt. → Test in Task 3.
5. **Kontingent erschöpft / HTTP 401, 429, 5xx** mitten in der Demo: Text-Chat läuft weiter, Hinweis „Stimme gerade nicht verfügbar“. → Test in Task 2 und Task 3.

---

### Task 1: Tonlage-Markierungen im Kunden-Agenten

**Files:**
- Modify: `ISE_Telefontraining_B/customer_v03.py` (Prompt `_PROMPT`, `CustomerAgent.reply`, `ExampleCustomerModel.antwort`)
- Test: `ISE_Telefontraining_B/test_v03.py` (neue Klasse `MarkerTests`)

**Interfaces:**
- Produces: `customer_v03.MARKERS: tuple[str, ...] = ("schluchzt", "seufzt", "zögert", "laut", "leise")`; `customer_v03.clean_markers(text: str) -> str`.

- [ ] **Step 1: Write the failing tests** in `test_v03.py`

```python
class MarkerTests(unittest.TestCase):
    def test_erlaubte_markierungen_bleiben(self):
        from customer_v03 import clean_markers
        self.assertEqual(clean_markers("*schluchzt* Ich warte … seit Wochen."), "*schluchzt* Ich warte … seit Wochen.")

    def test_unbekannte_markierungen_werden_entfernt(self):
        from customer_v03 import clean_markers
        self.assertEqual(clean_markers("*lacht* Das ist doch *seufzt* absurd."), "Das ist doch *seufzt* absurd.")

    def test_hoechstens_zwei_markierungen(self):
        from customer_v03 import clean_markers
        self.assertEqual(clean_markers("*seufzt* Ja. *zögert* Nein. *laut* Doch!"), "*seufzt* Ja. *zögert* Nein. Doch!")

    def test_beispielmodell_zeigt_tonlage_bei_hohem_aerger(self):
        # Auszahlungsfall, Anliegen offen, kein Hinweis, Ärger 4 → Antwort mit Markierung
        daten = {"eskalation": False, "angebot_zulaessig": False, "rundenlimit": False,
                 "anliegen_offengelegt": True, "fallhinweis": None, "aerger": 4,
                 "sichtbare_fakten": ["Die Auszahlung wurde angekündigt."]}
        self.assertIn("*seufzt*", json.loads(ExampleCustomerModel().antwort("Kunde", "", daten))["text"])
```

- [ ] **Step 2: Run** `python -m unittest test_v03.MarkerTests -v` → FAIL (`ImportError: clean_markers`).

- [ ] **Step 3: Implement** in `customer_v03.py`:
  - `MARKERS` und `clean_markers(text)`: `*wort*`-Muster per Regex; nur Wörter aus `MARKERS` behalten, und nur die ersten zwei; doppelte Leerzeichen und Leerraum am Rand entfernen.
  - In `CustomerAgent.reply` nach `reply = reply.strip()` und vor den bestehenden Prüfungen: `reply = clean_markers(reply)`; danach weiterhin 1–600 Zeichen prüfen.
  - `_PROMPT` um zwei Sätze ergänzen (exakt): „Drücke deine Tonlage passend zu Ärger und Gesprächsdynamik mit höchstens zwei dieser Markierungen aus: *schluchzt*, *seufzt*, *zögert*, *laut*, *leise*. Zögern darfst du auch mit … zeigen, ein Abbrechen mitten im Satz mit —.“
  - `ExampleCustomerModel`: Eskalationstext mit `*laut* ` voranstellen; Text „Ich brauche endlich Klarheit!“-Variante (aerger > 3) mit `*seufzt* ` voranstellen; Trauerfall-Text mit `*schluchzt* ` voranstellen.
  - Kommentar mit Autorenangabe über den neuen Abschnitten.

- [ ] **Step 4: Run** `python -m unittest discover -q` → alle Tests grün (bisher 101 mit Streamlit; neue Zahl notieren).

- [ ] **Step 5: Commit** `customer_v03.py`, `test_v03.py` — „Tonlage-Markierungen im Kunden-Agenten“.

---

### Task 2: Sprachschicht `voice.py`

**Files:**
- Create: `ISE_Telefontraining_B/voice.py`
- Create: `ISE_Telefontraining_B/test_voice.py`
- Modify: `.gitignore` (Zeile `ISE_Telefontraining_B/.voice_cache/`)

**Interfaces:**
- Consumes: Markierungsformat aus Task 1 (`*wort*`).
- Produces:
  - `class VoiceError(Exception)`
  - `TAGS: dict[str, str] = {"schluchzt": "[crying]", "seufzt": "[sighs]", "zögert": "[hesitates]", "laut": "[angry]", "leise": "[whispers]"}`
  - `voice_available() -> bool`
  - `voice_for(scenario_id: str) -> str | None` (fallbezogene Variable, sonst `ELEVENLABS_VOICE_DEFAULT`, sonst `None`)
  - `to_audio_tags(text: str) -> str`
  - `speak(text: str, scenario_id: str) -> bytes | None` (MP3)
  - `transcribe(audio: bytes, filename: str = "aufnahme.wav") -> str`
  - `AUDIO_DIR: Path = Path(__file__).with_name("beispiele") / "v03" / "audio"`
  - `fixture_audio(fixture: str, message_id: str) -> bytes | None` (liest `AUDIO_DIR / fixture / f"{message_id}.mp3"`, fehlt → `None`)

- [ ] **Step 1: Write the failing tests** in `test_voice.py` (alle HTTP über `patch("voice.urlopen")`, Umgebung über `patch.dict("os.environ", …, clear=False)`, Cache über `patch("voice.CACHE_DIR", <TemporaryDirectory>)`):
  - `test_markierungen_werden_zu_audio_anweisungen`: `to_audio_tags("*schluchzt* Ich … weiß nicht.") == "[crying] Ich … weiß nicht."`
  - `test_ohne_key_nicht_verfuegbar`: ohne `ELEVENLABS_API_KEY` → `voice_available()` ist `False`, `speak("Hallo", "payout_missing")` ist `None`, `urlopen` nicht aufgerufen.
  - `test_ohne_stimme_kein_aufruf`: Key gesetzt, keine Stimm-Variable → `speak(...)` ist `None`, kein Aufruf. *(Review Focus 2)*
  - `test_speak_ruft_elevenlabs_richtig_auf`: Key `"test"`, `ELEVENLABS_VOICE_PAYOUT_MISSING="v1"`; `urlopen` liefert `b"ID3audio"`; Ergebnis `b"ID3audio"`; Request-URL endet auf `/v1/text-to-speech/v1`, Header `xi-api-key: test`, JSON-Body `{"text": "[sighs] Hallo", "model_id": "eleven_v3"}` bei Eingabe `"*seufzt* Hallo"`.
  - `test_zweiter_aufruf_kommt_aus_dem_cache`: zweimal `speak` mit gleichem Text → `urlopen` genau einmal.
  - `test_nur_markierung_stuerzt_nicht_ab`: `speak("*schluchzt*", …)` liefert Bytes oder `None`, keine Ausnahme. *(Review Focus 1)*
  - `test_http_fehler_gibt_none`: `urlopen` wirft `HTTPError(…, 429, …)` → `None`. *(Review Focus 5)*
  - `test_transcribe_sendet_deutsch_und_liefert_text`: `urlopen` liefert `{"text": "Guten Tag"}`; Ergebnis `"Guten Tag"`; Body enthält `model_id` `scribe_v3`, `language_code` `de` und die Audiobytes.
  - `test_transcribe_leer_wirft_voiceerror`: Antwort `{"text": "  "}` → `VoiceError`. *(Review Focus 3)*
  - `test_aufnahme_wird_nicht_gespeichert`: nach `transcribe` ist `CACHE_DIR` leer.

- [ ] **Step 2: Run** `python -m unittest test_voice -v` → FAIL (`ModuleNotFoundError: voice`).

- [ ] **Step 3: Implement `voice.py`**
  - Basis-URL `https://api.elevenlabs.io`, Header `xi-api-key`, Zeitlimit 20 s, `Request`/`urlopen` wie in `llm_client.py`.
  - `speak`: `voice_available()` und `voice_for()` prüfen → sonst `None`; Text über `to_audio_tags`; Cache-Datei `CACHE_DIR / f"{sha256(f'{voice}|{model}|{text}').hexdigest()}.mp3"`; POST JSON `{"text", "model_id"}`, `Accept: audio/mpeg`; jede Ausnahme aus Netz/HTTP → `None` (mit `logging.warning`).
  - `transcribe`: multipart/form-data von Hand (Boundary per `uuid4().hex`; Felder `model_id`, `language_code=de`, Datei `file`); Antwort-JSON `text`; leer oder Fehler → `VoiceError("Nichts verstanden – bitte erneut sprechen oder tippen.")` bzw. `VoiceError("Spracherkennung gerade nicht verfügbar.")`.
  - `CACHE_DIR = Path(__file__).with_name(".voice_cache")`, beim Schreiben anlegen.
  - Modulkommentar: Rand der Architektur, Datenschutz (Aufnahme nur im Speicher), Autorenangabe.

- [ ] **Step 4: Run** `python -m unittest test_voice -v` → PASS; dann `python -m unittest discover -q` → alle grün.

- [ ] **Step 5: Commit** `voice.py`, `test_voice.py`, `.gitignore` — „Sprachschicht für ElevenLabs mit Zwischenspeicher“.

---

### Task 3: Sprachmodus in Streamlit

> **Vor Beginn klären:** Wer setzt diese Datei um – Pauline (B) oder Lucas mit Paulines Review? (offene Frage aus dem Entwurf)

**Files:**
- Modify: `ISE_Telefontraining_B/streamlit_app.py` (`start_form`, `render_session`, neue Hilfsfunktionen `speak_latest`, `voice_input`)
- Test: `ISE_Telefontraining_B/test_person_b_v03.py` (neue Klasse `VoiceUiTests`, Skip ohne Streamlit wie bestehende AppTests)

**Interfaces:**
- Consumes: `voice.voice_available`, `voice.speak`, `voice.transcribe`, `voice.fixture_audio`, `voice.VoiceError` (Task 2).
- Produces: Session-State-Schlüssel `voice_mode: bool`, `spoken_message_id: str | None`, `last_recording: str | None` (sha256 der Aufnahme).

- [ ] **Step 1: Write the failing tests** (`AppTest`, `voice`-Funktionen gepatcht):
  - `test_ohne_key_kein_sprachschalter`: kein Toggle „Sprachmodus“; Caption enthält „Sprachmodus nicht eingerichtet – Text-Chat aktiv“.
  - `test_eroeffnung_wird_einmal_gesprochen`: Key gesetzt, `voice.speak` gemockt (liefert `b"ID3"`), Sprachmodus an, Testgespräch „regular“ starten → `speak` bzw. `fixture_audio` genau einmal für `…-m001`; `app.run()` erneut → weiterhin einmal. *(Review Focus 4)*
  - `test_stimme_ausgefallen_text_laeuft_weiter`: `speak` liefert `None` → Caption „Stimme gerade nicht verfügbar“, Antwortfeld vorhanden, Runde per Text möglich. *(Review Focus 5)*
  - `test_leere_aufnahme_sendet_nicht`: `transcribe` wirft `VoiceError("Nichts verstanden – bitte erneut sprechen oder tippen.")` → Warnung sichtbar, Version unverändert. *(Review Focus 3)*

- [ ] **Step 2: Run** `python -m unittest test_person_b_v03.VoiceUiTests -v` → FAIL.

- [ ] **Step 3: Implement**
  - `start_form`: wenn `voice_available()` → `st.toggle("Sprachmodus")` mit Datenschutz-Caption (exakt): „Aufnahmen werden zur Erkennung an ElevenLabs gesendet und nicht gespeichert. Bitte nur fiktive Angaben sprechen.“; sonst Caption „Sprachmodus nicht eingerichtet – Text-Chat aktiv“.
  - `speak_latest(state, view)`: letzte Kundennachricht; wenn `id != state.spoken_message_id` → im Testgespräch `fixture_audio(fixture, id)`, sonst `speak(text, view["scenario_id"])`; Ergebnis `st.audio(audio, format="audio/mp3", autoplay=True)` und Caption „spricht“; `None` → Caption „Stimme gerade nicht verfügbar“; danach `spoken_message_id` setzen.
  - `voice_input(state)`: `st.audio_input("Antwort sprechen")`; neue Aufnahme (Hash ≠ `last_recording`) → `transcribe(getvalue())` → `state.draft = text`; `VoiceError` → `st.warning(str(exc))`. Senden bleibt der bestehende Knopf „Antwort senden“.
  - Während `act("submit_turn")` läuft: `st.spinner("denkt nach …")`; über `st.audio_input` Caption „hört zu“.
  - Testgespräch: `fixture` im Session-State merken (für `fixture_audio`).

- [ ] **Step 4: Run** `python -m unittest discover -q` → alle grün.

- [ ] **Step 5: Commit** `streamlit_app.py`, `test_person_b_v03.py` — „Sprachmodus in Streamlit mit Text-Chat als Ausweg“.

---

### Task 4: Audiodateien für Testgespräche, Abgabe-Doku, Entscheidungen

> **Voraussetzung:** ElevenLabs-Account mit Starter-Tarif (Weitergabe der Audiodateien), Stimmen nach Hörtest gewählt.

**Files:**
- Modify: `ISE_Telefontraining_B/voice.py` (CLI `python voice.py --fixtures`)
- Create: `ISE_Telefontraining_B/beispiele/v03/audio/<fixture>/<message_id>.mp3` (erzeugt, nur Kundennachrichten)
- Modify: `ISE_Telefontraining_B/README.md` (Abschnitt „So testen Sie“), `docs/DECISIONS.md`, `docs/ARCHITEKTUR.md`, `.github/CODEOWNERS`, `docs/PROGRESS.md`
- Test: `ISE_Telefontraining_B/test_voice.py`

**Interfaces:**
- Consumes: `voice.speak`, `voice.fixture_audio`, `fixture_v03.LABELS`, `fixture_v03.load_fixture`, `fixture_v03.SCENARIO_ID`.

- [ ] **Step 1: Write the failing tests** in `test_voice.py`:
  - `test_jede_kundennachricht_der_testgespraeche_hat_audio`: für jedes `name in LABELS` und jede Nachricht mit `role == "customer"` liefert `fixture_audio(name, id)` Bytes. (Schlägt fehl, bis die Dateien erzeugt sind.)
  - `test_fixtures_cli_ueberspringt_vorhandene`: mit gepatchtem `speak` und temporärem Zielordner erzeugt `generate_fixture_audio(target: Path) -> int` nur fehlende Dateien und liefert deren Anzahl.

- [ ] **Step 2: Run** `python -m unittest test_voice -v` → FAIL.

- [ ] **Step 3: Implement** `generate_fixture_audio(target: Path = AUDIO_DIR) -> int` und `if __name__ == "__main__"` mit `--fixtures`; **dann einmal mit echtem Key ausführen** (`python voice.py --fixtures`), Dateien prüfen (Anhören, Größe > 0).

- [ ] **Step 4: Doku**
  - README „So testen Sie“: drei Stufen aus dem Entwurf (Abschnitt 5) mit Befehlen und Variablen; Hinweis auf Bildschirmvideo.
  - `docs/DECISIONS.md`: Eintrag „Sprachmodus mit ElevenLabs (Variante A), Tonlage über Markierungen statt `customer_mood`“ mit Begründung aus dem Entwurf.
  - `docs/ARCHITEKTUR.md`: `voice.py` als Randbaustein in Tabelle und Importgraph (Streamlit → voice; Kern unberührt).
  - `.github/CODEOWNERS`: `voice.py`, `test_voice.py` → `@LucasAV41`; `beispiele/v03/audio/` → `@LucasAV41 @Pauline2207`.
  - `docs/PROGRESS.md`: Stand, Tests (geplant/ausgeführt/bestanden), offene Punkte.

- [ ] **Step 5: Run** `python -m unittest discover -q` → alle grün; Graph: `"$USERPROFILE/.local/bin/graphify.exe" update .`

- [ ] **Step 6: Commit** — „Audiodateien für Testgespräche und Abgabe-Doku zum Sprachmodus“.

---

### Task 5: Hörtest und Zeitmessung (manuell, mit echten Keys)

- [ ] Fünf Markierungen auf Deutsch anhören (`speak` mit je einem Satz); unpassende Anweisungen in `voice.TAGS` ersetzen (z. B. `[hesitates]` → Pause über `…`), Modell ggf. per `ELEVENLABS_TTS_MODEL=eleven_v4` vergleichen.
- [ ] Zeit pro Runde messen (Erkennung + Kundenantwort Blablador + Stimme) für drei Runden; Ergebnis in `docs/PROGRESS.md`.
- [ ] Ein vollständiges Live-Sprachgespräch mit Feedback als Bildschirmvideo aufnehmen (Abgabe-Absicherung).
- [ ] Credit-Verbrauch im ElevenLabs-Account notieren.
