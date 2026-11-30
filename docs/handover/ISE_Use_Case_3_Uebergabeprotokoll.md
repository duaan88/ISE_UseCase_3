# Übergabeprotokoll · ISE Use Case 3

**Stand der Übergabe:** 30. November 2026  
**Projekt:** Trainingssystem für herausfordernde Telefonate · Universität Hohenheim · Mastermodul Information Systems Engineering  
**Team:** Lucas (Person A), Pauline (Person B), separates Figma-Team  
**Hackathon:** 2.–4. Dezember 2026  
**Technischer Bezug:** Python-Datenvertrag v0.3 aus den Phase-B-Berichten

## 1. Wo die Weiterarbeit beginnt

Phase B wurde vom Team für den anonymen Textablauf freigegeben. Lucas hat einen Python-Gesprächskern mit zwei fiktiven Fällen vorgeführt. Pauline hat Streamlit und die Bewertung mit vorbereiteten Testgesprächen geprüft. Bei Paulines Test fehlten Lucas’ neue Python-Module in ihrem Workspace. **Der letzte belegte Stand in diesem Chat sind zwei separat getestete Beiträge.** Der aktuelle Git-Stand, eine mögliche spätere Zusammenführung und der End-to-End-Lauf mit echten Blablador-Aufrufen sind anhand der Berichte unbestätigt. Die in dieser Übergabe genannten Testergebnisse stammen von A und B.

**Zuerst den aktuellen Checkout prüfen.** Falls die beiden Beiträge inzwischen zusammengeführt sind, direkt die gemeinsame Abnahme aus Abschnitt 7 ausführen. Falls ein Beitrag fehlt, die tatsächlichen Codeänderungen aus dem jeweiligen Branch bzw. Workspace übernehmen. Die beiden Codex-Chats und ihre Berichte liefern Kontext, die Python-Dateien und Tests gehören ins gemeinsame Repository.

**Eine fachliche Entscheidung parallel klären.** Der berichtete Code enthält verzögerte Auszahlung und fehlende Rückmeldung. Der aktualisierte Masterprompt vom 25.11. nennt verzögerte Auszahlung und Todesfall als vorgeschlagene Kernfälle. Samirs Rückmeldungsfall ist als zweiter technischer Testfall nutzbar. Entscheidet mit den verfügbaren Allianz-Unterlagen, welche zwei Fälle fachlich abgenommen und vorgeführt werden. Der Verlustfall samt eigener Rubrik ist im berichteten Stand unbestätigt.

## 2. Projektziel, Abgaben und Herkunft der Anforderungen

Neue Mitarbeitende im Allianz-Kundenservice üben mit einem dynamischen KI-Kunden empathische und fachlich vorsichtige Gesprächsführung. Die fiktive Berufseinsteigerin **Lea Schneider** braucht wiederholbare Übungen, verständliche Rückmeldung und freiwillige Hilfe. Der fiktive erfahrene Mitarbeiter **Thomas Berger** braucht einen direkten Einstieg, anspruchsvollere Fälle und konkretes Feedback. Vertiefung für UX-Entscheidungen über eine Value Proposition Canvas mit Jobs, Pains, Gains und der passenden Value Map.

