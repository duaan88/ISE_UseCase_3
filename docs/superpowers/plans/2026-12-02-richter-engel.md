# Szenarien Richter und Engel Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Thomas Richter (`bu_rejection`) und Markus Engel (`suspected_fraud`) als trainierbare Fälle mit Modell-geprüften kritischen Befunden.

**Architecture:** Fallkarten und Dynamik in `scenarios_v03.py` (neu `calming_words`), Demo-Beiträge in `demo_v03.py`, Rubrik-Profile in `wissen/`, Modellregeln über `CRITICAL_RULES[...]["source"] == "model"` in `evaluation_v03.py` (Auftrag + harte Validierung). Vertrag v0.3 unverändert.

**Tech Stack:** Python 3.10+, `unittest`, Streamlit `AppTest`.

**Spec:** `docs/superpowers/specs/2026-12-02-richter-engel-design.md`

## Global Constraints

- Werte, Eröffnungen, Hinweise, Fachfragen und Auslöser exakt wie im Entwurf.
- Modellbefund-Suffix exakt: ` (Modellbefund – bitte am Zitat prüfen)`.
- Zitat eines Modellbefunds = Originaltext der trainee-Nachricht.
- Kommentare mit Autorenangabe; Tests ohne Netz; Suite: `python -m unittest discover -q` in `ISE_Telefontraining_B/`.

## Review Focus

1. **Modell meldet Befund mit Kunden-ID oder unbekannter ID** → `InvalidEvaluation`. → Task 2.
2. **Modell liefert `critical_findings` bei Claudia/Heinrich** (keine Modellregel) → ignoriert, Python-Regel bleibt maßgeblich. → Task 2.
3. **Feld fehlt bei Richter/Engel** → leere Liste, kein Fehler. → Task 2.
4. **Frage nach Todesursache bei Engel** hebt Ärger, gibt aber nicht den Haupthinweis frei. → Task 1.
5. **Richter: nur Widerspruch ohne Ombudsmann** ist kein gültiger Schritt. → Task 1.

---

### Task 1: Fallkarten, Dynamik und Demo-Beiträge

**Files:** Modify `scenarios_v03.py`, `demo_v03.py`; Test `test_demo_cases_v03.py` (neue Klasse `RichterEngelTests`).

**Interfaces:**
- Produces: `Scenario.calming_words: str | None = None`; `SCENARIOS["bu_rejection"]`, `SCENARIOS["suspected_fraud"]` mit `card.kritische_regel` `"bu_zusage_oder_kritik"` bzw. `"zusage_oder_verdacht"`; `DEMO_SCENARIO_IDS` mit vier Fällen; `TURNS["bu_rejection"]`, `TURNS["suspected_fraud"]`.

- [ ] **Step 1: Failing tests**: Hinweis verdeckt bis passende Nachfrage (alle Presets; Anliegen-Frage, dann Nachfrage); Fakten auf Nachfrage (Richter „Seit wann besteht Ihr Vertrag?“ → „1.500 €“, „Welche Möglichkeiten haben Sie jetzt?“ → „Widerspruch“; Engel „Wann wurde der Vertrag abgeschlossen?“ → „14 Monaten“); Fachfrage einmal mit Hinweis; Beruhigung („Einfach gesagt: …“ bzw. „Diese Prüfung ist bei jedem Fall Standard.“) senkt Ärger; Eskalation („Das ist eine Anzeigepflichtverletzung nach § 19.“ bzw. „Woran ist Ihr Bruder gestorben?“) hebt Ärger; Engel-Todesursache gibt Hinweis nicht frei *(RF 4)*; Richter gültig nur mit Widerspruch **und** Ombudsmann *(RF 5)*; Engel gültig nur mit Anforderung fehlender Unterlagen und ohne Auszahlungszusage; `DEMO_SCENARIO_IDS` hat vier Fälle; `demo_v03`-Durchlauf beider Fälle mit `ExampleCustomerModel` endet mit `agreement`.
- [ ] **Step 2: Run** → FAIL.
- [ ] **Step 3: Implement** Fallkarten gemäß Entwurf; `calming_words` in `evaluate_turn`: `calmer = (empathic and …) or (scenario.calming_words and re.search(…))`; Demo-Beiträge, die mit dem Beispielmodell zur Einigung führen.
- [ ] **Step 4: Run** Suite → Tests, die wegen vier Demo-Fällen scheitern (Streamlit-Optionen, Profile), in Task 2 behandeln; alle übrigen grün.
- [ ] **Step 5: Commit**.

### Task 2: Rubriken und Modell-geprüfte kritische Befunde

**Files:** Modify `wissen/synthetisch_v03.json`, `evaluation_v03.py`, `test_modulgrenzen.py`, `test_streamlit_core_v03.py`; Create `test_kritische_modellbefunde.py`.

**Interfaces:**
- Consumes: Fall-IDs und Regel-IDs aus Task 1.
- Produces: `CRITICAL_RULES[rule]["source"]` (`"python"`/`"model"`), `["description"]` für Modellregeln; Profile `bu_rejection` (`richter-bu-0.1`) und `suspected_fraud` (`engel-pruefung-0.1`).

- [ ] **Step 1: Failing tests** (`test_kritische_modellbefunde.py`): gültiger Befund → Originalzitat, Suffix, `rule_id`; falsche `rule_id`, Kunden-ID, leere Belege → `InvalidEvaluation` *(RF 1)*; Feld fehlt → `[]` *(RF 3)*; Befund bei Claudia ignoriert, Python-Regel wirkt *(RF 2)*; `evaluate()` mit Mock-Modell: Auftrag enthält Regelbeschreibung und `critical_findings` nur bei Richter/Engel; Profile mit eigenen Versionen und gemeinsamen Kriterien.
- [ ] **Step 2: Run** → FAIL.
- [ ] **Step 3: Implement**; `test_modulgrenzen` auf Teilmenge der Pflichtschlüssel umstellen; `test_streamlit_core_v03` Profile und Optionszahl (4) ergänzen.
- [ ] **Step 4: Run** Suite → grün.
- [ ] **Step 5: Doku** (`DECISIONS`, `PROGRESS`, CODEOWNERS für `test_kritische_modellbefunde.py`) und **Commit**.
