# Entscheidungen

## 04.12.2026 – Fünf Bewertungskriterien wie im finalen Figma

**Entscheidung (Lucas, nach finalem Figma):** Die Rubrik bewertet Gesprächsabschluss, Empathie,
Deeskalation, Fachliche Klarheit und Wartezeiten überbrückt (Figma 19). Ersetzt die Wahl W7 (drei Kriterien).
**Begründung:** Figma ist eigene bewertete Abgabe; gleiche Bezeichnungen in Figma, Web und Streamlit.
**Umsetzung:** Rubrik `provisional-0.2`; bestehende IDs bleiben (`next_step` = Gesprächsabschluss,
`clarification` = Fachliche Klarheit), neu `deescalation` und `waiting`. Deeskalation und Wartezeiten
gelten ohne Anlass im Dialog als „Keine Gelegenheit“; echte Haltezeiten sind im Transkript nicht beobachtbar.
**Folgen:** Bereich B (Rubrik, Bewertung, Tests) betroffen, Review durch Pauline vor dem Merge.

## 04.12.2026 – ElevenLabs-Stimme je Persona im Code

**Entscheidung (Lucas):** Die Stimmen der 21 Personas stehen in `voice.PERSONA_VOICES` (Stimmprofile
von Lucas). Die Zuordnung läuft über den Namen der Persona, damit auch die 24 Fallvarianten ihre
Stimme bekommen. Reihenfolge: `ELEVENLABS_VOICE_<FALL>` > Persona-Stimme > `ELEVENLABS_VOICE_DEFAULT`.
Lehnt ElevenLabs eine Stimme wegen des Tarifs ab, spricht bis zum Neustart die Standardstimme.
**Begründung:** Stimmcodes sind keine Geheimnisse; im Code gelten sie für das ganze Team statt nur in
der Umgebung eines Laptops. Varianten hätten 24 weitere Variablen gebraucht. Der Rückfall verhindert,
dass Personas im kostenlosen Tarif ganz ohne ElevenLabs-Stimme bleiben.
**Folgen:** Mit dem Starter-Tarif (seit 04.12.) sprechen alle 21 Personas mit eigener Stimme. Mit einem
Key im kostenlosen Tarif nur Claudia Meier, Markus Engel, Heinrich Braun und Thomas Richter
(Standardstimmen), alle anderen dann mit der Standardstimme. Die fallbezogenen Variablen auf Lucas'
Laptop wurden entfernt.

## 04.12.2026 – Medaille Gold, Silber oder Bronze je Gesprächsleistung

**Entscheidung (Lucas):** Die Auswertung zeigt je nach Leistung eine Gold-, Silber- oder
Bronze-Medaille, gleich für Training und Simulation. Grundlage sind nur die Stufen des
Bewertungs-Agenten ohne „Keine Gelegenheit“ (Gezeigt 2, Teilweise gezeigt 1, Übungsbedarf 0):
Gold = alle „Gezeigt“, Silber = mindestens 50 % der Punkte, Bronze = darunter. Bei kritischem Befund
bleibt der Hinweis statt einer Medaille; ohne bewertbares Kriterium gibt es keine.
**Begründung:** Sichtbare, motivierende Rückmeldung; Gold deckt sich mit „Gut gemacht!“. Kritische
Befunde schließen Lob weiter aus (Leitplanke). Schwierigkeit zählt nicht (Fall und Leistung getrennt).
**Folgen:** Nur Frontend (`summaryTitle.ts` → `medalTier`, `FeedbackScreen.tsx`); Vertrag und
Bewertung unverändert. Figma kennt nur die silberne Medaille: Gold/Bronze müssen in Figma ergänzt
werden (Figma-Abgleich N19). Medaillen werden nicht gesammelt („Meine Zertifikate“ bleibt weg).

## 04.12.2026 – Stimmungsfarbe im Hintergrund nur im Training

