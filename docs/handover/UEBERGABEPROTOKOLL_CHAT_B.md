### 1. Projekt und Arbeitsstand

**Chat B · Modus EINZELCHAT · Stand 29.11.2026**

Das ISE-Projekt der Universität Hohenheim entwickelt für Use Case 3 ein Trainingssystem für herausfordernde Kundengespräche. Ziel ist ein vorführbarer Proof of Concept auf TRL 3. Mitarbeitende führen ein mehrzügiges Gespräch in einem fiktiven Fall und können anschließend Feedback mit Belegen aus dem Gespräch abrufen.

**Chat B** verantwortet Streamlit, Bewertungs-Agent, Rubrik, austauschbares Schulungswissen, freiwilliges Einzelgesprächsfeedback und Integrationstests. Freiwillige Personalisierung und ein löschbares Lernprofil folgen nach der Abnahme des Textablaufs. **Chat A** verantwortet Kunden-Agent, Szenarien, Schwierigkeit, Orchestrator und flüchtigen Gesprächszustand.

**Der maßgebliche lokale Integrationsstand ist Commit `a45003a`.** Er enthält Bs Streamlit-Arbeit auf As Backend-Stand `73bd34e`. Beide Fälle wurden mit As tatsächlichem Gesprächskern, lokalem Kundenmodell und nachgebildeter Bewertung bis zum freiwilligen Feedback durchlaufen. Offen sind der gemeinsame Live-Lauf mit Blablador und die Abnahme der Sitzungsbereinigung im Browser. Die Bestandsaufnahme für dieses Protokoll erfolgte lesend. Testergebnisse sind unten dem jeweiligen früheren Durchlauf zugeordnet.

### 2. Anforderungen und Entscheidungen

| Entscheidung | Status und Begründung |
|---|---|
| **Anonymer Streamlit-Textablauf zuerst** | Bestätigt und für Phase B freigegeben. Der Kernmeilenstein umfasst zwei fiktive Fälle, mehrzügigen Textdialog und freiwilliges Feedback. Der eigenständige Figma-Prototyp soll denselben fachlichen Ablauf zeigen. |
| **Feste Python-Orchestrierung** | Bestätigt. Python steuert Start, Rundenübernahme, Abschluss und Abruf. Die Modelle übernehmen Kundenreaktion und Bewertung. CrewAI wurde als Alternative betrachtet und für diesen Meilenstein wegen zusätzlicher Konfiguration und Abhängigkeiten zurückgestellt. |
| **Datenvertrag v0.3** | Bestätigt. Er löst v0.1 und v0.2 ab. `difficulty` ist flach aufgebaut. Abschluss-Snapshot und laufende Ansichtsrevision sind getrennt. Stärken und Verbesserungen tragen Kriterien-ID und Nachrichtenbelege. |
| **Anonym als Standard** | Bestätigt. Der v0.3-Ablauf greift auf kein Lernprofil zu und speichert den Dialog nicht dauerhaft. Ein externer Modellaufruf verarbeitet Gesprächsinhalte beim Anbieter. Dessen Bedingungen sind separat zu prüfen. |
| **Feedback erst auf Abruf** | Bestätigt. Ein regulär abgeschlossenes Gespräch mit mindestens einem bestätigten Servicebeitrag ist auswertbar. Abbruch und Beenden vor der ersten Antwort bieten kein Feedback an. Die Schwierigkeit wird separat dargestellt und verändert die Bewertungsskala nicht. |
| **Vorläufige Rubrik und festes Testmaterial** | Bestätigt. `provisional-0.1` bewertet Empathie, Anliegenklärung und den nächsten Schritt. Drei synthetische Gespräche erlauben UI- und Bewertungstests unabhängig vom Kunden-Agenten. Die endgültige Rubrik und Wissensbasis hängen von freigegebenen Allianz-Unterlagen ab. |
| **Erweiterungen nach Kernabnahme** | Offen. Training und Testing nutzen dieselbe Engine. Im aktuellen v0.3-Textlauf ist der Coach in beiden Modi aus. Coach, freiwilliges Profil und Sprache folgen später. SQLite ist als Kandidat für verdichtete Lerndaten vorgesehen. As vorhandenes älteres `lernprofil.py` ist noch nicht an Streamlit v0.3 angebunden. |

