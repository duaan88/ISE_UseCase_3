# Abgleich überarbeitetes Figma (v6, Stand 03.12.) ↔ Web-App

Stand: 03.12.2026 · Lucas (A) mit Claude Code · Grundlage Programm: `origin/main` `069ac1a`
(Backup: Tag `backup/webapp-2026-12-03`, Bundle/ZIP unter `Documents/ISE_UseCase_3_Backup_2026-12-03`).
Grundlage Figma: Seite „v6 – Hackathon“ (`278:2054`), überarbeitete Frames inkl. neuer Overlays
(08h Leitfaden, 13f Erst auflegen, 17d/17e/17f, 19c) und Lesehilfe „Vorgaben → Umsetzung“ (`343:2874`),
„Szenario-Daten“ (`292:2382`). Älterer Abgleich: [FRONTEND_ABGLEICH.md](FRONTEND_ABGLEICH.md).

## Was sich im Figma grundlegend geändert hat
- **Gespräch Training (13):** Drei Spalten – links **Gesprächsleitfaden** (6 Schritte, aktueller Schritt
  mit Kurzanleitung, einklappbar 13b), Mitte Avatar mit **Stimmungs-Chip** („Besorgt“, „Traurig“) und
  Live-Untertitel, rechts **Personenakte** (13d: Stammdaten prüfen/ergänzen, Vertrag, Vorgang,
  meineAllianz). Kein Chatverlauf, keine Texteingabe.
- **Kopfzeile im Gespräch:** Falltitel + Modus-Chip + „Fiktiver Fall · KI-Kundin“, kein Modusumschalter.
- **Briefing (08):** „Dein Trainingsfokus“ je Fall, Leitfaden nur noch als Knopf → Overlay 08h,
  Chips „ca. 10 Min“ und „Fiktiver, KI-generierter Fall“, kein Personenname, „Anderer Fall“, „Mikrofon bereit“.
- **Szenario wählen (06):** vier Szenarien mit „+5 Personas“ – bei jedem Start eine neue Person; Dauer je Fall.
- **Gesprächsende:** einheitliche kleine Overlays 17c/17d/17e/17f mit „Zum Feedback“; Beenden-Dialog
  „Auflegen & zum Feedback“ / „Weiter telefonieren“; 13f „Erst auflegen“ beim Verlassen während des Anrufs.
- **Feedback (19/19c):** Kopf mit Falltitel + Modus, Ergebniskarte mit Medaille, Ergebnis-Chip,
  Leitfaden-Checks und **Stimmungsverlauf der Kundin**; Kriterien als Balken; Weiterlernen-Akkordeons;
  Fußzeile „Zum Dashboard“ / „Neue Variante“ / „Erneut üben“.

## Abweichungen und Bewertung