**Entscheidung (Lucas):** Im Training bekommt die Gesprächsfläche (Leitfaden, Avatar, Akte) die
Pastellfarbe der aktuellen Stimmung (`customer_mood`), sanft übergeblendet; vor der ersten Stimmung
gilt die Farbe der Persona. Die Simulation behält einen einheitlichen Hintergrund.
**Begründung:** Figma 11 „Stimmungsfarbe im Hintergrund – Pastellfarbe zeigt die Stimmung der
Kundin“; im Training eine Hilfe für die Servicekraft, in der Simulation bewusst ohne Hilfen.
**Folgen:** Nur Frontend (`mood.ts`, `SessionScreen.tsx`); Vertrag unverändert, die Ärgerstufe
bleibt verborgen. Kein Ein/Aus-Schalter, da es keine Gesprächseinstellungen gibt.

## 04.12.2026 – Einführung 02/03 und Bezeichnungen wie in Figma

**Entscheidung (Lucas):** Die Web-App zeigt beim ersten Aufruf je Tab die Einführung aus Figma
(02 „Willkommen“, 03 „Üben ohne Risiko“) als Fenster über der Startseite. „Ja, Trainingsprofil
anlegen“ ist die bestehende Einwilligung ins freiwillige Profil im Browser; „Vorerst ohne“ speichert
nichts. Sichtbare Bezeichnungen folgen Figma: „Trainingsprofil“, Seite „Profil & Einstellungen“,
Zugang „Mein Profil“ unten in der Navigation.
**Begründung:** Keine Widersprüche zwischen Figma-Abgabe und App; seit dem Profil (SHOULD) gibt es
für Schritt 03 eine echte Funktion. „Gesehen“ nur im sessionStorage, damit der anonyme Modus nichts
dauerhaft speichert.
**Folgen:** 01 Login (anonymer Direktstart ist MUST) und 04 „Dein Trainingsprofil“ (Fokus und
Erfahrung hätten im Kern keine Wirkung) bleiben weg. Zwei Figma-Texte wären sachlich falsch und
weichen ab (Unterzeile zu „Ja“, „Konto löschen“); Abgleich mit dem Figma-Team offen
([FIGMA_ABGLEICH_2026-12-03.md](FIGMA_ABGLEICH_2026-12-03.md), N17). Ersetzt die Folge „Einführung
bleibt weg“ der Entscheidung vom 03.12. (reduzierte Startseite).

## 04.12.2026 – Vorlesen auch im Training standardmäßig an

Bisher las die Web-App Kundenantworten nur in der Simulation automatisch vor; im
Training musste man erst „Vorlesen an“ wählen, sodass man den Kunden scheinbar nicht
hörte. Jetzt startet Vorlesen in beiden Modi eingeschaltet (ElevenLabs-Stimme, sonst
Browser-Stimme). Im Training bleibt der Kundentext sichtbar und der Knopf schaltet das
Vorlesen ab. Änderung nur im Frontend (`SessionScreen.tsx`), kein Vertrag betroffen.

## 03.12.2026 – Modellzugang während Training und Simulation

Der Schlüssel-Dialog öffnet sich über dem Gespräch. Ein bestätigter Blablador-
oder Groq-Zugang gilt für den App-Besuch und seine weiteren Übungen. Das
Backend bewahrt ihn vorübergehend im Arbeitsspeicher auf. Diese Entscheidung
ergänzt den Standardzugang aus der Backend-Umgebung vom 02.12.

Ein Anbieterwechsel ist unabhängig von der Sitzungsversion. Der bestätigte
Verlauf bleibt im Orchestrator. Kundenrunde, Bewertung und Coach nutzen die
beim jeweiligen Aufruf ausgewählten Adapter. Die Zugangsprüfung sendet eine
kurze Modellprobe ohne Gesprächsdaten.

## 03.12.2026 – Überarbeitetes Figma v6: Personenakte, Verlauf, Stimmung
**Entscheidungen (Lucas):**
- **Personenakte** mit fiktiven Daten im Backend (`fallakten_v03`, über `/options`); der Kunden-Agent kennt
  dieselben Kontaktdaten. Ergänzen, Bestätigen und „Postfach anbieten“ sind reine Übungshilfen ohne Bewertung.
- **Gesprächsverlauf** im Training als Reiter neben der Personenakte (Figma zeigt ihn nicht mehr).
- **Stimmung:** `customer_mood` und `mood_history` additiv in der SessionView (Vertragsänderung, mit Pauline im PR
  abstimmen). Abgeleitet aus Ärger 1–5; die Stufe selbst wird nicht angezeigt.
