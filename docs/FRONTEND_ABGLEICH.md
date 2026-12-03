# Abgleich Figma-Design ↔ Programm (Web-Frontend)

Stand: 02.12.2026 · Lucas (A) mit Claude Code · **Analyse, noch kein Code geändert.**
Grundlage Programm: Branch `docs/progress-api-stand` (= `main` `a6cb251` + Doku), Dateien
`contract_v03.py`, `orchestrator_v03.py`, `scenarios_v03.py`, `evaluation_v03.py`, `streamlit_app.py`,
`docs/API.md`. `api_v03.py` existiert **noch nicht** (nur Entwurf in `docs/API.md`).
Grundlage Figma: Datei „Allianz Gesprächstrainer – Mockup v1“, Seite **„v6 – Hackathon“** (`278:2054`).

> **Achtung:** `CLAUDE.md` verlinkt noch Seite „v4 – Konzept (Audio-first)“ (`60:3690`). Der neue
> Link zeigt auf v6. Dieses Dokument nimmt **v6 als gültig** an → siehe Frage W1.

---

## 1. Figma-Übersicht (nur Struktur, keine ganze Datei abgerufen)

**Seiten:** v1 Erster Entwurf · v2 Light Theme · v3 Glass · v4 Konzept (Audio-first) · v5 Fokus ·
v5.1 Workspace · **v6 Hackathon** (gültig). Prototyp-Start laut Lesehilfe: „v6 – kompletter Ablauf“ ab 01 Login.

**Screens auf v6** (1440 × 900; b/c/d/e = Variante desselben Schritts):

| Abschnitt | Frames |
|---|---|
| 1 Einstieg | 01 Login · 02 Einführung 1/3 Willkommen · 03 Einführung 2/3 Freiwillig & vertraulich (Lernprofil anlegen / **Ohne Profil fortfahren**) · 04 Einführung 3/3 Trainingsfokus |
| 2 Start | 05 Start (Kacheln Lerneinheiten, Training, Simulation, Lernpfad) · 05b Seitenleiste ausgeklappt |
| 3 Szenario und Fall | 06 Szenario wählen (4 Fallkarten + Dropdown Schwierigkeit) · 06b Einzelfall oder Lernpfad · 07 / 07b Fall wird vorbereitet · 08 Briefing Training · 08b Briefing Simulation · 07d / 08d Neue Variante · 07c / 08c / 08e Lernpfad |
| 4 Gespräch | 12 / 12b Verbindung wird aufgebaut · 13 Gespräch Training · 13b Fallinfos · 13c Mikrofon stumm · 13d Personenakte geöffnet · 14 / 14b / 14c / 14d Gespräch Simulation · 15 Verbindung unterbrochen · 16 Pause · 16b Warteschleife · 17 / 17b Beenden-Dialog · 17c Kundin hat aufgelegt |
| 5 Auswertung | 18 Feedback wird erstellt · 19 Feedback-Coach (Auswertung) · 19b im Lernpfad |
| 6 Lernen und Profil | 09 Lernen · 10 Lerneinheit (Video) · 11 Profil & Einstellungen · 11b Daten löschen · 04b Trainingsfokus anpassen |
| 0 Lesehilfe | „Vorgaben → Umsetzung“, „Szenario-Daten“, Backend-Architektur, „Bewusste Abgrenzung: Systemarbeit“ |

**Wiederkehrende Komponenten** (Abschnitt „Anhang · Komponenten“): Navigation schmal (Start, Szenarien,
Lernen, Profil) · Logo/meineAllianz · Personenakte (Suche / geöffnet) · Leitfaden-Leiste Schritt 1–6 ·
Schalter · Segment (Reihenfolge, Modus, Sprechtempo) · Zähler (Training/Simulation) · Schieberegler Zeit ·
Dropdown Schwierigkeit · Dropdown Szenario · Eingabe Passwort · Feedback/Kriterium (5 Varianten) ·
Feedback/Weiterlernen (Formulierungshilfen, Tipps, Lerneinheit, Gesprächsverlauf) · Fokus-Chip ·
Gesprächsleiste (Pause, Mikrofon, Beenden) · Dialog-Karte (Modal mit Primär-/Sekundäraktion).

