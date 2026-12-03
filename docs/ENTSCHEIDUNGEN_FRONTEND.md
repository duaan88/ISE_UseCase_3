# Entscheidungsliste: Widersprüche Figma ↔ Programm

Stand: 02.12.2026 · Grundlage: [FRONTEND_ABGLEICH.md](FRONTEND_ABGLEICH.md), Abschnitt 4 (W1–W11) und die
⚠-Hinweise aus Gruppe A (W12–W14).

**So ausfüllen:** Je Zeile **genau ein** `[ ]` durch `[x]` ersetzen. Eigene Variante in „Sonstiges“ eintragen.
★ = Empfehlung von Claude. „Betrifft“ zeigt, wer ändern muss: **F** = nur Web-Frontend,
**Figma** = Figma-Team, **A/B** = Code von Lucas/Pauline (inkl. Streamlit und Tests).

---

### W1 – Gültige Figma-Seite
| Wahl | Option | Betrifft |
|---|---|---|
| [x] | ★ v6 „Hackathon“ gilt; Link in `CLAUDE.md`/`AGENTS.md` auf v6 umstellen | Doku |
| [ ] | v4 „Konzept (Audio-first)“ gilt | Doku, Abgleich neu |

Sonstiges: …

### W2 – Bezeichnung der Schwierigkeit
| Wahl | Option | Betrifft |
|---|---|---|
| [ ] | Figma: **Einsteiger / Fortgeschritten / Experte** überall (auch Streamlit) | A (`DIFFICULTY_LABELS`), B (Streamlit-Tests) |
| [ ] | Programm: **Leicht / Mittel / Schwer** überall | Figma |
| [x] | ★ Figma-Begriffe nur in der Anzeige über `GET /options`, IDs `easy/medium/hard` bleiben → eine Änderung in `DIFFICULTY_LABELS`, gilt für Web und Streamlit gleich | A, B (Tests) |

Sonstiges: …

### W3 – Zweiter Übungsmodus
| Wahl | Option | Betrifft |
|---|---|---|
| [ ] | Figma: **Training / Simulation**; Simulation = nur Darstellung (keine Untertitel, Fallinfos, Hilfen), Kern bleibt gleich; Anzeigename für `testing` = „Simulation“ | A/B (Label), F |
| [ ] | Programm: **Training / Testing** überall | Figma |
| [ ] | Simulation mit eigenem Kernverhalten (z. B. ungeduldigere Kundin) | A (Kern, Tests), Vertrag – nicht in 2 Tagen |
| [x] | ★ Wie Option 1, aber „Simulation“ im Textmodus nur ohne Fallinfos/Leitfaden; „nur Audio“ erst mit Sprachmodus | A/B (Label), F |

Sonstiges: …

### W4 – Falltitel
| Programm (Fallkarte) | Figma | Wahl Programm | Wahl Figma |
|---|---|---|---|
| Auszahlungsverzögerung nach Todesfall | Auszahlung nach Todesfall | [ ] | [x] |
| Ablehnung einer BU-Leistung | Abgelehnte BU-Leistung | [ ] | [x] |
| Begünstigtenwechsel nach Familienstreit | Begünstigten ändern | [ ] | [x] |
| Verdacht auf Versicherungsbetrug (Todesfall) | Unklarer Todesfall im Ausland | [ ] | [x] |

★ Figma-Titel (kürzer, passen auf die Karten; „Betrug“ verrät den Fall nicht vorab). Betrifft A
(`scenarios_v03.py`, Fallkarte) und B (Tests mit Titeln) bzw. bei „Programm“ das Figma-Team.

Sonstiges: …

### W5 – Feedback nach dem Beenden
| Wahl | Option | Betrifft |
|---|---|---|
| [x] | Figma: „Beenden & Feedback erhalten“ startet Feedback automatisch | widerspricht MUST „freiwillig“ – nicht empfohlen |
| [ ] | ★ Beenden-Dialog: „Gespräch beenden“ → Abschlusskarte „Gespräch beendet“ mit **„Feedback ansehen“** und „Neue Übung“ | F, Figma (Abschlusskarte ergänzen) |
| [ ] | Beenden-Dialog mit zwei Buttons: „Beenden & Feedback ansehen“ und „Beenden ohne Feedback“ (zwei Aufrufe: `end` + `feedback`) | F, Figma |

Sonstiges: **Entschieden (Lucas, 02.12.):** Figma-Button „Beenden & Feedback erhalten“ (ruft `end`
und danach `feedback` auf) **plus** schlichte Textaktion „Beenden ohne Feedback“ und „Weiter üben“.
Auf der Abschlusskarte bleibt „Feedback ansehen“ erreichbar. So bleibt das Feedback freiwillig (MUST).

### W6 – Wiederholen nach Modellfehler
| Wahl | Option | Betrifft |
|---|---|---|
| [ ] | Figma: Button **„Erneut verbinden“** + automatischer Neuversuch nach 10 s | F |
| [ ] | Programm: Button **„Erneut versuchen“**, kein automatischer Neuversuch | Figma |
| [x] | ★ „Erneut versuchen“ + **ein** automatischer Neuversuch nach 10 s (gleiche `request_id`, laut API.md zulässig) | F, Figma (Wortlaut) |

Sonstiges: …