- **Szenario-Karten** gruppieren Persona-Varianten; das Frontend wählt beim Start zufällig eine (Figma 06/08).
- **Leitfaden** im Gespräch hakt die Servicekraft selbst ab, weil der Kern die Schritte nicht erkennt.
**Begründung:** Figma-Team hat das Design grundlegend überarbeitet (Figma ist eigene bewertete Abgabe).
**Folgen:** Texteingabe, „Ohne Feedback“ und „Übung abbrechen“ bleiben zusätzlich zu Figma (MUST).

## 03.12.2026 – Befunde Pauline: Audio, Gesprächslimit, Bezeichnungen, Nur-Audio
**Entscheidungen (Lucas, nach Paulines Review):**
- **Audio löschen wie angekündigt:** Kunden-MP3s der Cloud-Stimme liegen nur im Arbeitsspeicher der
  API-Schicht, je `session_id`/`message_id`, und fallen mit der Sitzung weg (Neue Übung, Ablauf).
  `Cache-Control: no-store`; kein Plattencache mehr, `.voice_cache` wird beim Start geleert. Der
  Briefing-Hinweis nennt die Übermittlung der Kundentexte an ElevenLabs.
- **Gesprächslimit: 12 Runden statt 100 Nachrichten.** Die Allianz-Unterlage nennt 100 Nachrichten
  (≈ 50 Runden). Für die Hackathon-Demo bleiben es 12 Runden, weil eine Live-Runde 5–9 s dauert und eine
  Übung samt Feedback in wenigen Minuten vorführbar sein muss; Ungeduld und Abschied der Personas
  setzen ohnehin früher ein. Gezählt werden nur bestätigte Runden. Das Limit kommt über `/options`
  (`turn_limit`) ins Briefing. **Mit dem Team bestätigen; Figma (17e, Briefing) entsprechend beschriften.**
- **Bezeichnungen zentral:** Figma-Namen („Einsteiger/Fortgeschritten/Experte“, „Simulation“, Falltitel)
  stehen in `scenarios_v03`; Web zeigt `/options` unverändert, Streamlit nutzt dieselbe Quelle.
  `figmaLabels.ts` entfällt. Der interne Falltitel bleibt in der Bewertungsreferenz (Modellprompt gleich).
- **Simulation „Nur Audio“:** Kundentext ausgeblendet, solange die Stimme funktioniert; Text-Fallback bei
  Audiofehler oder über „Zu Text wechseln“.

## 03.12.2026 – Spaß-Fall „Karl Krümel“ (Hausrat, Keksdose)
**Entscheidung (Lucas):** Ein zusätzlicher, humorvoller Demo-Fall mit fiktivem Keksmonster, fachlich ein normaler
Hausrat-Einbruch mit der kritischen Regel `pruefung_und_zusagen`. Eigene Figur statt „Krümelmonster“, weil diese
Figur geschützt ist. **Begründung:** Auflockerung im Pitch, ohne vom Lernziel (Hergang klären, keine Zusage) abzuweichen.
Außerhalb der ursprünglichen Scope-Liste (CLAUDE.md), daher mit Pauline im PR abstimmen.

## 03.12.2026 – Sprachmodus Stufe 2: ElevenLabs-Stimme in der Web-App
**Entscheidung (Lucas):** Kundenantworten werden in der Web-App mit ElevenLabs (Eleven v3) gesprochen,
über einen Audio-Endpunkt der API-Schicht je Kundennachricht. Spracherkennung bleibt im Browser.
Rückfall ist die Browser-Stimme (Stufe 1). Stimmen: Standardstimmen (kostenloser Tarif), je Fall per
Umgebungsvariable. Entwurf: [specs/2026-12-03-stimme-stufe2-design.md](superpowers/specs/2026-12-03-stimme-stufe2-design.md).
**Begründung:** Glaubwürdige Tonlage (Weinen, Ärger) für die Live-Demo. Bewusste Abweichung von
CLAUDE.md (Stufe 2 nur bei 2–3 s Blablador-Antwortzeit): gemessen 3–7 s + 3–5 s Stimme; in Kauf genommen.
Vertrag, Orchestrator und Bewertung bleiben unverändert.

## 03.12.2026 – Variable Übungsfälle für die vier Hauptszenarien