**Variablen:** Nur fünf lokale Variablen „Glas/…“ (Fläche `#FFFFFF`, Fläche stark, Kante, Effekt
*Element* = Blur 20 + Schatten `#1B2A4A0F` 0/4/16, Effekt *Panel* = Blur 32 + Schatten `#1B2A4A14` 0/12/40).
**Keine Farb- oder Textstile, keine Bibliothekskomponenten.** Farben (Allianz-Blau, Grün/Gelb/Rot der
Bewertung, Pastell-Hintergründe) und Schriften sind direkt gesetzt → Tokens müssen beim Umsetzen aus
einzelnen Frames gelesen werden (Hinweis F10 an das Figma-Team).

**Grundcharakter des Designs:** *Audio-first.* Der Gesprächs-Screen hat **kein Texteingabefeld und keinen
Chatverlauf**; die Kundin erscheint als Avatar mit Live-Untertitel der letzten Äußerung, die Servicekraft
spricht über das Mikrofon. Das Programm ist dagegen ein **Textdialog** (MUST) mit optionalem Sprachmodus.

---

## 2. Funktionsliste des Programms

Quelle in Klammern. „Anzeige“ = was Streamlit heute zeigt.

### Aktionen (Orchestrator-Aufrufe)
| # | Funktion | Quelle |
|---|---|---|
| P1 | Optionen laden: 4 Fälle mit Titel, Schwierigkeit Leicht/Mittel/Schwer, Übungsmodus Training/Testing, 5 Dimensionen, 3 Kriterien, kritische Regeln | `scenarios_v03`, `evaluation_v03`; API `GET /options` |
| P2 | Übung starten (Fall, Schwierigkeit, Übungsmodus; anonym, ohne Coach, ohne Profil) | `start_session`; `POST /sessions` |
| P3 | Antwort senden (1–2 000 Zeichen) → Servicebeitrag + Kundenantwort in einer Runde | `submit_turn`; `POST …/turns` |
| P4 | Gespräch beenden (`finish` → `user_finished`) | `end_conversation`; `POST …/end` |
| P5 | Übung abbrechen (`abort` → Status `aborted`, kein Snapshot, kein Feedback) | `end_conversation`; `POST …/end` |
| P6 | Feedback freiwillig abrufen (nur `completed` mit Snapshot) | `request_feedback`; `POST …/feedback` |
| P7 | Feedback erneut versuchen nach `failed` (neue `request_id`) | `request_feedback` |
| P8 | Sitzung abfragen / Status nachladen (z. B. Feedback `running`) | `get_session`; `GET …/{id}` |
| P9 | Neue Übung (Sitzung verwerfen, zurück zum Start) | `discard_session`; `DELETE …/{id}` |
| P10 | Wiederholen einer Aktion mit gleicher `request_id` nach Netz-/Modellfehler | Orchestrator-Idempotenz, API.md |

### Automatische Abläufe im Orchestrator
| # | Funktion | Quelle |
|---|---|---|
| P11 | Gesprächsende durch Einigung (`agreement`) | `submit_turn` |
| P12 | Gesprächsende durch Eskalation: Ärger 5 in zwei Runden (`escalation`) – die Kundin „legt auf“ | `submit_turn` |
| P13 | Gesprächsende durch Rundenlimit (6 Runden, `turn_limit`) | `RUNDENLIMIT` |
| P14 | Hinweis-/Faktfreigabe, Fachfrage einmalig, Ärger 1–5 (nur intern, **nicht** in `SessionView`) | `scenarios_v03`, Orchestrator |
| P15 | Ablauf nach 30 min Inaktivität → `SESSION_NOT_FOUND` | `idle_seconds=1800` |

### Status und Fehler
| # | Funktion | Werte |
|---|---|---|
| P16 | Sitzungsstatus | `active`, `completed`, `aborted` |
| P17 | Endgrund | `agreement`, `user_finished`, `turn_limit`, `escalation`, `user_aborted` |
| P18 | Feedbackstatus | `not_requested`, `running`, `ready`, `failed` |
| P19 | Fehlercodes | `VALIDATION_ERROR` (Eingabe leer/zu lang, Version), `SESSION_NOT_FOUND`, `VERSION_CONFLICT`, `INVALID_STATE` (bereits beendet, kein Feedback möglich), `MODEL_UNAVAILABLE`, `MODEL_OUTPUT_INVALID`; API zusätzlich `INTERNAL_ERROR` |