### W7 – Kriterien und Bewertungsstufen in der Auswertung
| Wahl | Option | Betrifft |
|---|---|---|
| [ ] | Figma: 5 Kriterien (Gesprächsabschluss, Empathie, Deeskalation, Fachliche Klarheit, Wartezeiten überbrückt) mit Stärke/Solide/Üben | B (Rubrik, Bewertung, Tests) – nicht in 2 Tagen |
| [x] | ★ Programm: Kriterien und Stufen kommen aus `/options` bzw. `feedback` (Empathie, Anliegen klären, Nächster Schritt; Gezeigt / Teilweise gezeigt / Übungsbedarf / Keine Gelegenheit); Figma-Layout (Zeile, Balken, Farbe) wird übernommen | F, Figma informieren |
| [ ] | Programm-Kriterien, aber Stufen in Figma-Wording umbenannt (Gezeigt → Stärke …) | B (Labels), F |

Sonstiges: …

### W8 – Ladetexte (Fall vorbereiten, Feedback erstellen)
| Wahl | Option | Betrifft |
|---|---|---|
| [ ] | Figma: Schrittliste („Szenario-Agent erzeugt …“) und Restzeit („noch etwa 10 s“) | inhaltlich falsch (kein Fall wird erzeugt, Feedback bis ca. 3 min) |
| [x] | ★ Figma-Layout, aber ehrliche Texte: Start ohne Lade-Screen (Start ist sofort), Feedback „Feedback wird erstellt – das kann bis zu 2 Minuten dauern“, ohne Schrittliste | F, Figma |
| [ ] | Lade-Screen 07 als kurze Überleitung behalten, Texte angepasst | F |

Sonstiges: …

### W9 – Antworten im Gespräch
| Wahl | Option | Betrifft |
|---|---|---|
| [ ] | Figma: nur Mikrofon, kein Textfeld, nur letzter Untertitel | widerspricht MUST Textdialog |
| [x] | ★ Textfeld + Senden in der Gesprächsleiste, Verlauf aufklappbar im Avatar-Panel; Mikrofon füllt das Textfeld (Text bleibt Fallback) | F, Figma |
| [ ] | Zwei Ansichten: Textmodus (Chat statt Avatar) und Sprachmodus (Figma-Layout) | F (doppelter Aufwand) |

Sonstiges: **Geändert 03.12. (Lucas):** Das Mikrofon läuft nach einem Klick im Dauerbetrieb und sendet
die Antwort nach einer Sprechpause (1,5 s) automatisch; nur ein erneuter Klick schaltet es aus. Textfeld
und „Senden“ bleiben als Fallback. Siehe DECISIONS.md (03.12.).

### W10 – Modellzugang im Web-Frontend
| Wahl | Option | Betrifft |
|---|---|---|
| [x] | ★ Key und Anbieter nur in der Backend-Umgebung (`ISE_LLM_PROVIDER`, `*_API_KEY`), keine Eingabe im Web | A (API) |
| [ ] | Key-Eingabe im Web, Übergabe je Sitzung an die API | A (API, Vertrag/API.md), Sicherheitsabwägung |
| [ ] | Wie Option 1, zusätzlich Start-Schalter „lokaler Kunde“ (`API_LOCAL_CUSTOMER`) für eine kostenlose Demo | A |

Sonstiges: …

### W11 – Persönliche Anrede
| Wahl | Option | Betrifft |
|---|---|---|
| [ ] | Figma: „Gut gemacht, Max!“, Profil-Kürzel „MK“ | widerspricht anonymem Modus |
| [x] | ★ Neutral: „Gut gemacht!“, kein Name, kein Profil-Kürzel | F, Figma |

Sonstiges: …

### W12 – Anzahl der Formulierungshilfen
| Wahl | Option | Betrifft |
|---|---|---|
| [ ] | Figma: Zähler „3“ und „2 weitere anzeigen“ | B/A (Coach liefert mehrere Tipps, Vertrag) |
| [x] | ★ Programm: ein Coach-Tipp mit Beispielformulierung, ohne Zähler | F |

Sonstiges: …

### W13 – Datenschutz-Hinweis in der Auswertung
| Wahl | Option | Betrifft |
|---|---|---|
| [ ] | Figma: „Audio und Transkript werden gelöscht, sobald du diese Auswertung schließt.“ | nur korrekt, wenn „Neue Übung“ verwirft; Verlassen ohne Klick → Ablauf nach 30 min |
| [x] | ★ „Das Gespräch wird nicht gespeichert und spätestens 30 Minuten nach der letzten Aktion gelöscht. Mit ‚Neue Übung‘ sofort.“ | F, Figma |

Sonstiges: …

### W14 – Ergebniszeile in der Auswertung („Teilweise gelöst“, Dauer, Leitfaden 5 von 6, Checkliste)
| Wahl | Option | Betrifft |
|---|---|---|
| [ ] | Figma komplett | A/B (neue Bewertungsdimension, Vertrag) – nicht in 2 Tagen |
| [x] | ★ Nur was das Programm liefert: Endgrund (Einigung / beendet / aufgelegt / Rundenlimit), Modus, Schwierigkeit; Dauer im Frontend gemessen | F |
| [ ] | Ergebniszeile weglassen | F |

Sonstiges: …