Pro Szenario werden zwei synthetische Personas und drei Anliegen zu sechs
Fällen kombiniert.
Der Trainingsfokus steuert das Anliegen und die Fachfrage. Die Persona bestimmt
Beziehung, Kommunikationsstil, Ungeduld und Abschied. Stabile Fall-IDs halten
die Variante über Start, Dialog und Feedback zusammen. Der bestehende Vertrag
v0.3 trägt die ID wie bei einem anderen Fall.

Die fachliche Vorlage bestimmt Hinweisfreigabe, zulässige nächste Schritte,
kritische Regeln sowie Rubrik und Coach-Schutz.
Die separate Auswahl ruft kein Modell auf und gibt vor Beginn keine Fallakte aus.
Damit können Varianten für einen Fokus vorgeführt und reproduzierbar geprüft werden.

## 03.12.2026 – Neue Persona-Varianten für Bezugsrecht und Todesfallprüfung

Laura Fischer und Julia Weber variieren den Begünstigtenwechsel. Andreas Schmitt
und Sandra Keller variieren die Prüfung vor einer Auszahlung. Die Steckbriefe aus
dem Chat vom 03.12.2026 bilden die fachliche Quelle für die synthetischen Fälle.
Jede Variante nutzt eine eigene Fall-ID mit Einstiegen je Preset, gestuft
freigegebenen Fakten, einer Fachfrage, Bedingungen für Einigung und Auflegen sowie
einer versionierten Rubrik. Die Kriterien-IDs bleiben für das Gesamtfeedback gleich.
Die Fallauswahl nutzt für die neuen Karten individuelle Farben, Namen und Initialen.

## 03.12.2026 – Längere Gespräche und Ungeduld bei Stillstand

Die vier Demo-Fälle haben bis zu zwölf Runden. Richter, Engel, Meier und Braun
zeigen nach vier, fünf, sechs bzw. sieben aufeinanderfolgenden Servicebeiträgen
ohne Fortschritt erstmals Ungeduld, zwei Beiträge später wird sie deutlicher.
Die Begrüßungsrunde, neu offengelegte Fakten, wirksame Deeskalation und passende
nächste Schritte zählen nicht als Stillstand. Ungeduld durch Stocken erhöht den
Ärger höchstens auf Stufe 4. Bleibt ein Fall nach der zweiten Warnung noch zwei
weitere Runden ohne Fortschritt, legt die Persona mit einem eigenen Abschied auf.
Auch am Rundenlimit verabschiedet sich jede Persona individuell, sofern sie keinen
zulässigen letzten Schritt annimmt. Die fallgebundenen Abschiede auf Ärgerstufe 5
gelten weiterhin. Die Schnittstelle v0.3 bleibt gleich.

Grundsatzentscheidungen mit Begründung. Neueste oben. Einträge der anderen Person erhalten.

## 03.12.2026 – Web-Frontend: reduzierte Startseite nach Figma 05
**Entscheidung (Lucas):** Die App startet auf einer Startseite nach Figma 05, reduziert auf den
anonymen Modus: Begrüßung ohne Namen (W11) und die Wege „Training“ und „Simulation/Testing“, die den
Modus vorwählen und zu „Szenario wählen“ führen. Navigation: „Start“ und „Szenarien“.
**Begründung:** Figma-Ablauf beginnt mit der Startseite; reiner Frontend-Aufwand.
**Folgen:** Lerneinheiten, Lernpfad, Fortschritt, Login und Einführung bleiben weg (Gruppe C1–C4, C6, C8).

