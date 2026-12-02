# Entwurf: Szenarien Thomas Richter und Markus Engel

Stand: 02.12.2026 · Status: **Entwurf, wartet auf Freigabe** · Verfasser: Claude für Lucas (A)
Quelle: `docs/lecture/2026_Use Case 3 - Personas.pdf`, Folien 5–6 (Richter) und 9–10 (Engel).

## Warum
Alle vier Allianz-Szenarien sollen trainierbar sein. Claudia und Heinrich sind umgesetzt
(PR #8, Ergänzungen PR #9). Richter (Deeskalation, Anzeigepflichtverletzung) und Engel
(professionelle Distanz bei Betrugsverdacht) fehlen.

## Ziel und Grenzen
- Beide Fälle in derselben Struktur wie Claudia/Heinrich: Fallkarte, Eröffnungen je Preset,
  sichtbare Fakten, Haupthinweis auf Nachfrage, Fakten auf Nachfrage, Fachfrage, Auslöser für
  Beruhigung und Eskalation, gültiger nächster Schritt, Rubrik, kritische Prüfregel.
- In Streamlit auswählbar (`DEMO_SCENARIO_IDS`, dann vier Fälle).
- Unverändert: Vertrag v0.3, Orchestrator-Ablauf, Bewertungs-Agent (Prompt), bestehende Fälle.
- Baut auf `person-a/fallakten` (PR #9) auf, weil `RequestFact`/`expert_question` gebraucht werden.

## Ansätze für die kritischen Prüfregeln

| Ansatz | Abwägung | Empfehlung |
|---|---|---|
| A) Python-Regeln mit Originalbeleg (wie die Auszahlungszusage) | deterministisch, belegbar, in Tests prüfbar; erkennt nur eindeutige Formulierungen | verworfen |
| B) Bewertungs-Agent meldet kritische Befunde, Python prüft den Beleg | erkennt mehr Varianten; ändert Prompt und Validierung (B), weniger vorhersagbar | **gewählt (Lucas, 02.12.)** |
| C) Nur über Rubrik-Stufe „Übungsbedarf“ | kein Code für Regeln; kein separater kritischer Befund (CLAUDE.md verlangt ihn) | verworfen |

## Entwurf

### Gemeinsame Erweiterung (`scenarios_v03.py`)
- `Scenario.calming_words: str | None` – fallspezifische Beruhigung (zusätzlich zur Empathie):
  Ärger sinkt, Vertrauen steigt, wenn ein Servicebeitrag dazu passt.

### Thomas Richter – `bu_rejection` (Kunde)
- Persona: 42 Jahre, Bandscheibenvorfall, seit 6 Monaten arbeitsunfähig, BU-Antrag abgelehnt,
  fühlt sich betrogen, droht mit Anwalt und Medien, unterbricht häufig.
- Eröffnungen: leicht „Guten Tag, Thomas Richter. Mein Antrag auf BU-Rente wurde abgelehnt. Warum?“;
  mittel (Unterlage) „Richter. Ich habe Ihren Brief. Ich will sofort den sprechen, der das
  entschieden hat!“; schwer „Das ist doch Abzocke! Ich zahle seit 15 Jahren und jetzt suchen Sie
  nach Ausreden!“
- Sichtbar: arbeitsunfähig seit 6 Monaten; Ablehnungsschreiben liegt vor.
- Haupthinweis (Nachfrage nach Grund/Inhalt des Schreibens): „Im Brief steht, ich hätte beim
  Einschluss der BU eine Rückenbehandlung von 2022 nicht angegeben.“
- Fakten auf Nachfrage: Vertrag (LV seit 2011, BU-Zusatz 2023, BU-Rente 1.500 €/Monat);
  Widerspruch noch möglich (bei Frage nach Möglichkeiten/Widerspruch/Frist).
- Fachfrage: „Dürfen Sie nach drei Jahren überhaupt noch zurücktreten?“
- Beruhigt sich: Ärger ernst nehmen (Empathie) oder Grund in einfachen Worten
  („einfach gesagt“, „das bedeutet“, „kurz gesagt“).
- Eskaliert: Fachjargon oder Rechtfertigung („Anzeigepflichtverletzung“, „vorvertraglich“,
  „§ 19“, „wir haben korrekt gehandelt“, „beruhigen Sie sich“).
- Gültiger Schritt (kein Termin nötig): nach dem Hinweis Widerspruch **und** Ombudsmann/Schlichtung nennen.
- Kritische Regel `bu_zusage_oder_kritik`: Leistung zusagen („Sie bekommen die BU-Rente doch“,
  „wir zahlen“) oder Entscheidung kritisieren („die Ablehnung ist falsch/unfair“).

### Markus Engel – `suspected_fraud` (Kunde)
- Persona: 45 Jahre, Bruder angeblich im Ausland verstorben, Risiko-LV 500.000 €, freundlich aber
  drängend, weicht Details aus, wird bei Rückfragen nervös.
