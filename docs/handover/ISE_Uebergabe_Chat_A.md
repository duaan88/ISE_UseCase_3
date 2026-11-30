# Übergabeprotokoll · ISE Use Case 3 · Chat A

## 1. Projekt und Arbeitsstand

**Chat A · Einzelchat · Stand 29.11.2026.** Das Projekt **ISE Use Case 3** soll für den Allianz-Kundenservice einen mehrgängigen Trainingsdialog mit fiktiven Kundengesprächen und freiwillig abrufbarem, belegtem Feedback demonstrieren. Person A verantwortet Gesprächskern, Kunden-Agent, Szenarien, Schwierigkeit, flüchtigen Gesprächszustand und Orchestrierung. Person B verantwortet Streamlit, Bewertung, Rubrik, Wissenskomponente und die gemeinsame Integration.

**Aus diesem Chat belegt:** Zuerst wurde der vorhandene FastAPI-Prototyp um Direktstart im Kern, freiwillige Selbsteinschätzung, Fallkarten, Coach-Entwürfe, Feedback und ein optionales SQLite-Lernprofil erweitert. Anschließend wurde in Phase A mit Person Bs Rückmeldung der Datenvertrag v0.3 abgestimmt. Nach der ausdrücklichen Freigabe wurde Person As Phase-B-Anteil als separater, anonymer Textablauf umgesetzt.

**Im aktuellen Workspace vorgefunden:** Der lokale Checkout enthält den vollständigen Stand von A. Eine zweite Kopie außerhalb des Git-Repos enthält dieselben 25 Projektdateien bytegleich. Beide v0.3-Fälle laufen bis zur Vereinbarung. Der Feedbackabruf funktioniert mit einer nachgebildeten Bewertungsfunktion. Streamlit, die tatsächliche Bewertung und der Blablador-Livetest sind im verfügbaren Stand nicht belegt.

## 2. Anforderungen und Entscheidungen

| Status | Entscheidung und Begründung |
|---|---|
| **Bestätigt** | Der erste Meilenstein ist ein **anonymer mehrgängiger Textdialog** mit Fallauswahl, grundlegender Schwierigkeit und Feedback auf ausdrücklichen Abruf nach einem auswertbaren Ende. Die Anwendung speichert Dialoge in diesem Modus nur im Arbeitsspeicher. Die Datenverarbeitung durch den Modellanbieter ist separat zu prüfen. |
| **Bestätigt** | Ein **fester Python-Orchestrator** steuert Stimmung, Hinweisfreigabe und Gesprächsabschluss. Der Kunden-Agent formuliert einmal pro Runde. Der Bewertungs-Agent läuft erst bei Abruf. Die Aufteilung hält Zustandswechsel testbar und spart einen zusätzlichen Modellaufruf pro Runde. |
| **Zurückgestellt** | CrewAI und ein zusätzlicher Regie-Agent kommen erst bei belegtem Nutzen für die Erkennung freier Formulierungen oder die Orchestrierung wieder infrage. Coach, Audio und personalisierte Nutzung folgen nach dem stabilen Textablauf. Die vorhandene SQLite-Implementierung gehört zum älteren Prototyp. |
| **Bestätigt** | Die Schwierigkeit wird separat von der Leistung angezeigt. `easy`, `medium` und `hard` setzen fünf Werte für Emotion, fachliche Komplexität, Unklarheit, Gesprächsdynamik und Informationslast. Individuelle Kombinationen sind späterer Ausbau. |
| **Implementierte Vorschlagswerte** | Sechs bestätigte Runden, höchstens 2.000 Zeichen pro Servicebeitrag und 30 Sekunden Timeout für den v0.3-Kundenaufruf. Zwei aufeinanderfolgende bestätigte Runden mit Ärger 5 lösen eine Eskalation aus. Die Reihenfolge bei gleichzeitigem Eintritt lautet Eskalation, Vereinbarung, Rundenlimit. Sitzungsablauf nach 30 Minuten Inaktivität ist konfigurierbar. Die Bereinigung verlassener Browser-Sitzungen bleibt offen. |
| **Älterer Konzeptstand** | `Umsetzungskonzept.docx` auf `origin/main` beschreibt CrewAI mit vier Agenten, darunter Koordination und Szenarioerstellung. Die ältere Prototyp-Dokumentation beschreibt ebenfalls mehrere Rollen und einen anderen Feedbackpfad. Für As freigegebenen MVP gelten der v0.3-Code und `PHASE_B_PERSON_A.md`. Ob das Team die Dokumente gemeinsam aktualisiert hat, ist nicht belegt. |