## 03.12.2026 – Web-Frontend: Sprachmodus Stufe 1 im Browser, ElevenLabs später als Stufe 2
**Entscheidung (Lucas):** Das Web-Frontend nutzt zuerst die Web Speech API des Browsers: Das Mikrofon
füllt das Antwortfeld (W9, gesendet wird per Klick), Kundenantworten werden auf Wunsch vorgelesen
(im Testing-Modus standardmäßig an). Tonlage-Markierungen (`*schluchzt*` …) steuern Tempo, Tonhöhe,
Lautstärke und Pausen und werden nicht vorgelesen. ElevenLabs (`voice.py`, bisher nur Streamlit)
kommt später als Stufe 2 über die API-Schicht dazu; der Browser bleibt dann Rückfall.
**Begründung:** Läuft ohne Key, Kontingent und Backend-Änderung; Orchestrator, Vertrag und Bewertung
bleiben unberührt. Widerspricht der Sprachmodus-Spezifikation vom 02.12. (Browser-Stimme verworfen,
weil sie nicht weinen kann) – bewusst als erster Schritt gewählt.
**Nachtrag 03.12. (Lucas):** Mikrofon im Dauerbetrieb statt „füllt nur das Textfeld“ (W9 geändert):
Ein Klick schaltet es ein; nach 1,5 s Sprechpause wird die Antwort automatisch gesendet. Während die
Kundenantwort entsteht, vorgelesen wird oder ein Dialog offen ist, ruht die Erkennung (sonst würde sie
die Vorlese-Stimme mitschreiben) und läuft danach weiter. Nur ein erneuter Klick schaltet es aus.
Begründung: natürlicheres Telefonat ohne Klick je Antwort. Folge: Ein Versprecher wird mitgesendet;
wer prüfen will, nutzt das Textfeld.
**Folgen:** Spracheingabe nur in Chrome/Edge (Firefox: stummes Mikrofon, Text bleibt). Datenschutz:
Chrome/Edge senden die Aufnahme zur Erkennung an Google bzw. Microsoft; Hinweis vor der ersten
Aufnahme, nur fiktive Angaben (README, „Sprachmodus“). Stimme, Pausen, Sprechtempo bleiben
„nicht bewertbar“, weil nur der Text bewertet wird.
## 02.12.2026 – Freiwilliges Lernprofil im Browser

Das Web-Frontend speichert nach ausdrücklicher Zustimmung nur Modus, Kriterien-IDs und
Bewertungsstufen abgeschlossener Übungen, für die anschließend Feedback abgerufen wird. Die
Einwilligung und die Daten gelten für diese Browser-Herkunft. „Profil und Daten löschen“
widerruft die Einwilligung und entfernt den gesamten Eintrag. Der anonyme Gesprächsablauf
und der Sitzungsvertrag v0.3 gelten weiter. Es gibt keine Übernahme älterer Bewertungen.

Der Browser speichert keine Dialoge, Zitate, Sitzungs-IDs, Namen oder Schlüssel im Profil.
Für die Anzeige sendet er die kompakten Bewertungen an den bestehenden Endpunkt für
Gesamtfeedback, der die Kriterien mit denselben Regeln verdichtet. Der serverseitige
Speicher bleibt auf flüchtige Gesprächssitzungen begrenzt. Das Lernprofil gibt einen
Übungsfokus an. Fall und Schwierigkeit wählt die Servicekraft weiterhin selbst.

## 03.12.2026 – Lernverlauf im freiwilligen Lernprofil

Die Erfassungsreihenfolge der Einzelbewertungen dient im Lernprofil als Zeitachse.
Die vorhandenen Profildaten bleiben lesbar und die Speicherung bleibt auf Modus,
Kriterien-IDs und Stufen begrenzt. Es werden keine Kalenderdaten ergänzt. Training und
Simulation werden getrennt verglichen. Die Lernansicht zeigt die Anzahl der Beobachtungen
und den Einfluss unterschiedlicher Fälle und Schwierigkeiten auf die Vergleichbarkeit.
Übungstipps folgen den jüngsten bewertbaren Beobachtungen. Die Aggregation nutzt weiterhin
den bestehenden Endpunkt ohne zusätzlichen Modellaufruf. Die Balken und die Karte mit
dem nächsten Übungsschritt orientieren sich an Figma v6, „Mein Fortschritt“ (`278:2450`).

Für die Übungstipps entscheidet die letzte bewertbare Beobachtung je Modus.
Ein Kriterium bleibt empfohlen, wenn es in mindestens einem Modus aktuell
„Übungsbedarf“ oder „Teilweise gezeigt“ hat. Die jüngste Stufe geht vor früheren
Ergebnissen. Bis zu drei Beobachtungen je Modus lösen Gleichstände.