### Anzeigen (Streamlit)
| # | Funktion |
|---|---|
| P20 | Fallwahl (Titel aus `scenario_options`) |
| P21 | Schwierigkeit wählen + Dimensionen anzeigen („Emotionale Intensität · 2 von 3“ …) |
| P22 | Übungsmodus Training/Testing wählen und anzeigen (im Kern derzeit **ohne Verhaltensunterschied**, nur gespeichert) |
| P23 | Chatverlauf mit Rollen „Servicekraft“ / „Kunde“ und Runde |
| P24 | Ladezustand „denkt nach …“ beim Senden (bis ca. 38 s) |
| P25 | Fehlermeldung oben, Entwurf bleibt bei wiederholbarem Fehler erhalten |
| P26 | Abschlusszustand „Gespräch beendet.“ / „Übung abgebrochen.“ |
| P27 | Leerer Zustand: „Für Feedback ist mindestens eine bestätigte Serviceantwort nötig.“ |
| P28 | Button „Feedback ansehen“ / „Feedback erneut versuchen“, Ladeinfo „Feedback wird erstellt.“ |
| P29 | Feedback: kritische Befunde (oder „keine gefunden“-Text), Kriterien mit Stufe (Gezeigt / Teilweise gezeigt / Übungsbedarf / Keine Gelegenheit), Begründung, **Belege mit Runde + Originalzitat** (+ „mit Coach-Hilfe“), Stärken, Verbesserungsvorschläge, nächster Übungsschritt, Coach-Übungstipp mit Beispielformulierung, Rubrik- und Gesprächsversion |
| P30 | Antwortzeiten „Letzte Gesprächsrunde · x s“, „Bewertung · x s“ |
| P31 | Sprachmodus-Schalter, „hört zu“ (Aufnahme → Text ins Antwortfeld), „spricht“ (Autoplay), Text-Fallback „Stimme gerade nicht verfügbar“, Datenschutzhinweis ElevenLabs |
| P32 | Ablauf-Wahl Testgespräch (feste Antworten, ohne Key) / Gesprächskern (lokales Kundenmodell) / Live-Gespräch |
| P33 | Modellanbieter Blablador/Groq + API-Key-Eingabe je App-Sitzung, „API-Key ändern“ |

---

## 3. Abgleich

Bewertung: **A** = in beiden → direkt umsetzbar · **B** = nur Programm → muss erreichbar bleiben ·
**C** = nur Figma → **nicht umsetzen** ohne Entscheidung · ⚠ = Widerspruch, siehe Abschnitt 4.

### Gruppe A – in beiden vorhanden

