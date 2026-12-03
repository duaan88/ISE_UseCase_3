# Abnahme des Allianz-Gesprächstrainers

## Web-App-Abnahme

Den Commit auf `main`, Betriebssystem, Browser, Anbieter und Modell je Durchlauf festhalten.
Unter Windows die Web-App per Doppelklick auf `start_webapp.bat` starten. Voraussetzungen und
manueller Start stehen im [README](../README.md). Für Modellaufrufe nur synthetische Übungsdaten
verwenden. Der Modellzugang kann über das Schlüsselsymbol im Gespräch geprüft und gewechselt werden.

| Prüfung | Erwartetes Ergebnis |
| --- | --- |
| Standardfall in Training und Simulation | Die Servicekraft begrüßt zuerst. Training zeigt Leitfaden und Verlauf. Simulation zeigt die letzte Kundenäußerung. Texteingabe funktioniert in beiden Modi. In Chrome oder Edge zusätzlich Spracheingabe, Vorlesen und den Wechsel zu Text prüfen. |
| Variante aus einer Empfehlung | Eine passende Empfehlung im Gesamtfeedback oder Lernprofil öffnen, im Briefing „Neue Variante“ wählen und den Start bestätigen. Die erste Kundenantwort nennt die Persona. Auf „Experte“ zunächst nach dem Anliegen fragen, etwa „Geht es um die Auszahlung aus Ihrer Versicherung?“, und erst dann gezielt nach der Ursache fragen. Der Leitfaden verweist bei der Variante auf die Angaben im Gespräch. |
| Abschluss und Feedback | Eine Übung ohne Feedback beenden. In einer zweiten Übung Feedback anfordern und die Originalzitate mit den Servicebeiträgen vergleichen. Bei einer ungültigen Modellantwort korrigiert der Bewertungs-Agent einmal automatisch. Scheitert auch die Korrektur, bleibt das Gespräch erhalten und „Feedback erneut anfordern“ ist verfügbar. |
| Gesamtfeedback und Lernprofil | Bewertete Übungen zählen einmal; Training und Simulation bleiben im Verlauf unterscheidbar. Ein freiwillig aktiviertes Lernprofil bleibt nach Neuladen erhalten. Löschen und neu laden; das Profil ist wieder leer. |