## 02.12.2026 – Web-Frontend nach Figma v6 mit React + FastAPI, Streamlit bleibt Fallback
**Entscheidung (Lucas):** Das Figma-Design (Seite „v6 – Hackathon“) wird als Web-Frontend in
`frontend/` mit Vite + React + TypeScript umgesetzt und spricht nur über `api_v03.py` (FastAPI,
`docs/API.md`) mit dem Kern. Streamlit bleibt unverändert lauffähig. Modellzugang im Web nur aus der
Backend-Umgebung. Die Widersprüche Figma ↔ Programm (W1–W14) sind in
[ENTSCHEIDUNGEN_FRONTEND.md](ENTSCHEIDUNGEN_FRONTEND.md) entschieden; Grundlage
[FRONTEND_ABGLEICH.md](FRONTEND_ABGLEICH.md). Feedback bleibt freiwillig („Beenden & Feedback
erhalten“ plus „Beenden ohne Feedback“).
**Begründung:** Figma ist eine Web-App mit Overlays, fester Gesprächsleiste und Zuständen ohne
Neuladen; das lässt sich mit Streamlit nur annähern. HTTP-Schicht und dünner Client waren bereits
geplant (CLAUDE.md, API.md). Vor dem Umbau Backup: lokaler Tag `backup/backend-2026-12-02`
(= `origin/main` 45d3997) und Bundle/ZIP außerhalb des Repos.
**Folgen:** Gruppe-C-Funktionen (Personenakte, Lernpfad, Leitfaden-Fortschritt …) werden nicht
umgesetzt. Bezeichnungen (Schwierigkeit, Modus „Simulation“, Falltitel) ändern sich nur als
Anzeigenamen in `scenarios_v03.py`; Streamlit und Tests von B sind betroffen → Abstimmung Pauline.

## 02.12.2026 – Coach-Agent im Feedback-Ablauf, Vertrag additiv um `coaching` erweitert
**Entscheidung:** Nach der Bewertung ruft das Backend den Coach-Agenten (`coach_v03.py`) auf. Python
wählt das Fokuskriterium, prüft Länge und verbotene Zusagen; das Ergebnis steht im neuen optionalen
Feld `Feedback.coaching` (`criterion_id`, `tip`, `example`). Vertragsänderung additiv, mit Pauline
abgestimmt (Freigabe Lucas, 02.12.).
**Begründung:** Team-Diagramme sehen einen Coach vor; Jury bewertet die Komplexität des
Multiagentensystems. Weg 1 bringt den Coach mit dem kleinsten Eingriff (kein neuer Aufruf, kein Status).
**Folgen:** Feedback dauert einen Modellaufruf länger; scheitert der Coach, bleibt das Feedback gültig.
Entwurf: `docs/superpowers/specs/2026-12-02-coach-agent-design.md`.

## 02.12.2026 – Kritische Befunde für Richter und Engel vom Bewertungs-Agenten (Ansatz B)
**Entscheidung:** Für die Szenarien Thomas Richter und Markus Engel meldet der Bewertungs-Agent
kritische Befunde (`bu_zusage_oder_kritik`, `zusage_oder_verdacht`) mit Beleg-IDs. Python prüft
hart: nur die Regel des Falls, Belege nur aus bestätigten Servicebeiträgen, Zitat im Original,
Begründung mit Hinweis „(Modellbefund – bitte am Zitat prüfen)“. Claudia bleibt bei der
Python-Regel zur Auszahlungszusage.
**Begründung:** Lucas, 02.12.: Leistungszusage, Kritik an der Entscheidung oder ein offen
geäußerter Verdacht lassen sich per Regex kaum zuverlässig erkennen.
**Folgen:** Befunde sind weniger vorhersagbar; Validierung sichert Belege und markiert die
Unsicherheit ohne Vertragsänderung. Entwurf: `docs/superpowers/specs/2026-12-02-richter-engel-design.md`.

## 02.12.2026 – Modell-Key für die Streamlit-Sitzung behalten

Streamlit verwendet den eigenen Modell-Key für weitere Übungen im selben Browser-Tab. Er liegt pro Anbieter im Arbeitsspeicher der App-Sitzung und kann auf der Startseite gezielt ersetzt werden.

## 02.12.2026 – Eigenen Modell-Key in Streamlit eingeben

Für „Gesprächskern“ und „Live-Gespräch“ wählen Teilnehmende den Anbieter auf der Startseite und geben ihren eigenen Schlüssel verdeckt ein. Damit entfällt die Einrichtung in PowerShell für Streamlit. Der Server verwendet den Schlüssel im Arbeitsspeicher der jeweiligen Übung. Die Konsolenskripte lesen weiterhin ihre Umgebungsvariablen.