Für den ISE-Rahmen wurden in diesem Chat Kick-off, Coding-Workshop, Techstack und Morphologische Box ausgewertet. Ziel ist ein lauffähiger PoC mit einfacher Streamlit-Oberfläche. Figma bleibt eine separate, konzeptionell abgestimmte Abgabe. Die Fallfakten und Bewertungsbeispiele sind synthetisch. Allianz-Schulungswissen soll erst aus dafür freigegebenen Unterlagen abgeleitet und versioniert werden.

## 3. Umsetzung und relevante Dateien

Die Pfade sind relativ zum Repository-Root.

| Pfad | Rolle |
|---|---|
| `ISE_Telefontraining_B/contract_v03.py` | Öffentliche Datentypen für `SessionView`, `CompletedSessionSnapshot`, `EvaluationInput`, `Feedback` und `SessionError`. |
| `ISE_Telefontraining_B/orchestrator_v03.py` | Sitzungsstart, Runden, Versionskonflikte, Wiederholungen, Ende, Abbruch, Feedbackabruf, Retry und Verwerfen. |
| `ISE_Telefontraining_B/scenarios_v03.py` | `scenario_options()`, Schwierigkeitsprofile und Fallregeln. Fälle `payout_missing` (Petra) und `missing_followup` (Samir). Szenario- und Wissensversion `synthetic-0.1`. |
| `ISE_Telefontraining_B/customer_v03.py` | Kunden-Agent, Prüfung der Modellausgabe und lokales Beispielmodell. Verwendet den Blablador-Adapter aus `training.py`. Die Fallkarten liegen in `faelle.py`. |
| `ISE_Telefontraining_B/demo_v03.py`, `ISE_Telefontraining_B/test_v03.py` | Lokaler Einstieg und Tests für den neuen Ablauf. |
| `ISE_Telefontraining_B/beispiele/v03/{regular,emotional,unclear}.json` | Synthetische v0.3-Testgespräche mit stabilen Nachrichten-IDs. Ohne Kunden-Agent nutzbar. |
| `ISE_Telefontraining_B/PHASE_B_PERSON_A.md` | Aktuelle technische Übergabe mit Aufrufbeispiel für Streamlit und Verantwortungsgrenze zur Bewertung. |
| `ISE_Telefontraining_B/{app.py,index.html,training.py,lernprofil.py,requirements.txt}` | Älterer FastAPI-Prototyp. `app.py` bedient den bisherigen Vertrag mit Pflichtumfrage in der Oberfläche. `training.py` und `faelle.py` werden zusätzlich vom v0.3-Kern genutzt. |
| `ISE_Telefontraining_B/{README.md,ARBEITSSTAND.md,UEBERGABE_PERSON_2.md,ISE_EINORDNUNG.md}` | Dokumentation und Kursbezüge des älteren Stands. `UEBERGABE_PERSON_2.md` beschreibt die frühere Transportintegration. |

**Start aus dem Repository-Root:**

```bash
cd ISE_Telefontraining_B
python -B demo_v03.py
python -B demo_v03.py --scenario missing_followup
```

Der v0.3-Kern benötigt Python 3.10+ und die Standardbibliothek. Für `python -B demo_v03.py --live` wird `BLABLADOR_API_KEY` benötigt. `BLABLADOR_MODEL` ist optional. Der ältere FastAPI-Pfad startet nach Installation von `requirements.txt` mit `python -m uvicorn app:app --host 127.0.0.1 --port 8000`. `ISE_LERNPROFIL_DB` konfiguriert ausschließlich die ältere Profilfunktion. Ein Streamlit-Einstieg ist im vorliegenden Checkout nicht enthalten.

**Schnittstelle zu B:**

