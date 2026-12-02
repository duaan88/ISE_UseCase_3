# MUST-Abnahme · Anonymer Textdialog v0.3

Stand: 01.12.2026. Technische Abnahme mit Testadaptern abgeschlossen. Gemeinsame Fallentscheidung und Live-Abnahme stehen aus.

## Fälle für die Abnahme

Vorschlag für Lucas und Pauline: **Petra (verzögerte Auszahlung)** und **Nora (Todesfall)** als gemeinsame Abnahme- und Demo-Fälle. Das entspricht dem Vorschlag im [Übergabeprotokoll](handover/ISE_Use_Case_3_Uebergabeprotokoll.md). **Samir (fehlende Rückmeldung)** bleibt als dritter implementierter Fall für technische Regressionen. Alle drei Fälle sind in der Streamlit-Auswahl sichtbar. Die Auswahl im Produkt und die verbindliche Fallliste werden nach der gemeinsamen Entscheidung festgehalten.

## Technischer Nachweis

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

- Lucas und Pauline bestätigen die beiden verbindlichen Fälle und klären, ob Samir in der Demo-Auswahl sichtbar bleiben soll.
- Für beide bestätigten Fälle im Streamlit-Modus „Live-Gespräch“ je einen regulären Dialog und einen mit frei formulierten Rückfragen durchspielen. Pro Lauf Commit, Modell, Fall, Preset, Hinweisfreigabe, Abschlussgrund, Wartezeit je Kundenantwort und Feedbackdauer festhalten. Erfolg: Rollen und Fallfakten bleiben stimmig, Hinweise erscheinen erst nach passender Rückfrage und die Bewertungen passen zu den zitierten Servicebeiträgen. „Keine Gelegenheit“ bei fehlender Antwortmöglichkeit gezielt prüfen.
- Der aktuelle Streamlit-Stand hat einen Spinner für Feedback. Für Kundenantworten fehlen ein eigener Ladehinweis und eine ausdrücklich beschriftete Retry-Aktion. Der Entwurf bleibt bei einem Timeout erhalten und „Antwort senden“ wiederholt dieselbe Aktion. Die sichtbaren Zustände vor der Demo mit Figma abgleichen.

Der Live-Durchlauf war geplant und wurde nicht ausgeführt. In der Testumgebung war kein Blablador-Key eingerichtet. Die [aufgezeichneten Referenzbewertungen](../ISE_Telefontraining_B/beispiele/referenz/VERGLEICH_03.md) liefern Hinweise zur Rubrik, aber keine Messung des vollständigen Live-Dialogs auf den oben genannten Ständen.
