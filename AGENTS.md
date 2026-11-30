# AGENTS.md – [Projektname]

> Projektweite Anweisungen für OpenAI Codex. Diese Datei gehört in den Repository-Root.
> Codex berücksichtigt sie bei neuen Sessions. Kurz halten (< 150 Zeilen).
> Änderungen hier betreffen beide Teammitglieder → per Commit, nicht nur lokal.
> Bei Änderungen an Projektregeln `CLAUDE.md` und `AGENTS.md` inhaltlich konsistent halten.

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

## Arbeitsbeginn in Codex
- Vor Änderungen `docs/PROGRESS.md` lesen, bei Architekturfragen auch `docs/DECISIONS.md`.
- Git-Status und aktiven Branch prüfen; relevante lokale Änderungen anderer nicht überschreiben.
- Fehlende Dokumente, unklare Zuständigkeiten und widersprüchliche Vorgaben offen benennen.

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
For explicitly approved implementations and clear bug fixes, proceed without redundant confirmation.
Write tests for core logic and bug fixes; for UI and prototype code a short manual
check is enough.

## Team-Workflow
- Jeder arbeitet auf eigenem Feature-Branch (`feat/...`, `fix/...`), Merge per Pull Request.
- Kleine, thematische Commits mit aussagekräftiger Message.
- Vor dem Commit: Tests/Lint laufen lassen, falls vorhanden.
- Keine Secrets, API-Keys oder `.env` committen.
- Nicht ungefragt auf `main`/`master` arbeiten, mergen, committen oder pushen.
- Commit, Push und PR nur auf ausdrücklichen Auftrag; Branch und Ziel vorher prüfen.
- Keine fremden Änderungen zurücksetzen, kein Force-Push, keine destruktiven Git-Befehle ohne Freigabe.

## Token-Effizienz
- Nur Dateien lesen, die für die Aufgabe nötig sind; zuerst den Graphify-Report nutzen, falls vorhanden.
- Falls Graphify nicht verfügbar ist, gezielt mit `rg`, Dateisuche und relevanten Codeausschnitten arbeiten.
- Verfügbare Codex-Skills bei passender Aufgabe nutzen; keine nicht installierten Tools voraussetzen.
- Keine ganzen Dateien wiederholen, nur geänderte Stellen zeigen.
- Kurze Antworten, keine Zusammenfassung dessen, was gerade gesagt wurde.

## Session-Ende (wichtig für Übergabe zwischen uns beiden)
Nach jeder abgeschlossenen Projektaufgabe und vor einer Übergabe `docs/PROGRESS.md` aktualisieren
(bei reinen Auskunftsfragen oder ausdrücklich schreibgeschützten Aufgaben keine Dateien ändern):
1. Was wurde erledigt (mit Branch/PR, sofern vorhanden, und betroffenen Dateien)?
2. Was ist der nächste konkrete Schritt?
3. Offene Fragen / Blocker.
4. Durchgeführte Tests und Ergebnisse; nicht ausgeführte Prüfungen ausdrücklich kennzeichnen.
5. Relevante Schnittstellenänderungen oder Auswirkungen auf das andere Teammitglied.
Neue Grundsatzentscheidungen zusätzlich in `docs/DECISIONS.md` eintragen.
Bestehende Einträge des anderen Teammitglieds erhalten; keine nicht erfolgten Commits oder Tests behaupten.

## Sprache
- Kommunikation mit uns: Deutsch.
- Code, Bezeichner, Kommentare: Englisch.