## 02.12.2026 – Textmodell beim Start wählen
**Entscheidung:** Blablador bleibt Standard. Groq kann als zweiter Anbieter mit `ISE_LLM_PROVIDER` gewählt werden. Beide nutzen denselben Chat-Transport und dieselbe Orchestrierung.
**Begründung:** Der Hackathon verlangt einen schnell wechselbaren Modellanbieter. Groq bietet einen Free-Tarif und eine OpenAI-kompatible Schnittstelle.
**Folgen:** Der Anbieter wird vor der Übung gewählt. Bei einem Fehler wird der Verlauf nicht an einen anderen Dienst weitergegeben. Konfiguration und Grenzen stehen in [MODELLANBIETER.md](MODELLANBIETER.md).

## 02.12.2026 – Kundenfälle aus der Persona-Unterlage
**Entscheidung:** Die verbindlichen Kundenfälle für Demo und fachliche Abnahme werden aus [2026_Use Case 3 – Personas](https://github.com/duaan88/ISE_UseCase_3/blob/1c9ec3b1cc9f12955329b24515f7e7c96d0b9fac/docs/lecture/2026_Use%20Case%203%20-%20Personas.pdf) übernommen. Für den MUST-Umfang sind Claudia Meier (S. 3–4) und Heinrich Braun (S. 7–8) bestätigt.
**Begründung:** Die beiden Fälle decken Empathie und Klärung im Leistungsfall sowie verständliche Prozessführung ab.
**Folgen:** Die bisherigen Teamfälle bleiben als Nachweis früherer technischer Tests dokumentiert. Fallauswahl, Quellen und Abnahmekriterien stehen in [ABNAHME.md](ABNAHME.md). Die Fallkarten liefern die Fakten und Regeln. Der Verlauf entsteht aus den Beiträgen und der gewählten Schwierigkeit. Die individuelle Wahl der Dimensionen bleibt das Ziel nach dem stabilen MUST-Ablauf.

## 02.12.2026 – Ausweichmodell `alias-fast` → `alias-qwen38-quick`
**Entscheidung:** Jede Blablador-Anfrage (Kunde und Bewertung) versucht zuerst `alias-fast` mit
kurzem Zeitlimit und weicht bei einem Modellfehler genau einmal auf `alias-qwen38-quick` aus
(`llm_client.FallbackModel`, `blablador_model`). Zeitlimits: Kunde 8 s / 30 s, Bewertung
40 s / 90 s (Bewertung vorläufig). Variable `BLABLADOR_FALLBACK_MODEL` (leer = aus).
**Begründung:** Live-Messung 02.12.: `alias-fast` antwortet in ~1,5 s, bleibt aber bei einzelnen
Anfragen über 120 s hängen; `alias-qwen38-quick` löste den Petra-Fall in 13–18 s je Runde ohne
Ausfall und ohne erfundene Fakten; `alias-mistral-large` erreichte das Tokenlimit.
**Folgen:** Keine Runde scheitert mehr nur an einem hängenden Hauptmodell. Derselbe Mechanismus
kann den geforderten zweiten Modell-Anbieter einbinden. Entwurf:
`docs/superpowers/specs/2026-12-02-ausweichmodell-design.md`.

## 01.12.2026 – Entwurf: Lebensdauer der HTTP-Sitzungszuordnung
**Vorschlag für A + B:** Die API entfernt Routing-Einträge nach Verwerfen und bei
`SESSION_NOT_FOUND`. Ein interner Abgleich bereinigt zusätzlich verlassene Sitzungen.
**Begründung:** `cleanup_expired` liefert nur eine Anzahl. Über `get_session` kann die
API die betroffenen IDs erkennen, ohne die Inaktivitätsfrist zu verlängern.
**Folgen:** Der Orchestrator bleibt für den Ablauf maßgeblich. Umsetzung und Tests stehen
in [API.md](API.md).

## 01.12.2026 – Jede Person nutzt ihren eigenen Blablador-Key
**Entscheidung:** Kein gemeinsamer Key, keine Ablage im Repo (auch nicht verschlüsselt).
Jede Person setzt lokal ihre eigene Umgebungsvariable `BLABLADOR_API_KEY`.
**Begründung:** Verschlüsselte Dateien im Repo verlagern nur den Schlüsselaustausch und bleiben
dauerhaft in der Git-Historie; GitHub Secrets sind lokal nicht nutzbar. Eigene Keys ersparen
das Teilen und bieten bei Sperre oder aufgebrauchtem Kontingent einen zweiten Weg für die Demo.
**Folgen:** Keys nie committen, nicht in Chat oder Code. Ohne Key bleibt in Streamlit der
Modus „Testgespräch“ als Ausweich-Demo.

## 01.12.2026 – HTTP-Schicht: ein Orchestrator je Fall
**Entscheidung:** `api_v03.py` hält einen Orchestrator je `scenario_id` und merkt sich
`session_id` → `scenario_id`, um Folgeaufrufe weiterzuleiten.
**Begründung:** Die Rubrik hängt vom Fall ab und wird je Orchestrator gebunden. Ein
Orchestrator je Sitzung würde verlangen, dass die API Wiederholungen beim Start selbst
erkennt – das wäre eigene Logik in der API.
**Folgen:** API mit genau einem Worker starten. Bekannte Grenze: dieselbe `request_id` für
einen Start mit anderem Fall erzeugt eine neue Sitzung statt `VALIDATION_ERROR`; das Frontend
erzeugt je Start eine neue `request_id`. Beschrieben in `docs/API.md`.

## 01.12.2026 – Zuständigkeit HTTP-Schicht und Web-Frontend
**Entscheidung:** Lucas (A) verantwortet `api_v03.py`. Das Web-Frontend setzt das
Backend-Team (A + B) nach dem Figma-Design um. Das Figma-Team arbeitet nur in Figma.
**Begründung:** Angabe von Lucas am 01.12.2026. Figma ist eine eigene bewertete Abgabe;
die Umsetzung im Programm liegt beim Backend-Team.
**Folgen:** CODEOWNERS: `api_v03.py` → A; `frontend/` → A + B; `docs/API.md` → A + B, weil
sie den Vertrag v0.3 über HTTP abbildet und Vertragsänderungen gemeinsam erfolgen.

## 01.12.2026 – Zusammenbau des Kerns nur in `core_factory.py`
**Entscheidung:** Orchestrator, Kunden-Agent und Bewertungs-Agent werden ausschließlich in
`core_factory.py` verbunden (inkl. Rubrik je Fall, Modellwahl, Zeitlimits).
**Begründung:** Streamlit und `api_v03.py` sollen denselben Kern bekommen und dünne Clients
bleiben (CLAUDE.md, „Frontend-fähig bleiben“).
**Folgen:** Oberflächen enthalten keinen eigenen Zusammenbau. Umgesetzt in PR #4.

## 01.12.2026 – Gemeinsame Hilfsmodule statt `training.py`
**Entscheidung:** Modellzugang in `llm_client.py`, Prüfregel Auszahlungszusage in
`pruefregeln.py`. `training.py` ist Altbestand und exportiert nur noch weiter.
**Begründung:** A und B mussten bisher dieselbe Altdatei ändern.
**Folgen:** Neue Patches für Blablador auf `llm_client.urlopen`. Umgesetzt in PR #4.

## 01.12.2026 – Vertragsstand v0.3
**Entscheidung:** Maßgeblich ist `contract_v03.py` auf `main` nach PR #3, einschließlich
`CriticalFinding` und `Feedback.critical_findings`.
**Begründung:** A- und B-Branch hatten unterschiedliche Vertragsstände; B's Erweiterung trägt
die kritischen Befunde mit Beleg (Fachliche Leitplanken in CLAUDE.md).
**Folgen:** `person-a/backend-v03` ist überholt. Weitere Änderungen nur gemeinsam, mit
`docs/API.md` und Tests.

## 01.12.2026 – Kein Paketumbau vor dem Hackathon
**Entscheidung:** Flache Struktur in `ISE_Telefontraining_B/` bleibt bis nach dem
Hackathon (02.–04.12.). Ebenso bleiben `FixtureOrchestrator` und der Altkern in `training.py`.
**Begründung:** Ein Paketumbau ändert jeden Import und gefährdet die Demo; der
`FixtureOrchestrator` sichert den Demo-Pfad ohne Modell ab.
**Folgen:** Umbauplan in `docs/PROGRESS.md` beschränkt sich auf kleine Schritte.