**Aus diesem Chat stammen zwei unterschiedliche Arbeitsstände.** Zuerst entstand eine FastAPI-Sprachdemo mit `app.py`, `index.html`, `speech.py` und einer vorläufigen `core_bridge.py`. Später wurde Streamlit für v0.3 zum aktuellen Einstieg. Die ältere Sprachdemo bleibt im ZIP-Arbeitsordner als Referenz. Sie gehört nicht zum Integrationscommit `a45003a`.

### 3. Umsetzung und relevante Dateien

Die folgenden Pfade beziehen sich auf das Anwendungsverzeichnis `ISE_Telefontraining_B/` innerhalb des Git-Repositories.

| Relativer Pfad | Rolle und belegte Herkunft |
|---|---|
| `streamlit_app.py` | **B.** Fallwahl, Textdialog, Schwierigkeit, Beenden, Abbrechen und Feedback. Hält den Orchestrator pro Browser-Sitzung in `st.session_state`. `build_core(customer_model, evaluation_model)` verbindet A und B. |
| `evaluation_v03.py`, `wissen/synthetisch_v03.json` | **B.** Versioniertes synthetisches Wissen, Modellauftrag und Validierung. B prüft Kriterien und Beleg-IDs und liest Originalzitat und `assisted` aus der bestätigten Nachricht. |
| `fixture_v03.py`, `beispiele/person_b_v03/*.json` | **B.** Simulierter Orchestrator und drei feste Testgespräche. Der Testmodus verwendet die vorgegebenen Beispielantworten und sendet keine Modellanfragen. |
| `test_person_b_v03.py` | **B.** Sechs Tests für Bewertung und Streamlit. Darunter Originalzitate, ungültige Belege, freiwilliger Abruf, Retry und Verwerfen. |
| `requirements-streamlit.txt`, `docs/PERSON_B_V03.md`, `README.md` | **B.** Streamlit-Abhängigkeit und Startanleitung. Im Integrationscommit wurde die vorhandene Projekt-README um einen Abschnitt ergänzt. |
| `contract_v03.py`, `orchestrator_v03.py` | **A-Stand `73bd34e`.** Vertragstypen, Dialogzustand, Abschluss-Snapshot, Versionen, Fehler, Feedback-Abruf und Ablaufbereinigung. |
| `customer_v03.py`, `scenarios_v03.py`, `demo_v03.py` | **A-Stand `73bd34e`.** Kunden-Agent und Fälle `payout_missing` (Petra) und `missing_followup` (Samir), Falllogik und reproduzierbare Terminalabläufe. |
| `PHASE_B_PERSON_A.md`, `test_v03.py`, `beispiele/v03/*.json` | **A-Stand `73bd34e`.** Übergabe, Backend-Vertragstests und vereinbarte Testgespräche. |

**Start und Konfiguration.** Aus dem Anwendungsverzeichnis starten. Dokumentiert sind Python 3.10+ und `streamlit>=1.40,<2`. Früher geprüft wurde mit Python 3.12 und Streamlit 1.67. Für Tests des gesamten Projektstands zusätzlich die Abhängigkeiten aus `requirements.txt` installieren.

```bash
python -m pip install -r requirements-streamlit.txt
python -m streamlit run streamlit_app.py --browser.gatherUsageStats false
```

- **„Testgespräch“** läuft ohne Zugangsdaten. Für Petra dreimal „Beispielantwort übernehmen“ und „Antwort senden“, danach „Feedback ansehen“. Die emotionalen und unklaren Testgespräche werden manuell beendet.
- **„Gesprächskern“** wird angezeigt, wenn As v0.3-Module verfügbar sind und `BLABLADOR_API_KEY` gesetzt ist. Er nutzt As lokales `ExampleCustomerModel` und ruft Blablador erst für angefordertes Feedback auf. `BLABLADOR_MODEL` ist optional. Dieser UI-Modus ist noch kein gemeinsamer Live-Lauf beider Agenten. As separater Einstieg für das Live-Kundenmodell ist `python demo_v03.py --live`.
- **Ältere Einstiege:** `app.py` verwendet auf As Branch weiterhin den bisherigen HTTP-Vertrag. `ISE_LERNPROFIL_DB` betrifft das ältere SQLite-Modul. Der anonyme Streamlit-Ablauf verwendet es nicht.