| # | Figma | Programm vorher | Umsetzung (03.12., Branch `person-a/figma-neu`) |
|---|---|---|---|
| N1 | Kopf: Falltitel, Modus-Chip, „Fiktiver Fall · KI-Kundin“ | „Anruf: Name“, Modusumschalter-Optik | ✅ umgesetzt |
| N2 | Briefing: Trainingsfokus, Leitfaden-Overlay, Chips, „Modus gilt für das ganze Gespräch“, „Mikrofon bereit“ | Leitfaden inline, Personenname als Chip | ✅ umgesetzt; Fokus und Dauer aus `fallakten_v03` über `/options` |
| N3 | Szenario-Karten mit „+N Personas“, Dauer, neue Person je Start | jede Persona eine eigene Karte | ✅ umgesetzt; Gruppe aus `/options` (`group`), Zufallswahl im Frontend; Personas-Kreise mit Initialen statt fremder Gesichter |
| N4 | Leitfaden-Leiste links im Training, einklappbar | fehlt (nur im Briefing) | ✅ umgesetzt; Schritte hakt die Servicekraft selbst ab (Kern erkennt Schritte nicht) |
| N5 | Personenakte rechts (Training) bzw. Leiste „Akte“ (Simulation) | fehlt | ✅ Entscheidung Lucas: fiktive Akte im Backend (`fallakten_v03`), Kunde kennt dieselben Kontaktdaten; Ergänzen/Bestätigen/Postfach nur Übungshilfe, keine Bewertung |
| N6 | Kein Chatverlauf im Training | Verlauf rechts | ✅ Entscheidung Lucas: Reiter „Personenakte \| Verlauf“ rechts |
| N7 | Stimmungs-Chip + Stimmungsverlauf im Feedback | fehlt; Ärger 1–5 nur intern | ✅ Entscheidung Lucas: `customer_mood` + `mood_history` additiv in der SessionView; Mimik-Bilder nur für Claudia Meier |
| N8 | Ende-Overlays 17c–17f mit „Zum Feedback“ | nur 17c als Overlay, sonst Abschlusskarte | ✅ umgesetzt (17c–17f), „Ohne Feedback schließen“ bleibt |
| N9 | Beenden-Dialog „Auflegen & zum Feedback“ / „Weiter telefonieren“ | 4 Knöpfe, andere Texte | ✅ umgesetzt |
| N10 | 13f „Erst auflegen“ | Logo ohne Funktion | ✅ umgesetzt |
| N11 | Feedback-Layout 19/19c (Ergebniskarte, Kopf, Fußzeile) | eigenes Layout | ✅ umgesetzt; Kriterien-Chips aus den Stufen statt Leitfaden-Checks; Überschrift nach Ergebnis (Entscheidung 03.12.) |
| N12 | „Im Gespräch ansehen“ je Zitat | fehlt | ✅ umgesetzt |
| N13 | Texteingabe fehlt im Figma | Textfeld + Senden | **bleibt** (MUST, Text-Fallback) |
| N14 | Lernvideos, Lernpfad, Login/Einführung, Name „Max“, „Ab hier neu üben“, Leitfaden-Checks im Feedback | fehlt | weiter nicht umsetzen (Gruppe C, keine Daten im Kern); **Einführung 02/03 seit 04.12. umgesetzt (N15)** |
| N15 | Einführung 02 „Willkommen“ + 03 „Üben ohne Risiko“ (Ebene 1) | fehlt | ✅ 04.12. (Branch `fix/einfuehrung`): Fenster über der Startseite, einmal je Tab; „Ja“ = Einwilligung ins Trainingsprofil. 01 Login und 04 „Dein Trainingsprofil“ bleiben weg, daher 2 statt 3 Fortschrittspunkte |
| N16 | Bezeichnung „Trainingsprofil“, Profilseite „Profil & Einstellungen“, Zugang über das Kürzel unten („Mein Profil“) | „Lernprofil“ in Navigation und Seite | ✅ 04.12.: sichtbare Texte wie Figma; Profil-Knopf rund unten in der Navigation (Personen-Symbol statt Kürzel, da anonym) |
| N17 | **Offen fürs Figma-Team:** zwei Figma-Texte passen nicht zur App | — | (1) 03 „Fortschritt und Empfehlungen werden gespeichert“ → App: „Modus und Bewertungen werden in diesem Browser gespeichert“. (2) 11b „Konto löschen“ → App: „Trainingsprofil löschen?“ (es gibt kein Konto). Bitte Figma angleichen. Außerdem prüfen: 03 „Deine Einzelergebnisse siehst nur du.“ vs. Hinweis der Profilseite „für Mitnutzende dieses Browsers sichtbar“ |
| N18 | Figma 11 „Stimmungsfarbe im Hintergrund – Pastellfarbe zeigt die Stimmung der Kundin“ | Fläche im Training fest in der Farbe der Persona | ✅ 04.12. (Branch `fix/stimmungsfarbe`): Fläche im Training in der Pastellfarbe der aktuellen Stimmung (Töne der Stimmungs-Chips), vor der ersten Stimmung Farbe der Persona; Simulation bleibt einheitlich. Kein Schalter (Figma 11 zeigt ihn als Einstellung; „Profil & Einstellungen“ hat keine Gesprächseinstellungen) |
| N19 | Medaille in der Auswertung (19, eine silberne Medaille für alle) | dieselbe Medaille für jede Auswertung | ✅ 04.12. (Branch `fix/medaillen`): Gold (alle Kriterien „Gezeigt“), Silber (≥ 50 % der Punkte), Bronze (darunter); keine bei kritischem Befund oder ohne bewertbares Kriterium. Silber = Figma-Medaille, Gold/Bronze nur umgefärbt. **Offen fürs Figma-Team:** Gold- und Bronze-Variante sowie Chip „Gold-/Silber-/Bronze-Medaille“ neben „Dein Feedback“ in 19 ergänzen |

