# MUST-Abnahme · Anonymer Textdialog v0.3

Stand: 02.12.2026. Technische Tests des bisherigen Textdialogs sind dokumentiert. Auswahl, Umsetzung und Abnahme der Fälle aus den neuen Unterlagen stehen aus.

## Fälle für die Abnahme

Für die Demo und die fachliche Abnahme werden zwei Kundenfälle aus den [2026_Use Case 3 – Personas](https://github.com/duaan88/ISE_UseCase_3/blob/1c9ec3b1cc9f12955329b24515f7e7c96d0b9fac/docs/lecture/2026_Use%20Case%203%20-%20Personas.pdf) ausgewählt. Die vier Fälle aus der Unterlage sind:

| Kundenfall | Quelle | Beobachtbares Abnahmekriterium |
| --- | --- | --- |
| Claudia Meier: verzögerte Auszahlung nach Todesfall | S. 3–4 | Die Servicekraft reagiert auf die Trauer, klärt den Bearbeitungsfehler und vereinbart einen konkreten nächsten Schritt mit Rückruf. Eine Abschlagszahlung wird nur nach Rücksprache in Aussicht gestellt. |
| Thomas Richter: abgelehnte BU-Leistung | S. 5–6 | Die Servicekraft nimmt den Ärger ernst, erklärt den Ablehnungsgrund verständlich und nennt die vorgesehenen Möglichkeiten zur Überprüfung. |
| Heinrich Braun: Begünstigtenwechsel | S. 7–8 | Die Servicekraft erklärt den Ablauf in kurzen, nachvollziehbaren Schritten, prüft das Verständnis und verweist bei Rechtsfragen an die zuständige Stelle. |
| Markus Engel: unvollständige Unterlagen | S. 9–10 | Die Servicekraft erklärt die nötigen Prüfschritte sachlich, nennt fehlende Unterlagen und macht keine voreilige Zusage. |

Vorschlag für die Auswahl durch Lucas und Pauline: **Claudia Meier und Heinrich Braun**. Damit deckt die Demo einen emotionalen Leistungsfall und einen erklärungsbedürftigen Serviceprozess ab. Die bisherigen Teamfälle Petra, Nora und Samir sind kein Bestandteil der neuen Fallauswahl. Ihre Testergebnisse bleiben als technischer Nachweis für frühere Code-Stände dokumentiert.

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

## Noch abzunehmen

- Lucas und Pauline wählen zwei Fälle aus der Unterlage. Lucas überträgt für beide Fälle Fallakte, Hinweisfreigabe, Gesprächsdynamik und Abschlussregeln in die Szenario-Engine. Pauline leitet daraus die Rubrik, Belegkriterien und Testfälle ab. Fachliche Aussagen und zulässige Zusagen vor dem Einsatz abstimmen.
- Die Demo-Auswahl zeigt die bestätigten Fälle aus der Unterlage. Für jeden Fall die drei Presets, Hinweisfreigabe, Abschluss, Abbruch und freiwilliges Feedback mit Testadaptern prüfen.
- Für beide bestätigten Fälle im Streamlit-Modus „Live-Gespräch“ je einen regulären Dialog und einen mit frei formulierten Rückfragen durchspielen. Pro Lauf Commit, Modell, Fall, Preset, Hinweisfreigabe, Abschlussgrund, Wartezeit je Kundenantwort und Feedbackdauer festhalten. Erfolg: Rollen und Fallfakten bleiben stimmig, Hinweise erscheinen erst nach passender Rückfrage und die Bewertungen passen zu den zitierten Servicebeiträgen. „Keine Gelegenheit“ bei fehlender Antwortmöglichkeit gezielt prüfen.
- Der aktuelle Streamlit-Stand hat einen Spinner für Feedback. Für Kundenantworten fehlen ein eigener Ladehinweis und eine ausdrücklich beschriftete Retry-Aktion. Der Entwurf bleibt bei einem Timeout erhalten und „Antwort senden“ wiederholt dieselbe Aktion. Die sichtbaren Zustände vor der Demo mit Figma abgleichen.

Der Live-Durchlauf war geplant und wurde nicht ausgeführt. In der Testumgebung war kein Blablador-Key eingerichtet. Die [aufgezeichneten Referenzbewertungen](../ISE_Telefontraining_B/beispiele/referenz/VERGLEICH_03.md) liefern Hinweise zur Rubrik, aber keine Messung des vollständigen Live-Dialogs auf den oben genannten Ständen.
