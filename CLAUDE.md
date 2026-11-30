# CLAUDE.md – [Use Case 3 - ISE]

> Diese Datei liest Claude Code zu Beginn jeder Session. Kurz halten (< 150 Zeilen).
> Änderungen hier betreffen beide Teammitglieder → per Commit, nicht nur lokal.

## Kontext
- Uni-Projekt im Fach **Information Systems Engineering**, Hackathon-Woche [Datum].
- Team: [Name A] (GitHub: [user-a]), [Name B] (GitHub: [user-b]).
- Ziel: [1–2 Sätze: was soll am Ende der Woche laufen / präsentiert werden?]
- Bewertungskriterien: [falls bekannt, z. B. Modellierung, Architektur, Demo, Doku]

## Wichtige Quellen im Repo
- `docs/handover/` – Übergabeprotokolle aus früheren Ideen-Chats (Stand der Planung).
- `docs/lecture/` – Vorlesungsunterlagen. Methoden & Begriffe von hier bevorzugen
  (z. B. Modellierungsnotationen, Vorgehensmodelle), statt eigene zu erfinden.
- `docs/PROGRESS.md` – aktueller Stand, nächste Schritte, offene Fragen. **Immer lesen.**
- `docs/DECISIONS.md` – getroffene Architektur-/Designentscheidungen mit Begründung.

## Tech-Stack
- [Sprache / Framework / DB / Hosting – nach der ersten Planungssession ausfüllen]
- Starten: `[Befehl]`  ·  Tests: `[Befehl]`  ·  Lint: `[Befehl]`

## Coding Guidelines
Bias toward caution over speed; for trivial tasks, use judgment.

**1. Think before coding.** State assumptions explicitly. If multiple interpretations
exist, present them instead of picking silently. If something is unclear, stop and ask.
If a simpler approach exists, say so and push back when warranted.

**2. Simplicity first.** Minimum code that solves the problem. No features, abstractions
or configurability beyond what was asked. Hackathon mode: a working simple solution
beats a complete one.

**3. Surgical changes.** Touch only what the task requires. Don't refactor or reformat
adjacent code; match existing style. Remove only the orphans your own change created;
mention unrelated dead code instead of deleting it. Every changed line should trace
back to the request.

**4. Goal-driven execution.** Turn tasks into verifiable goals. For multi-step tasks,
state a brief plan (`step → verify: check`) and wait for confirmation on new features.
Write tests for core logic and bug fixes; for UI and prototype code a short manual
check is enough.

## Team-Workflow
- Jeder arbeitet auf eigenem Feature-Branch (`feat/...`, `fix/...`), Merge per Pull Request.
- Kleine, thematische Commits mit aussagekräftiger Message.
- Vor dem Commit: Tests/Lint laufen lassen, falls vorhanden.
- Keine Secrets, API-Keys oder `.env` committen.

## Token-Effizienz
- Nur Dateien lesen, die für die Aufgabe nötig sind; zuerst den Graphify-Report nutzen.
- Keine ganzen Dateien wiederholen, nur geänderte Stellen zeigen.
- Kurze Antworten, keine Zusammenfassung dessen, was gerade gesagt wurde.

## Session-Ende (wichtig für Übergabe zwischen uns beiden)
Am Ende jeder Session `docs/PROGRESS.md` aktualisieren:
1. Was wurde erledigt (mit Branch/PR)?
2. Was ist der nächste konkrete Schritt?
3. Offene Fragen / Blocker.
Neue Grundsatzentscheidungen zusätzlich in `docs/DECISIONS.md` eintragen.

## Sprache
- Kommunikation mit uns: Deutsch.
- Code, Bezeichner, Kommentare: Englisch.