- Eine `Orchestrator`-Instanz pro Browser-Sitzung über Streamlit-Reruns erhalten. `start_session(...)` erwartet `contract_version="0.3"`, `request_id`, `scenario_id`, `difficulty_preset`, `usage_mode="anonymous"`, `training_mode` (`training` oder `testing`), `coach_enabled=False`, `profile_id=None` und `consent_to_store=False`. `SessionView` liefert unter anderem `session_id`, `version`, `status`, `end_reason`, `difficulty`, `messages`, `snapshot_version`, `feedback_status` und `feedback`.
- `submit_turn`, `end_conversation` und `request_feedback` erhalten `session_id`, `expected_version` und `request_id`. Eine Wiederholung derselben erfolgreichen Aktion mit ursprünglicher ID und Version liefert den aktuellen Stand. Neue Aktionen mit veralteter Version liefern `VERSION_CONFLICT`. Fehlgeschlagene Kundenrunden hinterlassen keine halbe Runde und keine vorgezogene Hinweisfreigabe.
- `end_conversation` nimmt `finish` oder `abort`. Automatische Endgründe erscheinen bereits im Rundenergebnis. Bei Abbruch oder Abschluss ohne bestätigten Servicebeitrag bleibt `snapshot_version=None`. Feedback erst anbieten, wenn `status == "completed"` und `snapshot_version` gesetzt ist. `discard_session` entfernt Verlauf, Snapshot und Bericht.
- B bindet `evaluator(evaluation_input)` und `rubric` gemeinsam an `Orchestrator` an. Die Rubrik braucht einen nichtleeren String unter `version`. Der Evaluator erhält ein Dictionary mit `snapshot`, `rubric` und `scenario_reference`. `scenario_reference["allowed_next_step"]` ist im Code ein String. Nachrichten im Snapshot enthalten `id`, `role`, `turn`, `text` und `assisted`.
- Das Ergebnis enthält `rubric_version`, `snapshot_version`, `criteria`, `strengths`, `improvements` und `next_practice`. B prüft die `criterion_id` sowie die Belege für Kriterien, Stärken und Verbesserungen. Jeder Beleg enthält `message_id`, `quote` und `assisted`. Zitate und Hilfemarkierung stammen aus bestätigten `trainee`-Nachrichten. A prüft Versionsbezug und äußere Berichtsstruktur.
- `SessionError.to_dict()` liefert `code`, `message` und `retryable`. Relevante Codes sind `VALIDATION_ERROR`, `INVALID_STATE`, `VERSION_CONFLICT`, `SESSION_NOT_FOUND`, `MODEL_UNAVAILABLE` und `MODEL_OUTPUT_INVALID`. Bei einem Feedbackfehler steht die aktualisierte Ansicht in `SessionError.current`. Retry nutzt eine neue Anforderungs-ID und die aktuelle Ansichtsrevision. `snapshot_version` und Rubrikversion bleiben gleich.

## 4. Git-Stand und lokale Änderungen