**Schnittstelle A ↔ B.** A stellt `start_session`, `submit_turn`, `end_conversation`, `request_feedback`, `get_session` und `discard_session` als Python-Aufrufe bereit. `scenario_options()` liefert Fall-IDs und Titel. Streamlit sendet pro Antwort den neuen Text mit `session_id`, `expected_version` und `request_id`. `SessionView` enthält bestätigte Nachrichten, Status, Abschlussgrund, Schwierigkeit und Feedbackstatus. Eine Nachricht hat `id`, `role`, `turn`, `text` und `assisted`. Die fünf Schwierigkeitswerte liegen direkt neben `preset` und sind Ganzzahlen von 1 bis 3.

Für die Bewertung liefert A `{snapshot, rubric, scenario_reference}`. B gibt `rubric_version`, `snapshot_version`, `criteria`, `strengths`, `improvements` und optionales `next_practice` zurück. Belege haben `message_id`, `quote` und `assisted`. Nur bestätigte `trainee`-Beiträge dürfen als Belege dienen. „Keine Gelegenheit“ hat eine Begründung und eine leere Belegliste. Das Modell erhält keine Sitzungs-ID, Profil-ID oder Speicherfreigabe.

`SessionError.to_dict()` liefert `code`, `message` und `retryable`. Bei `VERSION_CONFLICT` kann `current` die aktuelle Ansicht liefern. Fehlgeschlagene Kundenaufrufe lassen den bestätigten Verlauf unverändert. `MODEL_OUTPUT_INVALID` oder `MODEL_UNAVAILABLE` bei der Bewertung erhalten den Abschluss-Snapshot. Ein Retry verwendet eine neue Anfrage-ID und die aktuelle Ansichtsrevision, weiterhin mit derselben Snapshot-Version. `INVALID_STATE` deckt etwa Feedback ohne auswertbaren Abschluss ab. `SESSION_NOT_FOUND` setzt die UI zur Fallwahl zurück.

### 4. Git-Stand und lokale Änderungen

**Repository:** `duaan88/ISE_UseCase_3`. Der überprüfte Integrations-Checkout liegt in `/tmp/ise-person-b-rebase.9ZLBrn`. Sein Arbeitsbaum ist sauber. Der lokale Zweig heißt `person-a/backend-v03` und liegt genau **einen Commit vor** `origin/person-a/backend-v03`. Eine lokale Referenz für `main` war in diesem Einzelbranch-Checkout nicht vorhanden.

| Referenz oder Datei | Geprüfter Stand |
|---|---|
| `origin/person-a/backend-v03` | `73bd34eac4d0db6c597dfe19f10feda87ec559b3` · „Person A: anonymen Trainingsprototyp v0.3 hinzufügen“. Das ist die zuletzt lokal bekannte GitHub-Referenz. |
| Lokaler `HEAD` | `a45003a8fe5aaff118c03f1869c563d1d0dfca92` · „Person B: Streamlit und belegtes Feedback für v0.3“. Direkter Elterncommit ist `73bd34e`. Der Commit betrifft elf Dateien, darunter den ergänzten README-Abschnitt. |
| Patch-Prüfcheckout | `/tmp/ise-person-b-verify.SrvFSx` hat denselben Commit als Detached HEAD. Sein `origin` zeigt auf den temporären lokalen Checkout. Diese Referenz ist kein Beleg für einen GitHub-Push. |
| Aktueller Export | [person-b-streamlit-v03-neu.patch](/workspace/telefontraining/person-b-streamlit-v03-neu.patch) enthält genau den Person-B-Commit. Der Patch nennt `73bd34e` als Basis und verwendet die Repository-Pfade mit `ISE_Telefontraining_B/`. |
| Separater ZIP-Arbeitsordner | `/workspace/telefontraining/ISE_Telefontraining_B` ist keine Git-Arbeitskopie. Er enthält parallel den älteren FastAPI-/Audiostand und die B-v0.3-Dateien vor der Übertragung. Die B-Python-Dateien, Testdaten und Abhängigkeiten sind in beiden Kopien bytegleich. README und B-Integrationsdoku unterscheiden sich. |