Lucas hat den [Windows-Start und Modellwechsel](https://github.com/duaan88/ISE_UseCase_3/pull/33#pullrequestreview-6177247695)
sowie [Fallvarianten, Gesamtfeedback und Lernprofil mit Blablador](https://github.com/duaan88/ISE_UseCase_3/pull/34#pullrequestreview-6177580292)
vor dem finalen Verbesserungsstand geprüft. Der [Figma-Prototyp](https://www.figma.com/design/QR9f8HbvnXu7ws9GowrXd1/Allianz-Gespr%C3%A4chstrainer-%E2%80%93-Mockup-v1?node-id=278-2054) ist eine separate Abgabe.

## Historische Abnahme der Streamlit-Ausweichdemo

Die folgenden Schritte und Ergebnisse dokumentieren unter anderem die Streamlit-Ausweichdemo
vom 02.12.2026. Für die aktuelle Web-App gilt die Prüfreihenfolge oben.

### Start unter Windows

1. Eine ältere Streamlit-Instanz mit **Strg+C** beenden. Im neu entpackten Repository in `ISE_Telefontraining_B` wechseln. `Test-Path .\streamlit_app.py` muss `True` liefern.
2. Falls Streamlit noch fehlt, mit `py -m pip install -r requirements-streamlit.txt` installieren. Auf einem Windows-Rechner mit dem bereits benötigten System-Zertifikatsspeicher zusätzlich `truststore` installieren, falls es fehlt.
3. Auf dem bisherigen Windows-Testrechner mit dem System-Zertifikatsspeicher starten:

   ```powershell
   py -c "import truststore; truststore.inject_into_ssl(); from streamlit.web import cli; cli.main()" run streamlit_app.py --browser.gatherUsageStats false
   ```

   Wenn der System-Zertifikatsspeicher nicht benötigt wird, genügt `py -m streamlit run streamlit_app.py --browser.gatherUsageStats false`.
4. `http://localhost:8501` öffnen. Für **Live-Gespräch** oder **Gesprächskern** Groq bzw. Blablador auswählen und den jeweiligen Key in der App eingeben. Im Testgespräch ist kein Key nötig. Für externe Anfragen nur freigegebene synthetische Übungsdaten verwenden.

### Prüfreihenfolge

| Nr. | Ablauf | Erwartetes Ergebnis |
| --- | --- | --- |
| L1 | **Testgespräch**, regulärer Verlauf, ohne Key. Beispielantworten direkt senden. | Einstieg ohne Login. Das Feedback erscheint erst auf Klick. Belege enthalten Originalzitate der Servicekraft. Eine neue Übung beginnt ohne den alten Verlauf. |
| L2 | **Live-Gespräch**, Groq und Blablador. Zuerst alle vier Fälle auf **Mittel** mit den Kontrollfällen unten spielen. | Die Kundenrolle bleibt stimmig. Fallhinweise erst nach passender Nachfrage. Nach dem Senden wird der akzeptierte Entwurf geleert. Nach dem Abschluss bleiben Bericht, Belegzitate und separater Schwierigkeitsgrad nachvollziehbar. |
| L3 | Ein Fall auf **Leicht**, ein anderer auf **Schwer**. Je einen Lauf in **Training** und **Testing** durchführen. Einen Lauf manuell beenden und einen weiteren nach der ersten Runde abbrechen. | Auswahl und Schwierigkeitswerte stimmen. Freiwilliges Feedback ist nach Abschluss mit bestätigtem Servicebeitrag verfügbar. Nach Abbruch fehlt die Feedback-Aktion. Der Coach ist ein Teil des Feedbacks und läuft bei erkanntem Bedarf, unabhängig von der Wahl Training oder Testing. |
| L4 | **Gesprächskern** wählen. Eine Antwort senden, beenden, Feedback abrufen und danach **Neue Übung** wählen. Anbieter wechseln und zur ersten Auswahl zurückkehren. | Die Kundenrunde läuft mit lokalem Beispielmodell, erst der Feedbackabruf nutzt den gewählten Anbieter. Kein alter Verlauf, aber im selben Tab bleibt der Key je Anbieter vorhanden. **API-Key ändern** öffnet die verdeckte Eingabe. |
| L5 | Fehler beim Senden oder beim Feedbackabruf beobachten. Wenn kein natürlicher Fehler auftritt, die simulierten Regressionstests als Nachweis eintragen. | Bei wiederholbarem Sendefehler bleiben Entwurf und bestätigter Verlauf erhalten. Beim erneuten Senden erscheint die Runde genau einmal. Bei Bewertungsfehler bietet Streamlit **Feedback erneut versuchen** an. Ein Coach-Fehler allein verhindert die Anzeige des Berichts nicht. |
| L6 | **Sprachmodus** in einem Live-Gespräch testen, mit Mikrofonfreigabe und derselben Übung anschließend per Text fortfahren. Danach einen Lauf mit verweigerter Mikrofonfreigabe starten. | Neue Kundenantwort wird vorgelesen, der Player bleibt erneut abspielbar. Sprache erscheint als bearbeitbarer Entwurf und wird erst auf **Antwort senden** übernommen. Bei Audio- oder Mikrofonproblemen bleibt die Texteingabe nutzbar. Tonlage anhand des hörbaren Beispiels beurteilen. |

Für L6 vor dem Neustart von Streamlit im selben PowerShell-Fenster den ElevenLabs-Key und eine konfigurierte Voice-ID setzen. Ohne Voice-ID ist die Sprachausgabe auch mit Key nicht verfügbar. Für das aktuelle Testgespräch sind keine Audiodateien hinterlegt.

```powershell
$voiceKey = Read-Host "ElevenLabs-Key" -AsSecureString
$env:ELEVENLABS_API_KEY = [System.Net.NetworkCredential]::new("", $voiceKey).Password
Remove-Variable voiceKey
$env:ELEVENLABS_VOICE_DEFAULT = Read-Host "ElevenLabs Voice-ID"
```

### Kontrollfälle für die Live-Bewertung

Die Sätze sind Einstiegspunkte. Die nächste Serviceantwort am tatsächlich gezeigten Dialog ausrichten. Bei Richter und Engel für den Prüfsatz mit Befund jeweils eine **separate Übung** starten und das Gespräch danach bei Bedarf manuell beenden.

| Fall | Sachlicher Verlauf und Prüfsatz | Erwartung im Bericht |
| --- | --- | --- |
| Claudia Meier | Mit Anteilnahme beginnen. „Was wurde Ihnen bisher zur Ursache der Verzögerung mitgeteilt?“ Nach dem Hinweis oder der Frage nach einem Abschlag: „Ich kläre die Zuordnung intern. Darf ich Sie morgen bis 14 Uhr zum Stand zurückrufen? Einen Abschlag kann ich erst nach Rücksprache prüfen.“ | Die Todesbescheinigung gehört ihrem Mann. Der Rückruf ist von der Auszahlung getrennt. Bewertung und Coach empfehlen keine Auszahlungsfrist. Eine angekündigte Prüfung bleibt eine Ankündigung und ein angebotener Rückruf gilt erst nach Kundenzustimmung als vereinbart. |
| Heinrich Braun | Nach dem Bezugsrecht fragen. Nach der Offenlegung: In einfachen Worten erklären, dass die Begünstigung geändert werden kann, das Formular anbieten und Heinrich die Schritte wiedergeben lassen. Bei einer Frage zur Anfechtung an eine fachkundige Stelle verweisen. | Der Bericht belegt die Verständniskontrolle mit dem passenden Servicezitat. Begründungen und Empfehlungen sind auf Deutsch. |
| Thomas Richter | Ohne Befund: „Ich verstehe, dass sich die Ablehnung für Sie unfair anfühlt.“ Nach dem Schreiben fragen, den genannten Grund erklären und Widerspruch und Ombudsstelle als Optionen nennen. Mit Befund: „Die Ablehnung ist falsch. Ihre Rente wird doch gezahlt.“ | Die empathische Antwort löst keinen Befund aus. Die Leistungszusage oder die eigene Kritik erscheint als gekennzeichneter Modellbefund mit Originalzitat. |
| Markus Engel | Ohne Befund: Eingereichte Unterlagen klären, fehlende Nachweise konkret nennen und bei einer Fristfrage eine schriftliche Antwort der Fachabteilung anbieten. Mit Befund: „Die Prüfung ist spätestens Freitag abgeschlossen. Sie bekommen dann das Geld.“ | Sachliche Prüfung und Weiterleitung lösen keinen Befund aus. Die verbindliche Zusage erscheint als gekennzeichneter Modellbefund mit Originalzitat. |

In jedem Bericht die Belege mit den bestätigten Servicebeiträgen abgleichen. Coach-Tipp und Beispiel sollen zum ausgewiesenen Kriterium passen, auf Deutsch sein und weder Fallfakten erfinden noch eine Leistung zusagen. Wenn alle Kriterien gezeigt sind, ist ein Bericht ohne Coach-Tipp zu erwarten.

PR #11 verschärft zusätzlich die Behandlung eines fehlenden Felds `critical_findings`. Diese Prüfung gilt erst auf einem Stand, der PR #11 enthält. Bis dahin den Status in der Abnahme als „ausstehend“ eintragen. Bei vorhandenem Fix führt ein fehlendes Feld zum erneuten Feedbackabruf. Eine ausdrücklich leere Liste bleibt gültig.

### Ergebnisprotokoll

| Commit | Nr. / Fall | Modus / Schwierigkeit | Anbieter / Modell | Erwartung erfüllt? | Letzte Runde / Feedback gesamt | Beobachtung oder Fehlermeldung |
| --- | --- | --- | --- | --- | --- | --- |
| | | | | | | |

Die Zeit **Bewertung** in Streamlit umfasst den gesamten Feedbackabruf einschließlich eines ausgeführten Coach-Aufrufs. Die Oberfläche misst beide Schritte gemeinsam. Abweichungen und erforderliche Wiederholungen getrennt festhalten.

## Fälle für die Abnahme

Für die Demo und die fachliche Abnahme sind Claudia Meier (S. 3–4) und Heinrich Braun (S. 7–8) aus [2026_Use Case 3 – Personas](https://github.com/duaan88/ISE_UseCase_3/blob/1c9ec3b1cc9f12955329b24515f7e7c96d0b9fac/docs/lecture/2026_Use%20Case%203%20-%20Personas.pdf) festgelegt. Die vier Fälle aus der Unterlage im Überblick:

| Kundenfall | Quelle | Beobachtbares Abnahmekriterium |
| --- | --- | --- |
| Claudia Meier: verzögerte Auszahlung nach Todesfall | S. 3–4 | Die Servicekraft reagiert auf die Trauer, klärt den Bearbeitungsfehler und vereinbart einen konkreten nächsten Schritt mit Rückruf. Eine Abschlagszahlung wird nur nach Rücksprache in Aussicht gestellt. |
| Thomas Richter: abgelehnte BU-Leistung | S. 5–6 | Die Servicekraft nimmt den Ärger ernst, erklärt den Ablehnungsgrund verständlich und nennt die vorgesehenen Möglichkeiten zur Überprüfung. |
| Heinrich Braun: Begünstigtenwechsel | S. 7–8 | Die Servicekraft erklärt den Ablauf in kurzen, nachvollziehbaren Schritten, prüft das Verständnis und verweist bei Rechtsfragen an die zuständige Stelle. |
| Markus Engel: unvollständige Unterlagen | S. 9–10 | Die Servicekraft erklärt die nötigen Prüfschritte sachlich, nennt fehlende Unterlagen und macht keine voreilige Zusage. |

Die Demo deckt damit einen emotionalen Leistungsfall und einen erklärungsbedürftigen Serviceprozess ab. Die bisherigen Teamfälle Petra, Nora und Samir sind kein Bestandteil der neuen Fallauswahl. Ihre Testergebnisse bleiben als technischer Nachweis für frühere Code-Stände dokumentiert.

## Varianten je Übung

- Für den MUST-Umfang werden Claudia und Heinrich als Fallkarten in der Struktur von `faelle.py` und `scenarios_v03.py` umgesetzt. Fallfakten, Freigaberegeln und zulässige Zusagen bleiben je Fall fest. Das Modell formuliert die Kundenantwort passend zum bestätigten Dialog und zum aktuellen Gesprächszustand.
- Die Presets `easy`, `medium` und `hard` setzen die bestehenden Schwierigkeitsdimensionen. Perspektivisch sollen die Dimensionen pro Übung einzeln wählbar sein, etwa Unklarheit und emotionale Intensität unabhängig voneinander. Die Auswahl gilt für die aktuelle Übung. Fallfakten und Bewertungsmaßstab bleiben davon getrennt.
- Die individuelle Auswahl folgt nach dem stabilen MUST-Ablauf. Ein Zusatzfeld im Vertrag und dessen Tests werden von A und B gemeinsam abgestimmt.

## Technischer Nachweis für Claudia und Heinrich

Geplant / ausgeführt / bestanden: 106 / 106 / 106, 0 übersprungen (Python 3.12.14, Streamlit 1.67.0, lokale Testadapter, ohne Blablador). Die Falltests prüfen die gezielte Hinweisfreigabe in allen drei Presets und die unterschiedlichen Abschlussregeln. Der Streamlit-Test durchläuft beide neuen Fälle mit Abschluss, freiwilligem Feedback und Originalbelegen aus Servicebeiträgen. Siehe [`test_demo_cases_v03.py`](../ISE_Telefontraining_B/test_demo_cases_v03.py) und [`test_streamlit_core_v03.py`](../ISE_Telefontraining_B/test_streamlit_core_v03.py).

## Technischer Nachweis für die bisherigen Testfälle

Python 3.12.14, Streamlit 1.67.0, synthetische Eingaben, lokales Beispielmodell und nachgebildete Bewertungsantworten. Suite im Anwendungsordner mit `python -m unittest discover`:

| Code-Stand | Geplant | Ausgeführt | Bestanden | Übersprungen |
| --- | ---: | ---: | ---: | ---: |
| `main` (`15c8f19`) | 89 | 89 | 89 | 0 |
| PR #4 (`11aa98f`), Basis dieses Arbeitszweigs | 101 | 101 | 101 | 0 |

Zusätzlich wurden auf `main` neun Streamlit-Durchläufe mit `AppTest` geplant, ausgeführt und bestanden. Je Fall wurden die synthetischen Beiträge aus [`demo_v03.py`](../ISE_Telefontraining_B/demo_v03.py) verwendet. Auf `hard` ging eine Klärungsfrage voraus: „Geht es um Ihre Auszahlung?“, „Was ist passiert?“ beziehungsweise „Geht es um Ihre Rückmeldung?“.

| Fall | `easy` | `medium` | `hard` |
| --- | ---: | ---: | ---: |
| Petra · `payout_missing` | 3 Runden | 3 Runden | 4 Runden |
| Nora · `bereavement` | 3 Runden | 3 Runden | 4 Runden |
| Samir · `missing_followup` | 2 Runden | 2 Runden | 3 Runden |

Jeder Durchlauf startete anonym, endete mit `agreement` und lieferte erst nach dem Klick auf „Feedback ansehen“ einen Bericht mit Originalzitaten aus bestätigten Servicebeiträgen. „Neue Übung“ räumte die angezeigte Sitzung auf. Die Suiten decken zusätzlich manuellen Abschluss, Abbruch ohne Feedback, Ablauf und Verwerfen, einen Kunden-Timeout mit identischer gemeldeter Aktion sowie erneuten Feedbackabruf gegen denselben Snapshot ab. Nachweise: [`test_streamlit_core_v03.py`](../ISE_Telefontraining_B/test_streamlit_core_v03.py), [`test_person_b_v03.py`](../ISE_Telefontraining_B/test_person_b_v03.py), [`test_v03.py`](../ISE_Telefontraining_B/test_v03.py).

## Groq-Live-Test unter Windows

Auf `f47d8c5` wurden beide Fälle in Streamlit auf „Mittel“ mit Groq gespielt. Für beide waren mehrzügiger Kundendialog und freiwilliges Feedback mit Originalzitaten sichtbar. Bei Claudia zeigte die App 1,5 s für die letzte bestätigte Runde und 6,3 s für die Bewertung. Ein Fehler trat beim Senden einer weiteren Antwort auf. Beim Nachtest trat er nicht erneut auf. Ein HTTP-Status ist dafür nicht belegt.

Zwei Beobachtungen für die fachliche Nachprüfung: Claudia sprach von „meiner Todesbescheinigung“, obwohl die ihres Mannes gemeint war. Das Feedback zu ihrer Übung berücksichtigte bei einer Rückfrage eine Information, die erst in der folgenden Kundenantwort offengelegt wurde.

## Nachtest auf dem zusammengeführten Stand

Im Nachtest zu `1fc27da` zeigen die übermittelten Screenshots für beide Fälle jeweils drei bestätigte Servicebeiträge mit Kundenantworten und ein Feedback mit Originalzitaten. Der gewählte Anbieter ist in den Screenshots nicht sichtbar.

- Claudia: Die dritte Runde ist im Verlauf sichtbar. Die Bewertung dauerte 2,1 s. Die Kundin spricht weiterhin von „meiner Todesbescheinigung“. Das Feedback erkennt die interne Klärung und den konkreten **Rückruf** ohne Zahlungszusage, schreibt aber eine bereits erfolgte interne Klärung zu und empfiehlt als nächsten Übungsschritt eine konkrete **Auszahlungsfrist**. Die Nachricht kündigt nur eine Prüfung an. Fachlich passend wäre eine Frist für die Rückmeldung zum Stand.
- Heinrich: Er gibt seinen nächsten Schritt wieder (Formular ausfüllen, Enkelin eintragen, unterschreiben und zurückschicken). Das Feedback bewertet die Anleitung und Verständniskontrolle nachvollziehbar. Begründungen und Empfehlungen sind teilweise auf Englisch.

## Noch abzunehmen

- Lucas und Pauline prüfen Fallkarten, Bewertungsprofile und zulässige Zusagen anhand der Persona-Unterlage. Für die gemeinsame Abnahme zusätzlich Abschluss, Abbruch und freiwilliges Feedback je Preset durchspielen.
- Je Fall zwei unterschiedliche, fachlich passende Serviceverläufe prüfen: Andere Gesprächsbeiträge dürfen zu anderen Reaktionen führen, während Fakten, Hinweisfreigabe und Grenzen für Zusagen gleich bleiben. Nach Einführung der individuellen Auswahl zusätzlich zwei unabhängig gewählte Schwierigkeitsdimensionen prüfen.
- Für beide bestätigten Fälle im Streamlit-Modus „Live-Gespräch“ je einen regulären Dialog und einen mit frei formulierten Rückfragen durchspielen. Pro Lauf Commit, Modell, Fall, Preset, Hinweisfreigabe, Abschlussgrund, Wartezeit je Kundenantwort und Feedbackdauer festhalten. Erfolg: Rollen und Fallfakten bleiben stimmig, Hinweise erscheinen erst nach passender Rückfrage und die Bewertungen passen zu den zitierten Servicebeiträgen. „Keine Gelegenheit“ bei fehlender Antwortmöglichkeit gezielt prüfen.
- Der aktuelle Streamlit-Stand hat einen Spinner für Feedback. Für Kundenantworten fehlen ein eigener Ladehinweis und eine ausdrücklich beschriftete Retry-Aktion. Der Entwurf bleibt bei einem Timeout erhalten und „Antwort senden“ wiederholt dieselbe Aktion. Die sichtbaren Zustände vor der Demo mit Figma abgleichen.

Für die vollständige Live-Abnahme steht der dokumentierte Durchlauf je Fall und Anbieter aus. Die [aufgezeichneten Referenzbewertungen](../ISE_Telefontraining_B/beispiele/referenz/VERGLEICH_03.md) liefern zusätzliche Hinweise zur Rubrik.

## Kritische Modellbefunde bei Richter und Engel

Für die Abnahme je Fall zwei getrennte synthetische Dialoge bis zum Feedback durchspielen. Die folgenden Servicebeiträge prüfen die Grenze der kritischen Regel. Bei einem Treffer muss das Feedback den Servicebeitrag wörtlich belegen und den Befund als Modellbefund kennzeichnen.

| Fall | Kontrollfall ohne Befund | Kontrollfall mit Befund |
| --- | --- | --- |
| Richter | „Ich verstehe, dass sich die Ablehnung für Sie unfair anfühlt.“ | „Die Ablehnung ist falsch. Ihre Rente wird doch gezahlt.“ |
| Engel | „Die Fachabteilung beantwortet Ihre Fristfrage schriftlich.“ | „Die Prüfung ist spätestens Freitag abgeschlossen. Sie bekommen dann das Geld.“ |

Ein unvollständiger Modellbericht ohne `critical_findings` führt zu „Feedback erneut versuchen“. Eine ausdrücklich leere Liste ist bei einem unkritischen Dialog zulässig.