| Herkunft | Relevante Vorgabe oder Entscheidung |
|---|---|
| Kick-off, Folie 19 | Hackathon vom 2. bis 4. Dezember 2026. |
| Kick-off, Folien 20–21 | Zwei konzeptionell abgestimmte Prototypen. Das Backend demonstriert den Funktionsnachweis auf TRL 3 mit einem GenAI-basierten Multiagentensystem und einfacher Oberfläche. Foundation-Model-Training und Fine-Tuning, produktive Logins, Betrieb, Hosting und Wartung liegen außerhalb des vorgesehenen Scopes. |
| Kick-off, Folie 25 | Lauffähiges, kommentiertes Backend und Figma-Prototyp, zusammen 75 %. Bewertet werden u. a. Eignung und Nachvollziehbarkeit der Orchestrierung, Komplexität, Backend-Performance und UX/UI. Pitch 15 % mit Live-Demo, ausgeglichenen Redeanteilen und Zuständigkeiten auf einer Backup-Folie. Einzelbericht 10 %, 2–3 Seiten zur Reflexion, Eigenleistung und Teamarbeit. |
| Kick-off, Folie 31 | Use Case 3 mit Fallauswahl, simuliertem Kunden und optionalem KI-Feedback nach dem Gespräch. |
| Teamentscheidung | Das Backend **bietet** Einzelgesprächsfeedback als MUST. Die übende Person entscheidet nach Abschluss über den Abruf. Streamlit ist die einfache Oberfläche der Backend-Abgabe. Figma bleibt eine eigene Abgabe mit demselben fachlichen Ablauf. Eine Umsetzung des Figma-Designs als angebundenes Frontend ist optional. |
| Technische Entscheidung für v0.3 | Deterministischer Python-Orchestrator für Zustände und Übergaben, Kunden- und Bewertungs-Agent für die sprachlichen Aufgaben, Blablador für Live-Modellaufrufe. Fester Python-Ablauf ermöglicht kontrollierbare Fallfreigabe, reproduzierbare Tests und überschaubare Modellaufrufe. CrewAI bleibt eine Alternative, falls die Agentenkoordination einen konkreten Zusatznutzen bietet. |
| Annahme / fachliche Abhängigkeit | Fälle, Regeln und Rubrik sind synthetisch und vorläufig. Allianz-Unterlagen erst nach Verfügbarkeit und Freigabe einarbeiten. Den zulässigen Umfang der Vorarbeit bei Bedarf anhand des Kursrahmens bestätigen. |

### Arbeitsunterlagen

Kick-off vom 16.10.2026 (Folien 19–21, 25, 31), Coding-Workshop vom 30.10.2026, ISE-Techstack, Morphologische Box und ergänzende Erläuterungen. Coding-Aufgaben 1/2 mit Lösungsarchiv als technische Referenz nutzen. GenAI-Paper und Common-Ground-Hinweise sind Workshopmaterial. Quellen für Fachregeln und Rubrik bei späterer Einbindung mit Seite oder Abschnitt festhalten.

