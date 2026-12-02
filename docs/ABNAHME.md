# MUST-Abnahme · Anonymer Textdialog v0.3

Stand: 02.12.2026. Fallkarten und Bewertungsprofile für Claudia Meier und Heinrich Braun stammen aus PR #5 und sind im Integrationsbranch enthalten.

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