**Push-Stand:** Für `a45003a` ist kein GitHub-Push belegt. Die Bestandsaufnahme hat die lokalen Referenzen gelesen. Sie hat den Remote-Stand nicht aktualisiert.

**Historische Exporte:** `person-b-streamlit-v03.patch` wurde gegen den archivierten FastAPI-Stand rekonstruiert. Der Nutzer meldete beim Anwenden auf As Branch einen README-Konflikt. `ISE_Telefontraining_PersonB.patch` enthält zusätzlich die frühere Sprachdemo. Für die v0.3-Integration auf `73bd34e` ist `person-b-streamlit-v03-neu.patch` der passende Export.

### 5. Tests und offene Probleme

Die folgenden Prüfungen wurden früher ausgeführt. Für die heutige Bestandsaufnahme habe ich Git und Dateien gelesen, die Tests aber nicht erneut gestartet.

| Stand | Befehl oder Prüfung | Beobachtetes Ergebnis |
|---|---|---|
| **23.11., integrierter Stand auf `73bd34e`** | `python -m unittest discover -q` mit installiertem Streamlit | **81 Tests bestanden.** 75 aus As vorhandenem Stand, sechs aus B. Der geprüfte Code entspricht dem späteren Integrationscommit. |
| **23.11., integrierter Stand** | Separater `AppTest`-Durchlauf mit `demo_v03.TURNS`, As `ExampleCustomerModel` und nachgebildetem Bewertungsklienten | Beide Fälle endeten mit `agreement`. Vor dem Klick blieb der Bericht aus. Danach war er `ready`, bezog sich auf denselben Abschluss-Snapshot und enthielt das Originalzitat. Der zusätzliche Prüflauf wurde separat ausgeführt und ist nicht Teil der sechs gespeicherten B-Tests. |
| **23.11., Export** | `git am <Patch>` in separatem Checkout auf `73bd34e` | Erfolgreich. Der resultierende Git-Dateibaum war mit `a45003a` identisch. |
| **22.11., B-ZIP-Arbeitsordner** | `python -m unittest discover -q` und Chromium mit Streamlit | **53 Tests bestanden.** Bei 430 px Breite liefen drei Runden der regulären Fixture, freiwilliges Feedback mit `regular-m006` und Rückkehr zum Start. Das war der simulierte Ablauf. |
| **13.11., ältere FastAPI-Sprachdemo** | `python -m unittest discover -v`, `python scripts/browser_smoke.py` und `python scripts/speech_smoke.py` | **47 Tests bestanden** und Browserablauf geprüft. Sprachantworten waren nachgebildet. Eine echte Hörabnahme blieb offen. Nachweis im ZIP-Arbeitsordner unter `docs/VALIDIERUNG.md`. |

**Offene Prüfungen:**

- **Live-Lauf:** Beide Agenten mit gültigem Blablador-Zugang im gemeinsamen Ablauf prüfen. Kundenreaktion, Falltreue, Ausgabeformat, Belegqualität und Antwortzeiten für Dialog und Bewertung getrennt erfassen. Die 81 Tests belegen keinen echten Anbieteraufruf.
- **Verlassene Browser-Sitzungen:** A hat einen Standardwert von 30 Minuten und `cleanup_expired()` implementiert. „Neue Übung“ verwirft den Zustand ausdrücklich. Zu prüfen bleibt, wann ein geschlossener Tab oder eine inaktive Browser-Sitzung den gespeicherten Verlauf und den Bericht tatsächlich freigibt.
- **Wiederholung nach unklarer Zustellung:** As Backend erkennt dieselbe Anfrage-ID mit denselben Daten. `streamlit_app.py:act()` erzeugt pro UI-Aktion eine neue ID. Ein Wiederanlauf nach Verbindungsverlust oder unklarer Zustellung wurde über die UI noch nicht nachgewiesen. Ein erneuter Feedbackversuch nach einem bestätigten Fehler ist davon getrennt.
- **Personalisierung und Wissen:** Für Streamlit v0.3 sind Einwilligung, getrennte Profilaktionen und Löschung noch umzusetzen oder mit A abzugleichen. Rubrik und Fallwissen sind synthetisch. Die Erkennung freier Paraphrasen und die endgültige Rubrik sind mit freigegebenem Material zu prüfen.

### 6. Übergabepunkte an den anderen Chat