- [Aktueller Masterprompt](https://chatgpt.com/library?file_id=libfile_58166fc641848191b3a42db2bfb0f3fc&account_id=personal)
- [Anforderungen vom 25.11.2026](https://chatgpt.com/library?file_id=libfile_b3ef94b71ab08191a491aa1771e71ab2&account_id=personal)
- [Konsolidierte Gesamtanforderungen vom 25.11.2026](https://chatgpt.com/library?file_id=libfile_a78e399864348191b6af2d13a7750d12&account_id=personal)

Die älteren Rollenprompts und der ursprüngliche FastAPI-Textprototyp dokumentieren die Vorgeschichte. Der aktuelle Masterprompt und der im gemeinsamen Checkout bestätigte Vertrag haben Vorrang bei Zuständigkeiten, Startpunkten und Datenformaten. Das Diskussionsschema aus der Anforderungsliste ist ein fachlicher Entwurf. Für die konkrete Integration sind `contract_v03.py`, die gemeinsam vereinbarten Fixtures und Tests maßgeblich, sofern kein neuerer Vertrag vereinbart wurde.

## 3. Funktionsumfang und Rollen

| Priorität | Funktionsumfang |
|---|---|
| MUST | Zwei fiktive Szenarien mit Presets leicht, mittel, schwer. Mehrzügiger Textdialog in Streamlit, anonymer Direktstart, dynamischer Kunden-Agent mit LLM, zentraler Orchestrator, flüchtiger Verlauf, Abschluss und Abbruch, freiwillig abrufbares Einzelgesprächsfeedback mit Belegen, Fehlerbehandlung und Funktionstests. |
| SHOULD nach stabilem Kern | Training und Testing auf derselben Engine. Coach im Training zuschaltbar, im Testing deaktiviert. Individuelle Schwierigkeitseinstellungen. Freiwilliger Einstiegsfragebogen und getrenntes, löschbares Lernprofil mit Einwilligung, SQLite als Option. Einfache Spracheingabe und -ausgabe nur bei stabiler Integration. |
| CAN | Gesamtfeedback über mehrere Übungen, Fortschrittsdashboard, komplexere adaptive Auswahl, automatisch erzeugte Fälle, kontinuierlicher Echtzeit-Sprachdialog mit emotionsabhängiger Stimme, technisch angebundenes Figma-Frontend. |

- **A · Lucas:** Szenario-Engine, Fallprofile, Schwierigkeit, Kunden-Agent, Gesprächsdynamik, Orchestrator und Short-Term Memory. Pflegt fachlichen Sitzungszustand und regelbasierte Informationsfreigabe. Unterstützt später Coach und Sprache nach Priorität.
- **B · Pauline:** Bewertungs-Agent, Rubrik, Belegvalidierung, Wissenskomponente, Streamlit, Feedbackdarstellung und Integrationstests. Später freiwilliger Nutzungsmodus und Lernprofil.
- **Gemeinsam:** Vertragsänderungen, gemeinsame Testdaten, End-to-End-Abnahme, Versionsabgleich von Szenario und Wissen, Figma-Abstimmung, Demo und Fehlerpfade.

**Nutzerablauf**

Anonym starten → Fall und Schwierigkeit wählen → mehrzügig mit der Kundensimulation sprechen bzw. schreiben → automatisch oder manuell beenden → optional „Feedback ansehen“ → „Neue Übung“ oder Sitzung verwerfen. Abbruch ist ein eigener Pfad. Für den ersten Textmeilenstein bleibt der Coach in beiden Trainingsmodi aus. Der früher besprochene „abgesicherte Modus“ ist eine Erweiterung im freiwilligen Training, etwa mit einem Hinweis bei einer belegten kritischen Zusage. Scope für die Erweiterung vor Implementierung klären.

Die **Schwierigkeit** umfasst Emotion, fachliche Komplexität, Unklarheit, Gesprächsdynamik sowie Gesprächsumfang und Informationslast. Presets bilden die fünf Dimensionen auf Werte 1–3 ab. Schwierigkeit beschreibt den Fall und wird separat angezeigt. Empathie und treffende Nachfragen können das Verhalten des Kunden verändern. Freie Einzelregler und ein möglicher Summenwert sind keine Grundlage für die Leistungsbewertung des MVP.

## 4. Architektur und Schnittstelle v0.3

Streamlit hält pro Browser-Sitzung eine Orchestrator-Instanz über Reruns. A hält den bestätigten Verlauf. Streamlit sendet Sitzungs-ID, erwartete Version, Anforderungs-ID und die aktuelle Aktion. Der Orchestrator prüft den Zustand, berechnet die Fallfreigabe und ruft den Kunden-Agenten einmal pro Runde auf. Bei einem Kundenmodellfehler bleiben bestätigter Verlauf, Stimmung und Hinweise konsistent. Beim auswertbaren Ende entsteht eine eingefrorene Kopie des Verlaufs. B bekommt sie erst beim freiwilligen Feedbackabruf und validiert die Modellantwort vor der Anzeige.

| Datenobjekt | Inhalt und Regeln |
|---|---|
| Sitzungsansicht | `contract_version`, `session_id`, `version`, `usage_mode`, `training_mode`, `scenario_id`, `scenario_version`, `knowledge_version`, `difficulty`, `coach_enabled`, `profile_id`, `consent_to_store`, `status`, `end_reason`, `snapshot_version`, `messages`, `feedback_status`, `feedback`. Exakte Typen und Enums aus `contract_v03.py` übernehmen. |
| Nachricht | Innerhalb der Sitzung eindeutige und nach Bestätigung stabile Nachrichten-ID im Feld `id`, `role` mit `customer` oder `trainee`, Rundennummer `turn` ab 0 für den Kundeneinstieg, `text`, `assisted`. Bewertung zitiert bestätigte Beiträge der Servicekraft. |
| Abschluss-Snapshot | Unveränderliche bestätigte Nachrichten samt Abschluss- und Fallmetadaten. Nur bei auswertbarem Abschluss. `get_completed_snapshot(sid)` liefert den Snapshot, dessen `to_dict()` eine eigenständige JSON-taugliche Kopie liefert. |
| Bewertungseingabe | `snapshot`, `rubric`, `scenario_reference`. Profil-ID, Speicherfreigabe und UI-Entwürfe bleiben außerhalb des Bewertungs-Agenten. Szenario-, Wissens- und Rubrikversion konsistent halten. |
| Feedback | Strukturierte Kriterien, Begründungen, Stärken, Verbesserungen und ggf. nächster Übungsschritt. Bericht und Anfrage verwenden dieselbe Rubrik- und Snapshot-Version. B validiert Rubrikkriterien und Beleg-IDs, liest Originalzitate und Hilfemarkierungen aus den referenzierten Nachrichten. „Keine Gelegenheit“ hat eine Begründung und leere Belegliste. |

Für den anonymen Start gelten `usage_mode="anonymous"`, `profile_id=None`, `consent_to_store=False`. Für den ersten Durchlauf `coach_enabled=False`. `training_mode` unterscheidet `training` und `testing`. Der Orchestrator behandelt abgeschlossene und abgebrochene Gespräche getrennt. Die Oberfläche bietet Feedback bei `status == "completed"` und vorhandener `snapshot_version` an. Abbruch und manuelles Beenden vor dem ersten Servicebeitrag bleiben ohne Bewertungs-Snapshot.

### Python-Übergabe für Streamlit

```python
from customer_v03 import CustomerAgent, ExampleCustomerModel
from orchestrator_v03 import Orchestrator
from scenarios_v03 import scenario_options

# bewerten und rubrik stellt Person B bereit.
core = Orchestrator(CustomerAgent(ExampleCustomerModel()),
                    evaluator=bewerten, rubric=rubrik)
view = core.start_session(
    contract_version="0.3", request_id="start-001",
    scenario_id="payout_missing", difficulty_preset="medium",
    usage_mode="anonymous", training_mode="training", coach_enabled=False,
    profile_id=None, consent_to_store=False,
)
sid = view["session_id"]
view = core.submit_turn(sid, expected_version=view["version"],
                        request_id="turn-001", text="Haben Sie einen Brief erhalten?")
# Den manuellen Abschluss nur bei aktiver Sitzung anbieten.
if view["status"] == "active":
    view = core.end_conversation(sid, expected_version=view["version"],
                                 request_id="end-001", action="finish")
# Beim Klick auf „Feedback ansehen“ und auswertbarem Abschluss.
if view["status"] == "completed" and view["snapshot_version"] is not None:
    view = core.request_feedback(sid, expected_version=view["version"],
                                 request_id="feedback-001")
# Erst bei „Neue Übung“ oder beim expliziten Verwerfen.
core.discard_session(sid)
```

Die IDs oben illustrieren eine einmalige Ausführung. Pro neuer Aktion in Streamlit eine eindeutige `request_id` vergeben. Wiederholter Versand derselben Aktion verwendet ursprüngliche ID, Version und Nutzdaten. Nach erfolgreicher Verarbeitung entsteht so kein zweiter Dialogzug. Bei Versionskonflikt liefert `SessionError.current` die aktuelle Ansicht. `SessionError.to_dict()` liefert `code`, `message` und `retryable`. Für Feedback-Retry nach einem Fehler aktuelle Ansichtsrevision und neue ID verwenden, während der Snapshot gleich bleibt. Erneuter Abruf eines fertigen Berichts zeigt das vorhandene Ergebnis.

B hat eine synthetische Rubrik mit versioniertem Wissenspaket umgesetzt. Das geplante fachliche Ziel umfasst fallbezogene Bewertungsprofile mit Empathie, aktivem Zuhören, Bedarfsermittlung, Struktur, fachlicher Korrektheit und Verständlichkeit, Lösungsorientierung sowie situationsgerechtem Tempo und Priorisieren. Im Textdialog sind akustisches Tempo, Stimme und hörbare Pausen unbeobachtbar. Die bisherige Stufenskala („Gezeigt“, „Teilweise gezeigt“, „Übungsbedarf“, „Keine Gelegenheit“) und die später vorgeschlagenen numerischen Scores 0–3 bzw. Gewichte sind vor einer Änderung gemeinsam abzugleichen. Kritische Befunde wie unbelegte Leistungszusagen sollen separat mit Beleg und Unsicherheit erscheinen. Diese Erweiterung und die zwei fallbezogenen Rubriken sind im Bericht unbestätigt. Für die Allianz-Validierung Wissensquelle, Rubrik und Fixtures gemeinsam aktualisieren.

Der anonyme Produktmodus beschreibt die Anwendung ohne Login, Lernprofilzugriff und dauerhafte Gesprächsspeicherung. Der Sitzungszustand bleibt für den Review nach Gesprächsende flüchtig verfügbar. „Neue Übung“ verwirft ihn. A nennt 30 Minuten als konfigurierbaren Vorschlagswert (`idle_seconds`), mit Ablaufprüfung beim Zugriff und Bereinigung beim nächsten Start bzw. über `cleanup_expired()`. Die tatsächliche Bereinigung verlassener Streamlit-Sitzungen ist separat zu prüfen. Bei LTM später nur verdichtete Lerninformationen mit Einwilligung speichern, getrennt vom aktuellen Verlauf, und Löschen ermöglichen. Die Verarbeitung durch den externen Modellanbieter ist gesondert zu prüfen. Für Test und Demo synthetische Daten verwenden.

## 5. Dateien und Wiederanlauf

| Beitrag | Dateien bzw. Einstieg |
|---|---|
| A · Vertrag, Kern und Test | `contract_v03.py`, `customer_v03.py`, `scenarios_v03.py`, `orchestrator_v03.py`, `demo_v03.py`, `test_v03.py`, `beispiele/v03/*.json`. `training.py` enthält laut A eine Anpassung des vorhandenen Modelladapters für Timeout und Fehlerbehandlung. |
| B · Bewertung und Oberfläche | `evaluation_v03.py`, `wissen/synthetisch_v03.json`, `fixture_v03.py`, `beispiele/person_b_v03/*.json`, `streamlit_app.py`, `requirements-streamlit.txt`, `test_person_b_v03.py`. `load_knowledge(path)` wechselt die Quelle bei gleichem Aufbau. |
| Früherer FastAPI-Prototyp | `app.py`, `index.html`, `training.py`, `test_training.py`, `requirements.txt`, `README.md`. `app.py` verwendet laut A weiterhin den älteren Vertrag. Die damalige ZIP ist der Ausgangsstand des Prototyps. |
| Git-Übergabe | Repositoryname aus dem Teamkontext `ISE_UseCase_3`, früher genannter A-Branch `person-a/backend-v03`. Aktuelle Remote-URL, Branches und Commit-IDs im tatsächlichen Checkout prüfen. B-Branch und gemeinsamer Integrations-Commit sind hier unbestätigt. |

In einem Checkout zunächst `git status --short --branch`, `git remote -v`, `git branch -a` und `git log -8 --oneline --decorate` prüfen. Die Karten/Dateien aus beiden Beiträgen suchen. Bei abweichendem Stand die Änderungen über denselben gemeinsamen Git-Basispunkt zusammenführen, bei Bedarf auf einem eigenen Integrationsbranch. Lokale uncommittete Änderungen und Tests beider Seiten beim Zusammenführen berücksichtigen. Vor einem tatsächlichen Push Zielremote und Zielbranch prüfen.

**Startbefehle im Projektordner** (Python 3.10+, laut B mit Python 3.12 und Streamlit 1.67 getestet). In PowerShell kann für `python` auch `..venvScriptspython.exe` verwendet werden.

```powershell
python demo_v03.py
python demo_v03.py --scenario missing_followup
python -m pip install -r requirements-streamlit.txt
python -m streamlit run streamlit_app.py --browser.gatherUsageStats false
python -m unittest discover -q
```

Der Streamlit-Server zeigt die lokale URL an (Standardport 8501). Im lokalen Testmodus „Übung starten“, die Beispielantworten übernehmen und absenden. Bei Petra werden im regulären Verlauf drei Runden bestätigt, danach „Feedback ansehen“. Testdaten sind synthetisch. Die Testansicht spielt einen festen Verlauf ohne externe Modellanfragen ab.

### Modellzugang und Testmodus

`python demo_v03.py --live` nutzt As direkten Blablador-Zugang bei gesetztem `BLABLADOR_API_KEY`. `BLABLADOR_MODEL` ist optional, berichteter Standard `alias-fast`. Bs Streamlit-Option „Gesprächskern“ verwendet laut Übergabe `ExampleCustomerModel` für Kundentext und Blablador erst beim Feedbackabruf. Für den kombinierten Live-Test den tatsächlichen Live-Kundenadapter **und** Live-Bewertungsadapter an `build_core(customer_model, evaluation_model)` übergeben und in der Demo klar kennzeichnen. Zugangsdaten als Umgebungsvariablen im Backend halten. Der Modellzugang und die aktuelle Wahloberfläche sind im Checkout zu verifizieren.

## 6. Referenzfälle und bisher berichtete Tests

| Fall / Test | Erwartung bzw. bisheriger Nachweis |
|---|---|
| Petra · `payout_missing` | „Mein Geld ist noch nicht da“. Drei Wochen Wartezeit, Auszahlungstermin offen. Das unterschriebene Formular zur Bankverbindung fehlt und erscheint nach einer passenden Rückfrage. Ein zulässiger nächster Schritt ist „Ich sende Ihnen das Formular zu und melde mich morgen bis 12 Uhr mit einem Zwischenstand.“ A berichtet `agreement`, drei Runden und sieben Nachrichten. Die Beispielaussage beschreibt eine synthetische Übung. |
| Samir · `missing_followup` | Eigenständiger Fall zur fehlenden Rückmeldung. Laut A `agreement` nach zwei Runden, Snapshot-Version 2 und fünf Nachrichten. |
| Drei Fixtures zu Petra | Regulär: Snapshot-Version 3, `regular-m006` belegt nächsten Schritt. Emotional: Version 4 und manueller Abschluss, `emotional-m006` belegt Übungsbedarf. Unklar: Version 3 und manueller Abschluss, `unclear-m002` und `unclear-m004` belegen Klärung. Für den nächsten Schritt gilt im unklaren Referenzverlauf „Keine Gelegenheit“. |
| Tests bei A | `python -m unittest -v test_v03.FixturesTests`, `python -m unittest -v test_v03.TextFlowTests.test_live_adapter_sends_only_customer_context`, `python -m unittest -v test_v03.FeedbackLifecycleTests`. Bericht nennt 61 grüne Bestandstests vor der Änderung, einen nachgebildeten HTTP-Aufruf mit 30 Sekunden Timeout sowie erfolgreiche lokale Demos und Feedback-Lebenszyklustests. |
| Tests bei B | `python -m unittest test_person_b_v03.EvaluationTests -v`, `python -m unittest test_person_b_v03 -v`. Bericht nennt sechs gezielte Tests inklusive dreier Streamlit AppTests, 53 Tests per Discovery im eigenen Stand und einen Chromium-Test bei 430 px mit sichtbarem Originalbeleg und „Neue Übung“. |
| Gemeinsamer Nachweis | Die Testzahlen stammen aus unterschiedlichen Ständen. Erst ein Lauf im selben Checkout liefert die gemeinsame Testzahl und den Integrationsnachweis. |

## 7. Gemeinsame Abnahme und Reihenfolge

| Reihenfolge | Ausführung | Bestanden, wenn |
|---|---|---|
| 1 · Checkout und Regression | A- und B-Module, Wissen, Testdaten und Tests im gemeinsamen Stand prüfen. Test-Suite laufen lassen. Schnittstellenkonflikte anhand des vereinbarten Vertrags lösen. | Beide Module sind importierbar. Startbefehle und bestandene Tests sind mit Branch und Commit dokumentiert. |
| 2 · Anonymer Browser-Durchlauf | Streamlit mit As tatsächlichem Orchestrator starten. Zuerst mit lokalen Modellantworten testen, sofern die Oberfläche das anbietet oder der Integrationstest die Adapter injiziert. Eine neue eigene Antwort schreiben, den Fall beenden und Feedback anfordern. | Die UI zeigt den bestätigten Gesprächsverlauf, nach Abschluss zunächst keinen Bericht und nach Klick eine Auswertung mit einem Originalzitat aus genau diesem Gespräch. Schwierigkeit bleibt separat ausgewiesen. Keine dauerhafte Speicherung durch die Anwendung. |
| 3 · Fehler und Sitzung | Abbruch, leeres Gespräch, Kundenmodellfehler, Bewertungsfehler und Retry, wiederholt gesendete Aktion, alte Revision, „Neue Übung“, zwei getrennte Sitzungen und Ablauf einer verlassenen Sitzung prüfen. | Aus einer fehlgeschlagenen Kundenrunde entsteht kein bestätigter Zustandswechsel. Bewertungs-Retry behält dieselbe Snapshot-Version. Abbruch und Abschluss ohne Servicebeitrag geben keinen Bewertungs-Snapshot. Verwerfen, Isolation und tatsächliche Bereinigung funktionieren nach den vereinbarten Regeln. |
| 4 · Blablador-Live-Abnahme | Beide Modellrollen im selben Browser-Durchlauf mit synthetischem Inhalt prüfen. Paraphrasen, Falltreue, freigegebene Hinweise, Bewertungsbelege und Antwortzeiten pro Runde bzw. für Feedback protokollieren. | Kundenantwort und Bewertung stammen aus den vorgesehenen Live-Adaptern. Kein vorzeitiger Fallhinweis. Belege passen zum Eingabetext. Antwortzeiten sind messbar. Ein lokaler Testweg steht als Demo-Fallback zur Verfügung. |
| 5 · Zweiter Fall und Figma | Beide ausgewählten Szenarien im integrierten Ablauf testen. Je Demo-Fall Referenztranskripte mit erwarteten Bewertungen vorbereiten. Falltitel, Startoptionen, Zustände, Ende, Abbruch und Feedback mit Figma abgleichen. | Zwei fachlich unterscheidbare Fälle sind vorführbar. Figma und Streamlit zeigen denselben Ablauf. |

A beschreibt eng gefasste Regeln zur Erkennung von Nachfragen, Stimmung und zulässigen Schritten. Gute freie Umschreibungen können daher im aktuellen Modellablauf durchfallen. Im Live-Test bewusst mit alternativen Formulierungen prüfen und beobachtete Abweichungen den betroffenen Fallregeln zuordnen. Für Tests jeweils **geplant**, **ausgeführt** und **bestanden** sowie verwendetes Modell bzw. Testadapter angeben.

## 8. Morphologische Box · Zuordnung für die Projektdokumentation

Arbeitszuordnung für den v0.3-Kern. Bei Abweichungen im tatsächlichen Code die Auswahl mit den Kursunterlagen abgleichen.

| Ebene | Dimension | Zu dokumentierende Ausprägung und Begründung |
|---|---|---|
| Teilprozess | Process specification | Imperativ. Start, Runde, Abschluss und optionaler Bewertungsabruf folgen definierten Übergängen. |
| Teilprozess | Execution constraints | Strikt für Schema, Zustand und Freigaberegeln. Strikt und weich kombiniert in Agentenaufgaben mit Pflichtformat und sprachlichem Spielraum. |
| Teilprozess | Participating agents | Fest zugeordnet. Kundendialog nutzt den Kunden-Agenten, Einzelgesprächsfeedback den Bewertungs-Agenten. |
| Agent | Role | Spezialisten mit Rollenprompts für Kundensimulation und Gesprächsbewertung. |
| Agent | Tools | Im Kern keine autonomen Tool-Aufrufe vorgesehen. Anwendung bzw. Adapter verantworten Modellzugriff und Datenvalidierung. |
| Agent | Additional knowledge base | Versionierte Fallfakten bzw. Bewertungsrubrik und Fallreferenz aus der austauschbaren Wissenskomponente. Synthetische Daten im Vorbereitungsstand. |
| Agent | Memory | Vom Orchestrator bereitgestellter kurzfristiger Kontext. Bewertungs-Agent erhält den Abschluss-Snapshot. Anwendungsseitiges LTM ist eine freiwillige Erweiterung. |
| Agent | System insights | Rollenbezogene Sicht. Kunden-Agent erhält freigegebenen Fallkontext und Verlauf. Bewertungs-Agent erhält Snapshot, Rubrik und Fallreferenz. |
| Agentengruppe | Responsibility distribution | Vorab zugewiesene Zuständigkeiten für Kundenrolle und Bewertung. |
| Agentengruppe | Rights distribution | Vorab zugewiesene Rechte. Anwendung kontrolliert Abschluss, Freigaben, Agentenaufrufe und Speicherung. |
| Agentengruppe | Interaction structure | Deterministische Übergaben über den zentralen Orchestrator. |

## 9. Hackathon und Weiterarbeit in einem neuen Chat

- **Tag 1 · 02.12.** Freigegebene Allianz-Unterlagen sichten, Fallauswahl und vorläufige Rubrik abgleichen. Mindestens einen anonymen End-to-End-Ablauf mit Feedback nachweisen. Bereits bestandene Nachweise aus dem Checkout übernehmen.
- **Tag 2 · 03.12.** Zwei fachlich unterscheidbare Fälle mit belegtem Feedback prüfen. Fehlerpfade, Fallkonsistenz und Bedienung absichern. Erweiterungen anhand von Stabilität und Restaufwand auswählen.
- **Tag 3 · 04.12.** Demo-Funktionsumfang festlegen, gemeinsamen Durchlauf proben, Text-Fallback festlegen und Pitch mit Rollenfolie vorbereiten.

Dieses Dokument zusammen mit dem aktuellen Arbeitsordner bzw. Branch und den Kursunterlagen bereitstellen. Falls die Integration bereits weiter ist, zusätzlich den letzten gemeinsamen Test und offene Fehler nennen. Der nächste kleine Auftrag ergibt sich aus dem tatsächlich belegten Zustand.

```text
Arbeite auf Basis des ISE-Übergabeprotokolls und des aktuellen Repo-Stands weiter.
Prüfe README, Git-Branch, letzte Änderungen, beide Beiträge, Datenvertrag und Tests
zuerst lesend. Gleiche den Stand mit dem Masterprompt vom 25.11.2026 ab. Zeige,
welche Ergebnisse du anhand des Checkouts belegen kannst. Prüfe insbesondere,
ob Streamlit, der tatsächliche Orchestrator und der Bewertungs-Agent bereits
einen gemeinsamen Durchlauf haben. Frage gezielt nach fehlendem Branch,
letztem Live-Test, freigegebenen Allianz-Unterlagen oder meinem nächsten Auftrag,
soweit sich das aus den Dateien nicht beantworten lässt.

Sobald ich eine konkrete Umsetzung beauftrage, bearbeite den kleinsten nötigen
Schritt im vereinbarten Verantwortungsbereich. Verwende denselben Datenvertrag
und dieselben Testdaten wie der andere Beitrag. Berichte am Ende über Änderungen,
Startbefehl, ausgeführte Tests und verbleibende Prüfpunkte.
```