## Nachtrag 04.12.: finales Figma (Ebenen 1–6)

Letzter Abgleich mit dem finalen Figma (Seite „v6 – Hackathon“, alle Frames der Abschnitte 1–6), Branch
`fix/figma-final`. Erlaubte Abweichung: Medaillen (N19).

| # | Figma | Programm vorher | Umsetzung |
|---|---|---|---|
| N20 | Briefing 08/08b/08d neu: eine Karte, „Wie möchtest du diesen Fall üben?“, Chip „Fokus: …“, „Neu generieren“, Link „Leitfaden ansehen“, grüner Chip „Anderer Fall“ bei neuer Variante; „Mikrofon bereit“ und „Der Modus gilt …“ im Figma ausgeblendet | Fokus-Kasten, Leitfaden-Karte, „Neue/Andere Variante“, „Zum Standardfall“, Hinweistexte | ✅ umgesetzt. Kurzfokus aus `fallakten_v03.FOKUS_KURZ` über `/options` (`focus_short`), langer Fokus als Tooltip; „Zum Standardfall“ entfällt; Datenschutzhinweis ElevenLabs bleibt (Pflicht) |
| N21 | 12/12b „Verbindung wird aufgebaut …“ | Start ohne Übergang | ✅ Fenster 1,5 s vor dem ersten Beitrag, Gesprächszeit beginnt danach; statt „MacBook Pro-Mikrofon erkannt“ „Spracheingabe bereit“ (Gerätename erst nach Freigabe bekannt); „Abbrechen“ verwirft die Sitzung und führt ins Briefing |
| N22 | 13c/14b „Dein Mikrofon ist stumm. Frau Meier hört dich nicht. · Zum Sprechen Mikrofon antippen“ | ähnlicher Text | ✅ Wortlaut wie Figma |
| N23 | „Szenario-Daten“: meineAllianz-Angebot je Szenario (Postfach, Meine Verträge, Vorsorge- & Nachlassplaner) | überall „Postfach anbieten“ | ✅ `MEINE_ALLIANZ_ANGEBOT` über `/options` (`meine_allianz_offer`), Knopf „<Bereich> anbieten“, Nutzen als Tooltip |
| N24 | Start 05: Szenario-Auswahl auf der Startseite, „Training/Simulation starten“ direkt ins Briefing mit einem Modus (07e/08f, 07b/08g) | Start → Szenarienübersicht | offen, eigene Entscheidung |
| N25 | **Offen fürs Figma-Team:** 08f/08g „Den Modus kannst du jederzeit im Gespräch wechseln“ und 04b „lässt sich im Gespräch jederzeit umschalten“ widersprechen Figma 11 („gilt fürs ganze Gespräch“) und 13 (kein Umschalter) | App: Modus gilt für das ganze Gespräch | Figma angleichen; außerdem N17 (11b „Konto löschen“) weiter offen |
| N26 | 19: fünf Kriterien (Gesprächsabschluss, Empathie, Deeskalation, Fachliche Klarheit, Wartezeiten überbrückt) | drei Kriterien (W7) | ✅ Rubrik `provisional-0.2`, siehe DECISIONS 04.12. |
| N27 | 19 „Passendes Lernvideo“ | fehlt | ✅ Platzhalter ohne Funktion, Titel je Kriterium aus Figma 09 |
| N28 | 08f/08g vom Start: nur der gewählte Modus | Modus im Briefing frei wählbar | ✅ Modus vom Start fest, über „Szenarien“ frei |
| N29 | Auszahlung nach Todesfall mit Claudia Meier (13, 19) | zufällige Persona | ✅ Karte startet immer mit dem Hauptfall (`starts_with_main`) |