- **Vertrag und Zuständigkeit:** `contract_v03.py` und `PHASE_B_PERSON_A.md` sind die Referenz für Zustand, Fehler und Abschluss. B liefert die Bewertung und Belegprüfung. Bei Änderungen an Status, Feldnamen, Revisionsregeln oder `scenario_reference` beide Seiten und die jeweiligen Tests abgleichen.
- **Doppelte Fixtures:** As `beispiele/v03/*.json` und Bs `beispiele/person_b_v03/*.json` waren beim Vergleich für alle drei Gespräche bytegleich. B lädt derzeit seinen eigenen Pfad. Bei Änderungen eine gemeinsame Quelle abstimmen oder den Gleichstand beider Kopien prüfen.
- **Bewertungsgrenze:** Im unklaren Gespräch belegen `unclear-m002` und `unclear-m004` die Klärung. Nach dem Formularhinweis in `unclear-m005` folgt keine Serviceantwort. Der nächste Schritt hat daher „Keine Gelegenheit“. Im emotionalen Gegenfall belegt `emotional-m006` „Übungsbedarf“, weil nach dem Hinweis noch eine Antwort erfolgte. Bei Rubrikänderungen beide Fälle gemeinsam als Gegenprobe erhalten.
- **Überschneidung mit dem älteren Prototyp:** `app.py`, `index.html`, `training.py`, `test_training.py` und `requirements.txt` unterscheiden sich zwischen ZIP-Arbeitsordner und Integrationscheckout. Den alten Audiostand bei Bedarf gezielt gegen As Code abgleichen. Der aktuelle B-Commit übernimmt diese Dateien nicht. Dasselbe gilt für das ältere SQLite-Modul, dessen Schnittstelle für v0.3 gesondert zu prüfen ist.
- **Grenze der Bestandsaufnahme:** Der tatsächliche heutige Arbeitsstand von Chat A ist mir nicht bekannt. Belegt sind As Commit `73bd34e`, seine Übergabedatei und die lokale Tracking-Referenz. Ob A oder der Nutzer inzwischen weitere Änderungen veröffentlicht oder Bs Patch anderswo bereits eingespielt hat, geht daraus nicht hervor.

### 7. Nächste Schritte

1. **Zielcheckout identifizieren.** Im vorgesehenen Git-Projektordner `git status --short --branch`, `git log -1 --oneline` und `git branch -avv` prüfen. Klären, ob der Baum bereits `a45003a` oder dessen Änderungen enthält. Auf der bekannten Basis `73bd34e` ist der neue Patch verifiziert. Bei abweichender Basis zuerst die elf Pfade und den README-Abschnitt vergleichen. Erledigt, wenn Basis und Integrationsstand eindeutig feststehen und kein Patch doppelt eingespielt wird.
2. **Gemeinsamen lokalen Stand reproduzieren.** In `ISE_Telefontraining_B/` die Abhängigkeiten installieren und `python -m unittest discover -q` ausführen. Danach beide Fälle über Streamlit und As Kern prüfen. Erledigt, wenn die Tests bestehen, Feedback erst auf Klick erscheint und Beleg sowie Snapshot-Version mit dem bestätigten Gespräch übereinstimmen.
3. **Live-Abnahme vornehmen.** Voraussetzung sind freigegebene fiktive Daten und ein funktionierender Teamzugang. As Live-Kundenmodell und Bs Bewertungsadapter im gemeinsamen Lauf prüfen. Erledigt, wenn ein mehrzügiger Dialog mit gültigem belegtem Feedback abgeschlossen ist und Fehlerverhalten sowie Antwortzeiten dokumentiert sind.
4. **Danach Erweiterungen abstimmen.** Für das Lernprofil Abruf, Einwilligung, Speicherung und Löschung klären. Bei freigegebenem Allianz-Material Rubrik und Wissensversion gemeinsam aktualisieren. Sprache aus dem älteren Prototyp erst nach Abgleich der Transport- und Zustandslogik wieder aufnehmen.

**Erster konkreter Arbeitsschritt für den nächsten Codex-Chat:** Im vorgesehenen Git-Projektordner `git status --short --branch` und `git log -1 --oneline` ausführen und den Stand mit `73bd34e` und `a45003a` abgleichen.