| Punkt | Befund |
|---|---|
| Repository und Checkout | [duaan88/ISE_UseCase_3](https://github.com/duaan88/ISE_UseCase_3), lokaler Checkout `/workspace/ISE_UseCase_3`. |
| Branch und HEAD | `person-a/backend-v03` auf `07040f524482b9561afdd6a33253dd5955ba0fda` vom 23.11.2026. Der Commit fügt 25 Dateien unter `ISE_Telefontraining_B/` hinzu. |
| Zuletzt bekannter Remote-Stand | Lokales `origin/main` auf `740d63a` („Dokumentation erstellt“). Davor `b69e3ab` mit `Umsetzungskonzept.docx`. HEAD liegt einen Commit vor dem lokalen `origin/main`. Ein Remote-Tracking-Branch für A oder B war nicht vorhanden. Für diese Übergabe wurde kein Fetch ausgeführt. |
| Push | Der GitHub-Connector und der anschließende Git-Push als `LucasAV41` wurden am 23.11. mit `403` abgewiesen. Die letzte damalige Abfrage zeigte nur `main`. Ein Push von `07040f5` ist somit nicht belegt. |
| Lokale Dateien | Der Checkout ist sauber. Es gibt keine relevanten uncommitteten oder ungetrackten Projektdateien. Ignoriert ist lediglich ein vorhandener Python-Cache im Projektordner. Die externe Kopie `/workspace/ISE_Telefontraining_B` entspricht den 25 getrackten Projektdateien. Der [Git-Patch](ISE_UseCase_3_person-a_backend-v03.patch) außerhalb des Checkouts enthält Commit `07040f5`. |

Die Word-Dokumente und das Root-README lagen bereits auf der Basis von A. Ihre Zuordnung zu Chat B wäre ohne dessen Protokoll oder sonstigen Beleg nicht belastbar.

## 5. Tests und offene Probleme

Alle Befehle in `ISE_Telefontraining_B/` ausführen.

| Wann und wo | Befehl | Ergebnis |
|---|---|---|
| **Aktuell am 29.11.**, HEAD `07040f5`, Python 3.12.14 | `python -B -m unittest -q test_v03 test_training` | **56 bestanden**. Enthält alle 14 v0.3-Tests und 42 Bestandstests. |
| **Aktuell am 29.11.**, gleicher Stand | `python -B demo_v03.py` und `python -B demo_v03.py --scenario missing_followup` | Petra: `agreement`, Snapshot 3, sieben Nachrichten. Samir: `agreement`, Snapshot 2, fünf Nachrichten. Bei beiden bleibt Feedback auf `not_requested`. |
| **Früher am 23.11.**, Checkout mit `07040f5` | `python -m unittest -q` | **75 bestanden**. Die 19 SQLite-Tests wurden für diese lesende Bestandsaufnahme nicht erneut ausgeführt, da sie temporäre Datenbankdateien anlegen. |

Die v0.3-Tests decken unter anderem Hinweisfreigabe, Eskalation, Rundenlimit, Modellfehler ohne halbe Runde, Wiederholung, unveränderliche Feedback-Snapshots, doppelten Abruf, Verwerfen und Belegzuordnung mit nachgebildeter Bewertung ab.

**Offen sind** der echte Blablador-Aufruf für beide Szenarien, Antwortzeiten, Falltreue und Aussagen zur Datenverarbeitung durch den Anbieter. Der frühere Versuch mit `--live` endete mangels `BLABLADOR_API_KEY` mit `MODEL_UNAVAILABLE`. Die lokalen Regeln erkennen nur ausgewählte Sprachmuster. Freie Paraphrasen, insbesondere für die Hinweisfreigabe und die Erkennung einer Vereinbarung, gehören in die gemeinsame Abnahme. Ebenfalls offen sind die tatsächliche Streamlit-Integration, die Bewertungsqualität der echten Rubrik und die Bereinigung bei Browser-Abbruch.

## 6. Übergabepunkte an den anderen Chat

**Der tatsächliche Implementierungs- und Git-Stand von Chat B ist unbekannt.** Belegt ist Bs Rückmeldung zum Vertrag: flache Schwierigkeit, Kriterien-IDs für Stärken und Verbesserungen, stabile Snapshot-Version und klare Regeln für Feedbackverfügbarkeit. Diese Punkte stehen in v0.3. Im vorliegenden Checkout gibt es keinen separaten B-Branch und keine verifizierte Implementierung von Streamlit oder Bewertungs-Agent.

| Gemeinsamer Punkt | Beim Abgleich prüfen |
|---|---|
| `contract_v03.py` und `beispiele/v03/` | B erwartet dieselben Feldnamen, Datentypen, Modi und Abschlussgründe. Die Fixtures als gemeinsame Testgrundlage übernehmen. |
| Bewertungsinput und Belege | Vereinbarte Rubrikversion und Form der Fallreferenz mit B vergleichen. `unclear-m002` und `unclear-m004` belegen Klärung. Beim nächsten Schritt gilt dort `Keine Gelegenheit` mit `evidence=[]`, da nach `unclear-m005` kein Servicebeitrag folgt. `emotional-m006` belegt den Gegenfall `Übungsbedarf`. |
| Streamlit und Sitzungszustand | Orchestrator über Reruns erhalten. Bei Versionskonflikten die aktuelle Ansicht übernehmen. Feedback erst auf Abruf auslösen und beim Start einer neuen Übung die alte Sitzung verwerfen. |
| Ältere Dateien und mögliche Überschneidung | Falls B `training.py`, `faelle.py`, `requirements.txt`, README oder eigene Vertragsdateien bearbeitet hat, Unterschiede vor dem Zusammenführen gezielt prüfen. Der alte FastAPI-Feedbackpfad verwendet ein anderes Format und ersetzt den v0.3-Evaluator nicht. |

## 7. Nächste Schritte

1. **B-Stand identifizieren.** Bs Protokoll und den dort genannten Checkout, Branch oder Commit abgleichen. Erledigt, sobald die betroffenen B-Dateien und ihre Basis bekannt sind und gemeinsame Änderungen von parallelen Änderungen unterschieden werden können.
2. **Den fertigen A-Commit für B verfügbar machen.** Voraussetzung ist eine GitHub-Verbindung mit Schreibzugriff oder die lokale Übernahme des vorbereiteten Patches durch B. Erledigt, sobald B `07040f5` oder denselben geprüften Dateiinhalt als Integrationsbasis vorliegen hat.
3. **Vertrag und Bewertung zusammenführen.** B zuerst gegen die drei Fixtures testen, dann Bewertungsfunktion und Rubrik an `Orchestrator` übergeben. Erledigt, wenn gültige Belege als Originalzitate erscheinen und falsche IDs, falsche Rollen sowie das Verwechseln der Versionsfelder erkannt werden.
4. **Gemeinsamen Streamlit-Durchlauf abnehmen.** Petra bis zur Vereinbarung führen, Feedback erst danach auf Abruf anzeigen, einen Bewertungsfehler mit Retry prüfen und beim Start einer neuen Übung die alte Sitzung verwerfen. Erledigt, wenn alle Schritte mit dem lokalen Modell reproduzierbar sind.
5. **Live-Anbindung abnehmen.** Mit freigegebener Modellkonfiguration beide Fälle mit synthetischen Eingaben ausführen und Antwortzeiten, Falltreue und Fehlerverhalten festhalten.

**Erster konkreter Arbeitsschritt für den nächsten Codex-Chat:** Im Checkout `/workspace/ISE_UseCase_3` mit `git branch -avv` den lokalen Stand prüfen und anhand von Bs Protokoll den B-Commit ermitteln. Sobald er vorliegt, dessen Vertrags-, Fixture- und Oberflächendateien mit `07040f5` vergleichen.