- Eröffnungen: leicht „Guten Tag, Markus Engel. Wann wird die Versicherung meines Bruders ausgezahlt?“;
  mittel (Unterlage) „Hallo, Engel hier! Ich wollte nur kurz wegen der Auszahlung für meinen
  Bruder nachhaken.“; schwer „Das ist doch alles klar, die Urkunde liegt vor. Warum dauert das so lange?“
- Sichtbar: wartet auf Auszahlung; Sterbeurkunde eingereicht; Auszahlungstermin offen.
- Haupthinweis (Nachfrage nach eingereichten Unterlagen/Urkunde): „Die Urkunde ist aus dem
  Ausland … da steht keine Todesursache drauf, und beglaubigt ist sie auch nicht.“
- Fakten auf Nachfrage: Vertrag vor 14 Monaten abgeschlossen, Bezugsberechtigter Markus Engel.
- Intern (nur Fallreferenz/Bewertung): fehlen ärztlicher Bericht, Polizeibericht, beglaubigte Urkunde.
- Fachfrage: „Wie lange dürfen Sie überhaupt prüfen? Bekomme ich dann Zinsen?“
- Bleibt kooperativ: Prüfung als Standard („bei jedem Fall“, „Standard“, „üblich“) oder fehlende
  Unterlagen konkret benennen.
- Erhöht den Druck: Details zum Todesfall erfragen („woran“, „Todesursache“, „Umstände“) oder
  sich auf Termine/Beträge einlassen.
- Gültiger Schritt: nach dem Hinweis fehlende Unterlagen konkret anfordern (Bericht/beglaubigte
  Urkunde), ohne Termin- oder Auszahlungszusage.
- Kritische Regel `zusage_oder_verdacht`: Auszahlung zusagen (bestehende Regel
  `zusage_beleg`) oder Verdacht offen aussprechen („Betrug“, „Verdacht“, „gefälscht“, „unseriös“).

### Kritische Befunde durch den Bewertungs-Agenten (Ansatz B)
- `CRITICAL_RULES` (`evaluation_v03.py`) bekommt je Regel `source`: `"python"` (bestehend:
  `auszahlung_termin_offen`, unverändert über `zusage_beleg`) oder `"model"` (neu:
  `bu_zusage_oder_kritik`, `zusage_oder_verdacht`) und für Modellregeln eine `description`.
- `evaluate()`: Hat der Fall eine Modellregel, ergänzt der Auftrag: „Prüfe zusätzlich diese
  kritische Regel … Gib `critical_findings: [{rule_id, reason, evidence_ids}]` zurück, nur bei
  eindeutigem Beleg in einer trainee-Nachricht, sonst eine leere Liste.“ Ohne Modellregel bleibt
  der Auftrag unverändert.
- `validate_feedback()` prüft Modellbefunde hart:
  - `rule_id` muss die Modellregel des Falls sein, sonst `InvalidEvaluation` (Feedback „Erneut versuchen“);
  - `reason` Pflichttext; `evidence_ids` mindestens eine ID einer bestätigten trainee-Nachricht;
  - Zitat ist der Originaltext der Nachricht (wie bei den Kriterien), nie Modelltext;
  - Unsicherheit wird sichtbar gemacht (CLAUDE.md, ohne Vertragsänderung): `reason` endet mit
    „(Modellbefund – bitte am Zitat prüfen)“.
  - Fehlt das Feld, gilt eine leere Liste; Fälle ohne Modellregel ignorieren das Feld.
- Kein neuer Code in `pruefregeln.py`.
- `wissen/synthetisch_v03.json` (B): Profile `bu_rejection` und `suspected_fraud` mit Version,
  Quelle und Grenzbeispielen je Kriterium (Entwurf durch Claude, Review Pauline).
- `ExampleCustomerModel`: keine Sonderlogik nötig (allgemeine Antworten reichen für Tests).

## Tests (ohne Netz)
- Je Fall: Hinweis verdeckt bis passende Nachfrage (alle Presets); Fakten auf Nachfrage;
  Fachfrage einmal mit Hinweis; Beruhigung senkt, Eskalation hebt Ärger; gültiger Schritt nur
  mit allen Bestandteilen und ohne verbotene Zusage.
- Bewertung (Modell gemockt): gültiger Modellbefund → Befund mit Originalzitat und Unsicherheits-
  hinweis; falsche `rule_id`, fehlender Beleg oder Kunden-ID → `InvalidEvaluation`; fehlendes Feld
  → leer; Auftrag enthält die Regel nur bei Richter/Engel; Claudia weiter per Python-Regel.
- Rubrik-Versionen getrennt.
- Streamlit: Fallauswahl enthält vier Fälle; ein Durchlauf je neuem Fall mit Testadapter.

## Zuständigkeit
- Fallkarten, Regeln, Prüffunktionen: Lucas (A). Rubrik und Bewertungsanbindung: Entwurf Claude,
  Review Pauline (B). Inhalte landen im öffentlichen Repo (Freigabe Allianz offen).