| Funktion | im Programm | im Figma (Frame) | API-Endpunkt | Bewertung / Hinweis |
|---|---|---|---|---|
| Fallwahl (4 Fälle) | P1, P20 | 06 Szenario wählen | `GET /options` | A ⚠ Titel weichen ab (W4); Bilder/Dauer/Tags siehe C |
| Schwierigkeit wählen | P2, P21 | 06 Dropdown Schwierigkeit, 08 Chip | `GET /options`, `POST /sessions` | A ⚠ Einsteiger/Fortgeschritten/Experte ≠ Leicht/Mittel/Schwer (W2) |
| Übungsmodus wählen | P2, P22 | 08/08b „So möchtest du üben“ | `POST /sessions` (`training_mode`) | A ⚠ Training/**Simulation** ≠ Training/**Testing**, und andere Bedeutung (W3) |
| Übung starten | P2 | 08 „Gespräch starten“ | `POST /sessions` | A; Lade-Screen 07 passt inhaltlich nicht (W8) |
| Kundenantwort anzeigen | P23 (letzte Kundennachricht) | 13 Live-Untertitel, Avatar | aus `SessionView.messages` | A (nur letzte Äußerung); Verlauf siehe B |
| Gespräch beenden mit Rückfrage | P4 | 17 / 17b „Gespräch beenden?“ + „Weiter üben“ | `POST …/end` `finish` | A ⚠ Button heißt „Beenden & Feedback erhalten“ (W5) |
| Kundin legt auf | P12 (`escalation`) | 17c „Frau Meier hat aufgelegt“ | `SessionView.end_reason` | A |
| Modellfehler mit Wiederholung | P10, P19 `MODEL_UNAVAILABLE`/`…_INVALID` | 15 „Verbindung unterbrochen“ + „Erneut verbinden“ + „Gespräch beenden“ | gleiche Anfrage erneut (`request_id`) | A ⚠ Wortlaut „Erneut verbinden“ vs. „Erneut versuchen“; automatischer Neuversuch nach 10 s ist laut API.md zulässig (gleiche `request_id`) (W6) |
| Feedback lädt | P28 `running` | 18 „Dein Feedback wird erstellt“ | `POST …/feedback`, `GET …/{id}` | A ⚠ „Noch etwa 10 Sekunden“ und Fortschrittsschritte sind nicht belegbar (bis ca. 3 min, W8) |
| Feedback je Kriterium mit Originalzitat + Runde | P29 | 19 „Auswertung je Kriterium – mit Originalzitaten“ („Runde 9“ + Zitat) | `SessionView.feedback.criteria[].evidence` | A ⚠ andere Kriterien und Stufen (W7) |
| Coach-Übungstipp mit Beispielformulierung | P29 `coaching` | 19 Weiterlernen „Formulierungshilfen“ / „Tipps fürs nächste Mal“ | `feedback.coaching` | A; Programm liefert **einen** Tipp, Figma zeigt „3“ + „2 weitere anzeigen“ → Zähler weglassen |
| Nächster Übungsschritt | P29 `next_practice` | 19 „Tipps fürs nächste Mal“ | `feedback.next_practice` | A (als Text, nicht als Lerneinheit) |
| Neue Übung | P9 | 19 „Erneut üben“, Navigation „Szenarien“, 08 „Zurück zu den Szenarien“ | `DELETE …/{id}`, dann `POST /sessions` | A; „Erneut üben“ = gleicher Fall + gleiche Einstellungen neu starten (kein Fachlogik-Anteil) |
| Fiktive Daten / Datenschutzhinweis | Untertitel „Anonyme Textübung mit fiktiven Fällen“ | 03, 19 Fußzeile „… werden gelöscht, sobald du diese Auswertung schließt“ | – | A; Text an flüchtige Sitzung anpassen (30 min Ablauf, Verwerfen) |
| Sprachausgabe „spricht“ | P31 | 13 „Frau Meier spricht“, Avatar | Frontend / API-Schicht | A (Sprachmodus-Stufe, nicht MUST) |
| Mikrofon „hört zu“ | P31 | 13 „Mikrofon an“, 13c „Mikrofon stumm“ | Frontend | A (Sprachmodus-Stufe) |

### Gruppe B – nur im Programm (muss im Web-Frontend erreichbar sein)

| Funktion | im Programm | Vorschlag im Design (ohne es zu verbiegen) | API-Endpunkt | Bewertung |
|---|---|---|---|---|
| **Texteingabe „Antwort senden“** | P3 (MUST) | In der unteren Gesprächsleiste (Pause · Mikrofon · Beenden) links ein Eingabefeld „Deine Antwort“ mit Senden-Button; Mikrofon füllt dasselbe Feld (wie Streamlit). Im Textmodus ist das Feld Standard. | `POST …/turns` | B ⚠ Kernwiderspruch (W9) |
| **Chatverlauf** | P23 | Untertitel-Karte im Avatar-Panel aufklappbar „Verlauf“ oder Inhalt des vorhandenen Akkordeons „Gesprächsverlauf“ (aus 19) auch im Gespräch; Rollen „Servicekraft“/„Kunde“ | `SessionView.messages` | B |
| Ladezustand „denkt nach …“ beim Senden | P24 | Badge oben rechts im Avatar-Panel wie „Frau Meier spricht“, Variante „Frau Meier denkt nach …“; Eingabe gesperrt | – | B (+ Hinweis F2) |
| Übung abbrechen (ohne Feedback) | P5 | Im Dialog 17 dritte, schlichte Textaktion „Übung abbrechen (ohne Feedback)“ unter „Weiter üben“ | `POST …/end` `abort` | B (+ F4) |
| Feedback **freiwillig** auf Klick | P6 | Nach „Gespräch beenden“ Abschluss-Karte im Stil von 17c: „Gespräch beendet“ + Primär „Feedback ansehen“ + Sekundär „Neue Übung“ | `POST …/feedback` | B ⚠ (W5) |
| Feedback erneut versuchen nach `failed` | P7 | Karte im Stil von 15 über Screen 18: „Feedback konnte nicht erstellt werden“ + „Erneut versuchen“ + „Neue Übung“ | `POST …/feedback` (neue `request_id`) | B (+ F3) |
| Endgrund Einigung / Rundenlimit | P11, P13 | Abschluss-Karte wie 17c mit Text je `end_reason` („Frau Meier ist zufrieden“, „Rundenlimit erreicht“) | `end_reason` | B (+ F4) |
| Abgebrochen-Zustand | P26 | Abschluss-Karte „Übung abgebrochen“ + „Neue Übung“, kein Feedback | `status=aborted` | B (+ F4) |
| Kein Feedback möglich (keine Serviceantwort) | P27 | Abschluss-Karte mit Hinweis statt „Feedback ansehen“ | `snapshot_version = null` | B (+ F5) |
| Kritische Befunde | P29 | Eigene Karte oberhalb „Auswertung je Kriterium“ im Stil der Kriterienzeile (rot, mit Zitat + Runde); bei keinem Befund der `none_found`-Text | `feedback.critical_findings` | B (+ F6) – fachliche Leitplanke, nicht weglassen |
| Begründung je Kriterium, Stärken, Verbesserungsvorschläge | P29 | In die aufklappbare Kriterienzeile (19) unter das Zitat | `feedback.*` | B |
| „Nicht bewertbar“ (Stimme, Pausen, Tempo) | Leitplanke CLAUDE.md | Kleine Zeile unter „Auswertung je Kriterium“ | – (fester Text) | B (+ F6) |
| Stufe „Keine Gelegenheit“ | P29 | eigene graue Stufe in der Kriterienzeile | `criteria[].level` | B (+ F7) |
| Schwierigkeitsdimensionen | P21 | Chip „Fortgeschritten“ im Briefing (08) aufklappbar mit 5 Dimensionen „x von 3“ | `SessionView.difficulty` | B |
| Fehler am Eingabefeld (leer, > 2 000 Zeichen, `VALIDATION_ERROR`) | P19 | Inline-Meldung unter dem Eingabefeld | – | B (+ F5) |
| Sitzung abgelaufen (`SESSION_NOT_FOUND`) | P15, P19 | Dialog im Stil von 15: „Übung nicht mehr verfügbar“ + „Neue Übung“ | – | B (+ F3) |
| `VERSION_CONFLICT` / `INVALID_STATE` | P19 | `current` übernehmen, kurze Hinweiszeile (Toast) | – | B |
| Text-Fallback bei Sprachfehler | P31 | Hinweiszeile in der Gesprächsleiste „Stimme gerade nicht verfügbar – Text aktiv“ | – | B (+ F2) |
| Datenschutzhinweis Spracherkennung | P31 | Unter „Mikrofon bereit“ im Briefing (08) | – | B |
| Antwortzeiten | P30 | Nicht im Design; nur im Entwicklermodus/Konsole | – | B (Diagnose, optional) |
| Testgespräch ohne Key, Gesprächskern, Anbieter + API-Key | P32, P33 | **Nicht** im Web-Frontend: Key nur im Backend (API.md), Gesprächskern über `API_LOCAL_CUSTOMER`. Testgespräch bleibt in Streamlit. | – | B ⚠ (W10) |

### Gruppe C – nur im Figma-Design (NICHT umsetzen, Entscheidung offen)

Aufwand: S < ½ Tag · M ≈ 1 Tag · L > 1 Tag. Betrifft: **F** = nur Frontend · **V** = Vertrag/API (`contract_v03.py`, `docs/API.md`, Tests A + B) · **BE** = Backend-Logik.

| # | Funktion | Frame | Scope (CLAUDE.md) | Aufwand | Betrifft |
|---|---|---|---|---|---|
| C1 | Login | 01 | außerhalb („kein produktiver Login“) | S | F (Attrappe) |
| C2 | Einführung 1–3, Wahl Lernprofil / ohne Profil | 02–04 | 02/03 als Info: CAN; Lernprofil: SHOULD | S (nur Info) / L (mit Profil) | F / BE+V |
| C3 | Trainingsfokus + Erfahrung wählen | 04, 04b | SHOULD (individuelle Schwierigkeit / Lernprofil) | L | BE+V |
| C4 | Start-Dashboard („18 Gespräche weiter“), Begrüßung mit Namen | 05, 05b | CAN (Dashboard) | M | BE+V |
| C5 | Navigation Start/Szenarien/Lernen/Profil | Komponente | Szenarien: A; übrige Einträge: außerhalb | S | F |
| C6 | Lernen, Lerneinheiten (Video), Fortschritt | 09, 10 | außerhalb | L | F + Inhalte |
| C7 | Profil & Einstellungen, Daten löschen | 11, 11b | SHOULD (löschbares Lernprofil) | L | BE+V |
| C8 | Lernpfad (mehrere Fälle, Anzahl, Reihenfolge, Zeit) | 06b, 07c, 08c, 08e, 19b | außerhalb | L | BE+V |
| C9 | „Neue Variante“ (KI-generierter Fall, andere Persona) | 07d, 08d, 19 | CAN (generierte Fälle) | L | BE+V |
| C10 | Fallkarten mit Personabild, Sparten-Tag, Dauer („10 Min“), Inhaltshinweis „Trauerfall“ | 06 | Bild/Tag: CAN; Inhaltshinweis: sinnvoll, aber neu | S (Bilder statisch) / S (Tags, Hinweis über `/options`) | F / V |
| C11 | Briefing: Trainingsfokus-Text, „So läuft jedes Gespräch ab“ (Leitfaden 6 Schritte, statisch) | 08 | CAN | S (statisch) / M (Fokus je Fall über `/options`) | F / V |
| C12 | Fallinfos im Gespräch (Ausgangslage, Erwartung, Ziel) | 13b | SHOULD (Training/Testing auf derselben Engine) | M | V (Fallkarte über `/options`) |
| C13 | Leitfaden-Leiste mit **aktuellem** Schritt | 13, 12, 17c | außerhalb (Schrittverfolgung = neue Fachlogik) | L | BE+V |
| C14 | Personenakte (Suche, Kontaktdaten prüfen, Vertrag, Vorgang, meineAllianz) | 13, 13d, 14c, 14d | außerhalb | L | BE+V |
| C15 | Stimmungsanzeige („Verärgert“), stimmungsabhängiger Avatar, Stimmungsfarbe | 13, 06 | „Danach: Sprachmodus“ (`customer_mood`) – laut API.md ersetzt durch Tonlage-Markierungen | M | V (Ärger in `SessionView`) |
| C16 | Stimmungsverlauf der Kundin je Runde in der Auswertung | 19 | außerhalb | M | V |
| C17 | Gesprächstimer (04:12), Dauer im Feedback (6:48 Min) | 13, 17, 19 | außerhalb (Timer im Client wäre möglich) | S | F |
| C18 | Pause mit angehaltener Zeit | 16 | außerhalb | S | F (Kern hat keine Uhr pro Runde) |
| C19 | Warteschleife, ungeduldige Kundin bei Stille | 16b | außerhalb | L | BE+V |
| C20 | Modus „Simulation“: nur Audio, keine Untertitel/Hilfen | 14, 14b–d, 12b, 17b | „Danach: Sprachmodus“ Stufe 1 | M | F (+ V, falls Training/Testing umgedeutet wird, W3) |
| C21 | Modus während des Gesprächs wechseln | 13 Kopf, 08 | außerhalb | M | BE+V (`training_mode` ist pro Sitzung fest) |
| C22 | „Verbindung wird aufgebaut“, Mikrofon erkannt | 12, 12b | Sprachmodus | S | F |
| C23 | Ergebniszeile „Teilweise gelöst“, Checkliste (Ursache erklärt, Rückruftermin …), „Leitfaden 5 von 6“ | 19 | außerhalb (neue Bewertungsdimension) | M–L | BE+V (Rubrik B) |
| C24 | Andere Kriterien (Gesprächsabschluss, Deeskalation, Fachliche Klarheit, Wartezeiten überbrückt) und 5-stufige Balken (Stärke/Solide/Üben) | 19 | Rubrik ist Sache von B; ⚠ W7 | M | BE+V |
| C25 | „Passende Lerneinheit“ | 19 | außerhalb | S (ohne Inhalte nicht sinnvoll) | F |
| C26 | „Mein Fortschritt“ | 19, 09 | CAN (Gesamtfeedback/Dashboard) | L | BE+V |
| C27 | Mehrere Formulierungshilfen („3“, „2 weitere anzeigen“) | 19 | – | M | BE (Coach) + V |
| C28 | Einstellungen Untertitel, Stimmungsfarbe, Leitfaden, Sprechtempo, Audiogeräte | 11 | Sprachmodus / außerhalb | M | F |

---

## 4. Widersprüche – bitte entscheiden (nicht still entschieden)

| # | Thema | Figma | Programm | Frage |
|---|---|---|---|---|
| W1 | Gültige Seite | Link → v6 Hackathon | CLAUDE.md → v4 | v6 gilt? Dann CLAUDE.md-Link anpassen. |
| W2 | Schwierigkeit | Einsteiger / Fortgeschritten / Experte | Leicht / Mittel / Schwer (`DIFFICULTY_LABELS`) | Welche Bezeichnung? Änderung wäre nur `DIFFICULTY_LABELS` (A) + Streamlit-Test – oder Figma anpassen. |
| W3 | Übungsmodus | Training (Avatar, Untertitel, Leitfaden, Fallinfos) / **Simulation** (nur Stimme) | Training / **Testing** – im Kern ohne Verhaltensunterschied | Name vereinheitlichen? Bedeutet „Simulation“ nur Darstellung (Frontend) oder anderes Kernverhalten? |
| W4 | Falltitel | „Auszahlung nach Todesfall“, „Abgelehnte BU-Leistung“, „Begünstigten ändern“, „Unklarer Todesfall im Ausland“ | „Auszahlungsverzögerung nach Todesfall“, „Ablehnung einer BU-Leistung“, „Begünstigtenwechsel nach Familienstreit“, „Verdacht auf Versicherungsbetrug (Todesfall)“ | Welche Titel? (Programm-Titel kommen aus der Fallkarte.) |
| W5 | Feedback freiwillig | „Beenden & Feedback erhalten“ – Feedback automatisch | Feedback **nur auf Klick** (MUST „freiwillig“) | Abschlusskarte mit „Feedback ansehen“ (Vorschlag B) – oder ein Button, der Beenden und Abruf als zwei Aufrufe auslöst? |
| W6 | Retry-Wortlaut | „Erneut verbinden“, automatischer Neuversuch nach 10 s | „Erneut versuchen“ (CLAUDE.md) | Wortlaut einheitlich „Erneut versuchen“? Automatischer Neuversuch gewünscht? |
| W7 | Kriterien und Stufen | 5 Kriterien, Balken, Stärke/Solide/Üben | 3 Kriterien (Empathie, Anliegen klären, Nächster Schritt), 4 Stufen | Frontend zeigt die Kriterien aus `/options` (Vorschlag). Figma-Team informiert? |
| W8 | Ladetexte | „Szenario-Agent erzeugt neuen Fall … noch etwa 5 s“; Feedback „noch etwa 10 s“ | Start ohne Generierung (fester Fall, sofort); Feedback bis ca. 90 s + Coach | Ladetexte auf tatsächliches Verhalten kürzen (keine Restzeit, keine Schrittliste)? |
| W9 | Eingabeform | Nur Sprache, kein Textfeld, nur letzter Untertitel | Textdialog ist MUST, Sprache optional am Rand | Textfeld + Verlauf wie in Gruppe B vorgeschlagen ins Gesprächs-Layout aufnehmen? |
| W10 | Modellzugang im Web | – | Streamlit fragt Anbieter + Key ab | Web: Key nur aus Backend-Umgebung (Vorschlag, entspricht API.md), Anbieter per `ISE_LLM_PROVIDER`? |
| W11 | Anrede/Name | „Gut gemacht, Max!“, Profilname | anonym, kein Name | Neutral formulieren („Gut gemacht!“)? |

---

## 5. Hinweise für das Figma-Team (fehlende Zustände)

| # | Fehlt | Wo |
|---|---|---|
| F1 | **Texteingabe und Chatverlauf** im Gespräch (Textmodus ist Pflicht, Sprache Zusatz) | 13 / 14 |
| F2 | Sprachzustand **„denkt nach“** (Kundenantwort bis 30–38 s); Text-Fallback „Stimme nicht verfügbar“; „hört zu“ als eigener Zustand neben „Mikrofon an“ | 13 |
| F3 | **Feedback fehlgeschlagen** mit „Erneut versuchen“; **Sitzung abgelaufen** (`SESSION_NOT_FOUND`) mit „Neue Übung“; Fehler beim Start der Übung | 18, 13, 08 |
| F4 | **Abbrechen ohne Feedback** und Zustand „Übung abgebrochen“; Gesprächsende durch **Einigung** und durch **Rundenlimit** | 17, 17c |
| F5 | **Feedback erst auf Klick** (Abschlusskarte „Gespräch beendet – Feedback ansehen“); leerer Zustand „kein Feedback möglich, keine Serviceantwort“; Eingabefehler (leer / zu lang) | 17 → 18 |
| F6 | **Kritische Befunde** mit Beleg und Unsicherheit; Zeile **„nicht bewertbar“** (Stimme, Pausen, Tempo im Textmodus) | 19 |
| F7 | Stufe „Keine Gelegenheit“; Begründung, Stärken, Verbesserungen je Kriterium | 19 |
| F8 | Ladezustand ohne feste Restzeit (Feedback dauert bis ca. 3 min) | 07, 18 |
| F9 | Bezeichnungen W2–W4, W6 vereinheitlichen | 06, 08, 15 |
| F10 | Farben und Schriften als Variablen/Stile anlegen (bisher nur „Glas/…“) | ganze Datei |

---

## 6. Umsetzungsplan (Vorschlag, erst nach Entscheidung)

**Voraussetzung:** `api_v03.py` gibt es noch nicht. Schritt 0 ist Lucas’ HTTP-Schicht nach `docs/API.md`
inkl. `test_api_v03.py`. Bis dahin arbeitet das Frontend gegen einen Mock des API-Clients.

**Framework (offen in CLAUDE.md):** Vorschlag **Vite + React + TypeScript**, Styling mit CSS-Variablen
(ohne UI-Bibliothek). Gründe: Vite-Port 5173 passt zum Beispiel in `API_ALLOWED_ORIGINS`, Typen lassen sich
1:1 aus `contract_v03.py` übernehmen, Komponenten passen zu den Figma-Komponenten, kein Server-Rendering
nötig. Backend-URL über `VITE_API_BASE_URL`. Alternative ohne Build: reines HTML/JS – einfacher, aber
Zustände und Fehlerfälle werden schnell unübersichtlich.

**Ordnerstruktur**
```
frontend/
  .env.example            VITE_API_BASE_URL=http://localhost:8000/api/v03
  src/
    api/client.ts         einziger Zugriff auf das Backend (fetch, request_id, Retry-Regeln)
    api/types.ts          SessionView, Feedback, Fehler – Spiegel von contract_v03.py
    api/mock.ts           Testdouble für Entwicklung ohne Backend
    tokens.css            Farben, Schrift, Radien, Glas-Effekte aus Figma
    components/           Button, Chip, Dropdown, Segment, GlassPanel, Dialog, Badge, ChatInput, …
    screens/              ScenarioSelect, Briefing, Conversation, Closing, FeedbackLoading, Feedback
    state/session.ts      View-Zustand (nur Anzeige, keine Fachlogik)
    App.tsx
  tests/                  Vitest: API-Client und Zustandsdarstellung
```

**Schritte** (`Schritt → Prüfung`)
1. Grundgerüst + Tokens (`tokens.css` aus Frames 06, 13, 19 via `get_design_context`, je Frame einzeln)
   → Prüfung: Token-Seite im Browser neben Figma-Screenshot.
2. Basiskomponenten (Button primär/sekundär/gefährlich, Chip, Dropdown, Segment, GlassPanel, Dialog, Badge,
   Kriterienzeile, Akkordeon, ChatInput) → Prüfung: Komponentenseite, visueller Vergleich.
3. API-Client + Typen + Mock (alle Endpunkte, `request_id` je Aktion, Wiederholung mit gleicher ID,
   neue ID nach `failed`, `current` bei Konflikt) → Prüfung: Vitest gegen Mock für jede Fehlerzeile aus API.md.
4. Screen „Szenario wählen“ (06, ohne C-Teile) + Schwierigkeit → Prüfung: Optionen kommen aus `GET /options`.
5. Screen „Briefing“ (08, Modus + Start, Dimensionen) → Prüfung: `POST /sessions` erzeugt Sitzung (echte API, Testadapter).
6. Screen „Gespräch“ (13 + Textfeld + Verlauf + „denkt nach“ + Beenden-Dialog + Abbrechen + Fehlerkarte 15)
   → Prüfung: kompletter Dialog mit `API_LOCAL_CUSTOMER=1` bis `agreement`, `escalation`, `turn_limit`, Abbruch.
7. Abschlusskarte + „Feedback ansehen“ + Lade-Screen 18 + Fehlerzustand → Prüfung: `running` → `ready` und `failed` → Retry.
8. Screen „Auswertung“ (19 mit kritischen Befunden, Belegen, Coach, „nicht bewertbar“, Neue Übung / Erneut üben)
   → Prüfung: jedes Zitat entspricht einer `trainee`-Nachricht; `DELETE` nach „Neue Übung“.
9. End-to-End-Abnahme (Live-Modell) + Streamlit-Gegenprobe → Prüfung: `python -m unittest discover -q`
   unverändert grün, Streamlit startet und läuft komplett durch.
10. Danach (nicht MUST): Sprachmodus Stufe 1 im Browser (C20/C22) nach Entscheidung.

**Unverändert bleiben:** Orchestrator, Agenten, Vertrag v0.3, `streamlit_app.py` (vollständiger Fallback).
Jede Änderung an Bezeichnungen (W2–W4) betrifft `scenarios_v03.py`/`evaluation_v03.py` und damit
Streamlit und Tests → nur gemeinsam mit Pauline.
