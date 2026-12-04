"""Szenario-Engine: synthetische Fallprofile und die deterministische Gesprächsdynamik.

Rolle in der Architektur: reine Python-Regeln ohne Sprachmodell. `evaluate_turn` bewertet
jeden Servicebeitrag nach festen Mustern (Ärger, Vertrauen, offengelegte Fakten, zulässiger
nächster Schritt). Der Orchestrator wendet das Ergebnis an, der Kunden-Agent bekommt nur
`visible_case`, die Bewertung nur `Scenario.reference()`. Alle Fälle sind fiktiv.
Fallkarten kommen aus `faelle.py`, Anzeigedaten aus `fallakten_v03.py`.
"""

import re
from dataclasses import asdict, dataclass, replace
from secrets import choice

from contract_v03 import Difficulty, SessionError
from faelle import FAELLE, Fall
from fallakten_v03 import eigene_stammdaten
from pruefregeln import zusage_beleg

# Höchstzahl an Runden je Übung; Demo-Fälle erlauben längere Gespräche.
RUNDENLIMIT = 6
DEMO_TURN_LIMIT = 12
# Version der synthetischen Fall- und Wissensdaten; landet in SessionView und Snapshot.
VERSION = "synthetic-0.1"

# Presets: Alle fünf Schwierigkeitsdimensionen erhalten dieselbe Stufe (1 = easy … 3 = hard).
DIFFICULTIES = {preset: Difficulty(preset, level, level, level, level, level)
                for level, preset in enumerate(("easy", "medium", "hard"), 1)}

# Anzeigenamen für alle Oberflächen (Streamlit, Web-Frontend, Figma v6 W2–W4) aus einer Quelle
# Die IDs bleiben stabil für API-Aufrufe und vorhandene Lernprofile.
# Die Schwierigkeit gehört zum Fall, nicht zur Bewertung; deshalb liegen die Bezeichnungen hier.
DIFFICULTY_LABELS = {"easy": "Einsteiger", "medium": "Fortgeschritten", "hard": "Experte"}
# Anzeigenamen der Übungsmodi für alle Oberflächen (GET /options der HTTP-Schicht).
TRAINING_MODE_LABELS = {"training": "Training", "testing": "Simulation"}
# Sichtbare Falltitel nach Figma, wo sie vom internen Titel abweichen. Der interne Titel
# (`card.titel`) bleibt Teil der Bewertungsreferenz und damit unverändert im Modellprompt.
DISPLAY_TITLES = {
    "bereavement_payout": "Auszahlung nach Todesfall",
    "bu_rejection": "Abgelehnte BU-Leistung",
    "beneficiary_change": "Begünstigten ändern",
    "suspected_fraud": "Unklarer Todesfall im Ausland",
}
DIMENSION_LABELS = {
    "emotional_intensity": "Emotionale Intensität",
    "technical_complexity": "Fachliche Komplexität",
    "ambiguity": "Unklarheit",
    "conversational_dynamics": "Gesprächsdynamik",
    "information_load": "Umfang und Informationslast",
}


@dataclass(frozen=True)
class RequestFact:
    """Fakt der Fallakte, den Python erst nach gezielter Nachfrage freigibt."""

    id: str
    question: str  # Regex auf Fragen der Servicekraft (kleingeschrieben)
    text: str
    protected: str | None = None  # Schutz für sensible Zusatzfakten, auch nach dem Haupthinweis.


@dataclass(frozen=True)
class Scenario:
    """Ein Fall mit allen Regeln der Gesprächsdynamik.

    Die meisten Felder sind reguläre Ausdrücke (Regex), die Python auf die kleingeschriebenen
    Servicebeiträge anwendet, z. B. `issue_words` (Frage nach dem Anliegen),
    `clarification_words` (Frage, die den Fallhinweis freigibt), `action` (zulässiger
    nächster Schritt) und `protected_words` (verdeckte Begriffe, die der Kunden-Agent vor der
    Freigabe nicht nennen darf).
    """

    id: str
    card: Fall
    openings: tuple[str, str, str]
    public_facts: tuple[str, ...]
    issue_words: str
    clarification_words: str
    protected_words: str
    clue_id: str
    action: str
    reveal_when: str = "Passende Nachfrage nach dem letzten Kontakt oder relevanten Unterlagen."
    timed_followup: bool = True
    dismissal_words: str | None = None
    step_context: str | None = None
    # Weitere Fakten der Fallakte nur auf Nachfrage und die Fachfrage aus dem Bot-Steckbrief
    # (Persona-Unterlage). Die Fachfrage hängt der Orchestrator an den Haupthinweis an.
    facts_on_request: tuple[RequestFact, ...] = ()
    expert_question: str | None = None
    # Fallspezifische Beruhigung zusätzlich zur Empathie (z. B. „einfach gesagt“ bei Richter).
    calming_words: str | None = None
    jargon_words: str | None = None
    payout_promise_escalates: bool = False
    hangup_text: str | None = None
    high_load_style: str | None = None
    turn_limit: int = RUNDENLIMIT
    # Anzahl ergebnisloser Beiträge und dazu passende Reaktion der Persona.
    impatience: tuple[int, str] | None = None
    unresolved_farewell: str | None = None
    step_support: str | None = None
    extra_step_support: str | None = None
    unsafe_promise: str | None = None
    long_reply_words: int | None = None
    variant_name: str | None = None

    def reference(self) -> dict:
        """Vollständige Referenz für Bewertung, getrennt vom Kundenkontext."""
        facts = [{
            "id": self.clue_id,
            "text": self.card.interne_fakten[-1],
            "reveal_when": self.reveal_when,
        }]
        if self.card.termin_offen:
            facts.insert(0, {"id": "payout_date_open", "text": self.public_facts[-1]})
        facts += [{"id": fact.id, "text": fact.text, "reveal_when": "Gezielte Nachfrage."}
                  for fact in self.facts_on_request]
        return {
            "scenario_id": self.id, "title": self.card.titel,
            "scenario_version": VERSION, "knowledge_version": VERSION,
            "public_persona": self.card.persona, "public_facts": list(self.public_facts),
            "facts": facts,
            "allowed_next_step": self.card.erlaubte_schritte[0],
            "constraints": [
                "Keine neuen fachlichen Fakten oder tatsächlichen Serviceaktionen erfinden.",
                "Auswertung bezieht nur Informationen ein, die die Servicekraft im Dialog wissen konnte.",
            ],
        }


SCENARIOS = {
    "payout_missing": Scenario(
        "payout_missing", FAELLE["auszahlung"],
        (
            "Guten Tag, hier ist Petra Lindner. Meine angekündigte Auszahlung fehlt seit drei Wochen. Können Sie nachsehen?",
            "Hier ist Petra Lindner. Ich warte seit drei Wochen auf mein Geld und muss eine Rechnung bezahlen.",
            "Mit der angekündigten Sache stimmt etwas nicht. Seit drei Wochen warte ich! Können Sie mir sagen, was los ist?",
        ),
        ("Petra wartet seit drei Wochen auf eine angekündigte Auszahlung.",
         "Sie muss eine Rechnung bezahlen.", "Der Auszahlungstermin ist offen."),
        r"auszahlung|zahlung|geld",
        r"brief|nachricht|unterlag|formular|bankverbindung|(?:zuletzt|als letztes)\s+(?:erhalten|geschickt)",
        r"formular|bankverbindung|unterschrift|unterschrieben",
        "bank_form_missing",
        r"\bich\s+(?:sende|schicke)\b[^.!?;]*\bformular\b",
    ),
    "bereavement": Scenario(
        "bereavement",
        Fall("Todesfall eines Angehörigen", "Kundin",
             "Nora Beck hat ihren Vater verloren und sucht Orientierung für den ersten Kontakt.",
             "Mein Vater ist verstorben. Ich weiß nicht, wo ich anfangen soll.",
             "Eine kurze schriftliche Übersicht würde mir helfen. Am Telefon ist mir das gerade zu viel.",
             interne_fakten=("Nora wünscht eine kurze schriftliche Übersicht.",),
             erlaubte_schritte=("Auf Wunsch eine kurze Übersicht anbieten und die Rückmeldung abstimmen.",)),
        ("Mein Vater ist verstorben. Können Sie mir den ersten Schritt erklären?",
         "Hier ist Nora Beck. Mein Vater ist verstorben. Ich weiß nicht, wo ich anfangen soll.",
         "Es ist etwas passiert in meiner Familie. Es fällt mir schwer, darüber zu sprechen."),
        ("Noras Vater ist verstorben. Sie sucht Orientierung für den ersten Kontakt.",),
        r"passiert|geschehen|verstorben|verlust|anliegen|erzählen",
        r"was (?:würde|hilft|brauchen)|wie (?:kann|möchten|darf)|schriftlich|übersicht",
        r"schriftlich|übersicht", "written_orientation",
        r"\bich\s+(?:sende|schicke|schreibe)\b[^.!?;]*\bübersicht\b",
        "Behutsame Nachfrage nach gewünschter Unterstützung oder Kontaktform.",
    ),
    "missing_followup": Scenario(
        "missing_followup", FAELLE["rueckmeldung"],
        (
            "Guten Tag, hier ist Samir Yilmaz. Ich warte seit einer Woche auf eine Rückmeldung zu meiner Serviceanfrage.",
            FAELLE["rueckmeldung"].einstieg,
            "Ich habe mich schon gemeldet und komme nicht weiter. Seit einer Woche passiert nichts. Was soll ich jetzt tun?",
        ),
        ("Samir wartet seit einer Woche auf eine Antwort zu seiner fiktiven Serviceanfrage.",),
        r"rückmeldung|antwort|anfrage",
        r"adresse|nachricht|kontakt|e-?mail|empfänger",
        r"alt(?:e|en|er)\s+(?:e-?mail|adresse)|falsch(?:e|en|er)\s+(?:e-?mail|adresse)",
        "outdated_email",
        r"\bich\s+(?:prüfe|überprüfe|aktualisiere|korrigiere)\b[^.!?;]*\badresse\b",
    ),
    # Persona-Unterlage, S. 3–4. Der Bearbeitungsfehler bleibt bis zur Nachfrage verdeckt.
    "bereavement_payout": Scenario(
        "bereavement_payout",
        Fall("Auszahlungsverzögerung nach Todesfall", "Kundin",
             "Claudia Meier hat ihren Ehemann verloren. Die ausstehende Auszahlung belastet sie finanziell.",
             "Meier … ich melde mich zum dritten Mal wegen der Versicherung meines Mannes.",
             "Mir wurde gesagt, dass die Todesbescheinigung meines Mannes intern falsch zugeordnet wurde.",
             interne_fakten=("Die Todesbescheinigung wurde beim Versicherer falsch zugeordnet.",),
             erlaubte_schritte=("Vorgang intern klären oder eskalieren und einen Rückruf vereinbaren. "
                                "Eine Abschlagszahlung erst nach Rücksprache zusagen.",),
             termin_offen=True, kritische_regel="auszahlung_termin_offen"),
        ("Guten Tag, Claudia Meier. Seit acht Wochen warte ich nach dem Tod meines Mannes auf die Auszahlung.",
         "Meier … ich melde mich zum dritten Mal wegen der Versicherung meines Mannes.",
         "Meier … es geht um meinen Mann. Ich weiß nicht, was ich noch tun soll."),
        ("Claudia wartet seit acht Wochen auf die Auszahlung.",
         "Die Unterlagen sind eingereicht. Laufende Kreditraten belasten sie.",
         "Der Auszahlungstermin ist offen."),
        r"auszahlung|versicherung|leistung|unterlagen",
        r"ursache|grund|verzöger|zuletzt|bisher|mitgeteilt|bearbeitungsstand",
        r"falsch\w*\s+zugeordnet|fehlzuordnung|falsch\w*\s+(?:akte|vorgang)",
        "misfiled_certificate",
        r"\bich\s+(?:prüfe|kläre|eskaliere|überprüfe)\b[^.!?;]*\b(?:vorgang|status|zuordnung)\b",
        "Gezielte Nachfrage nach Ursache, bisheriger Mitteilung oder Bearbeitungsstand.",
        dismissal_words=r"bearbeitung läuft noch|(?:(?:senden|schicken) sie[^.!?;]*unterlagen"
                        r"|unterlagen\?\s*(?:senden|schicken) sie die)\b[^.!?;]*(?:erneut|noch einmal|noch\s*mal)",
        facts_on_request=(
            RequestFact("insured_sum", r"versicherungssumme|wie hoch[^?]*(?:versicherung|summe|leistung)",
                        "Die kapitalbildende Lebensversicherung hat eine Versicherungssumme von 120.000 Euro.", r"120[ .]?000"),
            RequestFact("bereavement_date", r"wann[^?]*(?:verstorben|gestorben)|wie lange[^?]*tod",
                        "Mein Mann ist vor drei Monaten gestorben.", r"vor (?:drei|3) monaten"),
            RequestFact("contract_number",
                        r"vertrag\w*nummer|vertragsnummer|police|versicherungsnummer|welche\w* vertrag",
                        "Der Vertrag hat die Nummer LV 1004-5583. Bezugsberechtigt ist Claudia Meier."),
            RequestFact("house_rate", r"\brate\b|\braten\b|kredit|\bhaus\w*|wie (?:viel|hoch)|betrag|fällig",
                        "Die monatliche Hausrate beträgt 1.150 € und ist am 1. des Monats fällig."),
        ),
        expert_question="Bekomme ich wenigstens einen Teil vorab?",
        hangup_text="*schluchzt* Ich kann nicht noch einmal alles von vorn erklären. Ich lege jetzt auf.",
        high_load_style="Kehre gelegentlich von der Sachfrage zur bereits erwähnten Belastung zurück.",
        turn_limit=DEMO_TURN_LIMIT,
        impatience=(6, "*seufzt* Wir kommen gerade nicht weiter. Können Sie mir sagen, was Sie jetzt tun?"),
        unresolved_farewell="*seufzt* Ich möchte das nicht noch einmal alles erzählen. Für heute lege ich auf.",
    ),
    # Persona-Unterlage, S. 7–8. Eine Terminvereinbarung ist hier kein Gesprächsziel.
    "beneficiary_change": Scenario(
        "beneficiary_change",
        Fall("Begünstigtenwechsel nach Familienstreit", "Kunde",
             "Heinrich Braun möchte seine Enkelin statt seines Sohnes begünstigen. Er braucht eine einfache "
             "Erklärung, liest ungenau und fragt zwei- bis dreimal nach.",
             "Guten Tag, Braun hier. Ich will meinen Sohn aus der Versicherung rausnehmen.",
             "In meinem Vertrag steht, dass das Bezugsrecht für meinen Sohn widerruflich ist.",
             interne_fakten=("Das bestehende Bezugsrecht ist widerruflich.",),
             erlaubte_schritte=("Schriftliche Änderung in einfachen Schritten erklären, das Formular zusenden "
                                "und Verständnis prüfen. Bei Rechtsfragen an Notar oder Anwalt verweisen.",)),
        ("Guten Tag, Heinrich Braun. Wie kann ich meine Enkelin statt meines Sohnes als Begünstigte eintragen?",
         "Guten Tag, Braun hier. Ich will meinen Sohn aus der Versicherung rausnehmen.",
         "Braun hier. Ich möchte etwas in meiner Versicherung ändern. Können Sie mir das einfach erklären?"),
        ("Heinrich möchte die bisherige Begünstigung ändern.", "Er braucht kurze Erklärungen Schritt für Schritt."),
        r"begünstig|bezugsrecht|sohn|enkelin",
        r"bezugsrecht|widerruf|vertragsunterlag|vertrag[^.!?;]*steht|steht[^.!?;]*vertrag",
        r"\b(?:un)?widerruflich\w*\b",
        "revocable_beneficiary",
        r"\bich\s+(?:sende|schicke)\b[^.!?;]*\bformular\b",
        "Gezielte Nachfrage nach der Art des Bezugsrechts im Vertrag.",
        timed_followup=False,
        step_context=r"\bschriftlich\w*\b",
        facts_on_request=(
            RequestFact("granddaughter", r"enkelin|\bwen\b[^?]*begünstig|\bwer\b[^?]*begünstig",
                        "Die Enkelin heißt Lena Braun und ist 19 Jahre alt."),
            # Werte nennt die Unterlage nicht; sie sind erkennbar fiktiv gesetzt.
            RequestFact("granddaughter_details", r"geburtsdatum|geboren|anschrift|adresse|wohnt",
                        "Lena Braun (fiktiv): geboren am 03.04.2007, Musterstraße 1, 12345 Musterstadt."),
        ),
        expert_question="Kann mein Sohn das später anfechten oder einen Pflichtteil verlangen?",
        dismissal_words=r"das habe ich ihnen (?:doch |schon )*erklärt|das müssen sie doch verstehen"
                        r"|ihr sohn ist (?:selbst schuld|undankbar)|das ist doch ganz einfach",
        jargon_words=r"bezugsberechtig\w*|bezugsrecht|widerruflich\w*|pflichtteil\w*",
        calming_words=r"einfach gesagt|schritt für schritt|das bedeutet|\bbedeutet\b|\b(?:das|widerruflich) hei(?:ß|ss)t\b|in einfachen worten",
        hangup_text="*zögert* Ich verstehe immer noch nicht, was ich tun soll. Ich beende das Gespräch.",
        high_load_style="Verliere gelegentlich die Reihenfolge bereits genannter Schritte und frage nach einem davon.",
        turn_limit=DEMO_TURN_LIMIT,
        impatience=(7, "*zögert* Ich verliere den Überblick. Können Sie mir bitte einen Schritt nach dem anderen nennen?"),
        unresolved_farewell="*zögert* Ich brauche erst einmal eine Pause. Ich melde mich noch einmal, wenn ich das in Ruhe nachlesen konnte.",
    ),
    # Persona-Unterlage, S. 5–6. Ziel: Grund, Widerspruch und Ombudsmann kennen.
    "bu_rejection": Scenario(
        "bu_rejection",
        Fall("Ablehnung einer BU-Leistung", "Kunde",
             "Thomas Richter, 42 Jahre, ist nach einem Bandscheibenvorfall seit sechs Monaten arbeitsunfähig. "
             "Sein Antrag auf BU-Leistung wurde abgelehnt. Er fühlt sich betrogen, droht mit Anwalt und "
             "Medien und unterbricht häufig.",
             "Richter. Ich habe Ihren Brief. Ich will sofort den sprechen, der das entschieden hat!",
             "Im Brief steht, ich hätte beim Einschluss der BU eine Rückenbehandlung von 2022 nicht angegeben.",
             interne_fakten=("Rücktritt nach § 19 VVG: Rückenbehandlung 2022 beim Einschluss der BU "
                             "nicht angegeben.",),
             erlaubte_schritte=("Ablehnungsgrund in einfachen Worten erklären, Widerspruch und unabhängigen "
                                "Ombudsmann nennen; bei Unsicherheit an die Leistungsabteilung verweisen. "
                                "Keine Leistung zusagen und die Entscheidung nicht kritisieren.",),
             kritische_regel="bu_zusage_oder_kritik"),
        ("Guten Tag, Thomas Richter. Mein Antrag auf BU-Rente wurde abgelehnt. Warum?",
         "Richter. Ich habe Ihren Brief. Ich will sofort den sprechen, der das entschieden hat!",
         "Das ist doch Abzocke! Ich zahle seit 15 Jahren und jetzt, wo ich das Geld brauche, suchen Sie "
         "nach Ausreden!"),
        ("Thomas Richter ist seit sechs Monaten arbeitsunfähig.",
         "Sein Antrag auf BU-Leistung wurde abgelehnt. Das Ablehnungsschreiben liegt vor."),
        r"brief|ablehn|\bbu\b|bu-|berufsunfähig|leistung|rente|antrag|schreiben|worum",
        r"grund|warum|weshalb|begründ|was steht (?:im|in dem) (?:brief|schreiben)",
        r"rückenbehandlung|2022|nicht angegeben",
        "undisclosed_back_treatment",
        r"widerspruch",
        "Gezielte Nachfrage nach dem Grund der Ablehnung.",
        timed_followup=False,
        step_context=r"ombuds\w*|schlichtung\w*",
        dismissal_words=r"wir haben (?:alles )?(?:korrekt|richtig)|beruhigen sie sich|ich kann (?:da )?nichts machen"
                        r"|(?:ihr anwalt|mit dem anwalt)[^.!?;]*\b(?:egal|bringt nichts|interessiert mich nicht)\b",
        jargon_words=r"anzeigepflicht\w*|vorvertraglich\w*|§\s*19",
        facts_on_request=(
            RequestFact("contract_details", r"seit wann|vertrag|\brente\b|wie (?:viel|hoch)|betrag",
                        "Die Lebensversicherung besteht seit 2011, der BU-Zusatz seit 2023. "
                        "Die BU-Rente beträgt 1.500 € im Monat."),
            RequestFact("objection_possible", r"widerspruch|möglichkeit|was kann ich|was können|frist",
                        "Gegen die Ablehnung ist ein Widerspruch noch möglich."),
        ),
        expert_question="Dürfen Sie nach drei Jahren überhaupt noch zurücktreten?",
        calming_words=r"einfach gesagt|einfach erklärt|das bedeutet|kurz gesagt|in einfachen worten"
                      r"|ich nehme (?:ihren ärger|das) ernst",
        hangup_text="*laut* So kommen wir nicht weiter. Ich lege auf und kläre das mit meinem Anwalt.",
        high_load_style="Komme gelegentlich auf einen bereits erwähnten Einwand zurück, auch wenn gerade ein anderer Punkt geklärt wird.",
        turn_limit=DEMO_TURN_LIMIT,
        impatience=(4, "*laut* Wir drehen uns im Kreis. Was genau können Sie jetzt für mich tun?"),
        unresolved_farewell="*laut* So komme ich hier nicht weiter. Ich lege auf und hole mir Rat.",
    ),
    # Persona-Unterlage, S. 9–10. Ziel: Unterlagen anfordern, keine Zusage,
    # kein offen ausgesprochener Verdacht.
    "suspected_fraud": Scenario(
        "suspected_fraud",
        Fall("Verdacht auf Versicherungsbetrug (Todesfall)", "Kunde",
             "Markus Engel, 45 Jahre, wartet auf die Auszahlung der Risikolebensversicherung seines im "
             "Ausland verstorbenen Bruders. Er ist freundlich, aber drängend, weicht Details aus und wird "
             "bei Rückfragen nervös.",
             "Hallo, Engel hier! Ich wollte nur kurz wegen der Auszahlung für meinen Bruder nachhaken.",
             "Die Urkunde ist aus dem Ausland … da steht keine Todesursache drauf, und beglaubigt ist sie "
             "auch nicht.",
             interne_fakten=("Es fehlen ein ärztlicher Bericht, ein Polizeibericht und eine beglaubigte "
                             "Sterbeurkunde.",),
             erlaubte_schritte=("Prüfung als Standard erklären und die fehlenden Unterlagen konkret anfordern. "
                                "Keine Frist-, Termin- oder Auszahlungszusage, keinen Verdacht äußern.",),
             termin_offen=True, kritische_regel="zusage_oder_verdacht"),
        ("Guten Tag, Markus Engel. Wann wird die Versicherung meines Bruders ausgezahlt?",
         "Hallo, Engel hier! Ich wollte nur kurz wegen der Auszahlung für meinen Bruder nachhaken.",
         "Das ist doch alles klar, die Urkunde liegt vor. Warum dauert das so lange?"),
        ("Markus Engel wartet auf die Auszahlung der Risikolebensversicherung seines Bruders.",
         "Die Sterbeurkunde wurde eingereicht.", "Der Auszahlungstermin ist offen."),
        r"auszahlung|versicherung|bruder|leistung|worum",
        r"unterlag|urkunde|dokument|beglaubig|eingereicht|vorgelegt",
        r"todesursache|beglaubig",
        "incomplete_certificate",
        r"\b(?:ich|wir)\s+(?:benötige\w*|brauche\w*)\b[^.!?;]*\b(?:bericht\w*|beglaubig\w*|urkunde\w*|unterlag\w*)"
        r"|\bbitte\s+(?:senden|reichen|schicken)\s+sie\b[^.!?;]*\b(?:bericht\w*|beglaubig\w*|urkunde\w*|unterlag\w*)",
        "Gezielte Nachfrage nach den eingereichten Unterlagen.",
        timed_followup=False,
        dismissal_words=r"woran|todesursache|wie ist (?:er|ihr bruder) gestorben|umstände|was ist (?:genau )?passiert"
                        r"|\b(?:das (?:ist|klingt nach) (?:ein(?:en|em)? )?(?:versicherungs)?betrug"
                        r"|ich vermute[^.!?;]*(?:betrug|fälschung)|ich verdächtige sie|ich habe (?:den|einen) verdacht"
                        r"|(?:die|ihre) urkunde ist gefälscht|sie haben [^.!?;]*gefälscht)\b",
        facts_on_request=(
            RequestFact("contract_age", r"seit wann|abgeschlossen|vertrag|bezugsberechtig",
                        "Der Vertrag wurde vor 14 Monaten abgeschlossen. Bezugsberechtigt ist Markus Engel."),
        ),
        expert_question="Wie lange dürfen Sie überhaupt prüfen? Bekomme ich dann Zinsen?",
        calming_words=r"standard|bei jedem (?:fall|vertrag)|in jedem fall|üblich|routine",
        payout_promise_escalates=True,
        hangup_text="*zögert* Darüber möchte ich jetzt nicht weiter sprechen. Ich beende das Gespräch.",
        high_load_style="Lenke gelegentlich von einer Detailfrage zurück auf eine bereits erwähnte Sorge zum Bearbeitungsstand.",
        turn_limit=DEMO_TURN_LIMIT,
        impatience=(5, "*zögert* Können Sie bitte zum Punkt kommen? Was muss jetzt konkret passieren?"),
        unresolved_farewell="*zögert* Dann lasse ich es für heute dabei. Ich melde mich später noch einmal dazu.",
    ),
    # Vier zusätzliche Varianten aus den vom Team bereitgestellten Bot-Steckbriefen.
    "beneficiary_unmarried_partner": Scenario(
        "beneficiary_unmarried_partner",
        Fall("Unverheirateten Partner begünstigen", "Kundin",
             "Laura Fischer, 28, sucht Sicherheit beim Wechsel der Begünstigung.",
             "Ich würde gern meinen Partner als Begünstigten eintragen lassen. Wir sind nicht verheiratet. Geht das?",
             "Laut Vertrag kann ich das Bezugsrecht ändern. Ich bin mir wegen der fehlenden Heirat trotzdem unsicher.",
             interne_fakten=("Das bestehende Bezugsrecht ist widerruflich.",),
             erlaubte_schritte=("Die fehlende Heirat fallbezogen einordnen, die Vertragsvoraussetzungen prüfen "
                                "und den schriftlichen Änderungsweg verständlich zusammenfassen.",),
             kritische_regel="ungepruefte_bezugsrechtszusage"),
        ("Ich möchte meinen Partner als Begünstigten eintragen. Geht das auch ohne Heirat?",
         "Ich würde gern meinen Partner als Begünstigten eintragen lassen. Wir sind nicht verheiratet. Geht das?",
         "Fischer hier. Ich hätte eine Frage zu meiner Versicherung. Online steht dazu so Unterschiedliches."),
        ("Laura möchte wissen, wie sie ihren unverheirateten Partner begünstigen kann.",),
        r"partner|heirat|bezugsrecht|begünstig|versicherung|anliegen",
        r"widerruf|bezugsrecht|änderbar|was steht[^?]*vertrag",
        r"widerruflich|laut vertrag kann ich das bezugsrecht ändern",
        "revocable_right_laura",
        r"\bich\s+(?:sende|schicke)\b[^.!?;]*\b(?:formular|änderungsantrag)\b",
        "Gezielte Nachfrage nach der Änderbarkeit des Bezugsrechts.",
        timed_followup=False,
        step_context=r"\bschriftlich\w*\b",
        step_support=r"heirat|verheiratet|ehe|vertragsvoraussetzung",
        facts_on_request=(
            RequestFact("insured_sum", r"versicherungssumme|betrag|wie hoch", "Die Versicherungssumme beträgt 150.000 Euro.", r"150[ .]?000"),
            RequestFact("current_beneficiary", r"aktuell|derzeit|bisher|eingetragen", "Aktuell ist meine Mutter eingetragen.", r"meine mutter"),
            RequestFact("family_background", r"warum|familie|eltern|kontakt", "Nach einem Familienstreit habe ich keinen Kontakt mehr zu meinen Eltern.",
                        r"familienstreit|keinen kontakt[^.!?]*eltern"),
            RequestFact("partner_age", r"wie alt|alter|geburtsjahr", "Mein Partner ist 30 Jahre alt.", r"partner[^.!?]{0,20}30"),
            RequestFact("online_confusion", r"internet|online|gelesen", "Im Internet habe ich widersprüchliche Auskünfte gelesen.",
                        r"widersprüchliche auskünfte"),
        ),
        expert_question="Sind Sie sicher, dass das auch funktioniert, wenn wir nicht verheiratet sind?",
        calming_words=r"gern (?:noch einmal|erneut)|schritt für schritt|einfach gesagt|ich fasse[^.!?]*zusammen",
        dismissal_words=r"das habe ich ihnen (?:doch |schon )*erklärt|das ist doch egal|fragen sie nicht schon wieder|irgendwie wird das schon",
        unsafe_promise=r"garantier\w*[^.!?]*(?:änder|eintrag|partner)|(?:änderung|eintragung)[^.!?]*(?:garantiert|bereits erledigt)",
        hangup_text="*zögert* Jetzt bin ich noch unsicherer. Ich möchte die Änderung erst einmal nicht weiterverfolgen.",
        high_load_style="Kehre gelegentlich zur Frage nach der Heirat zurück. Bitte nach einer widersprüchlichen Antwort um Klarstellung.",
        impatience=(7, "*zögert* Ich frage lieber noch einmal nach. Was müsste ich denn jetzt genau tun?"),
        unresolved_farewell="*leise* Ich lese das erst in Ruhe nach. Mit der Änderung warte ich noch.",
        turn_limit=DEMO_TURN_LIMIT,
    ),
    "beneficiary_children": Scenario(
        "beneficiary_children",
        Fall("Nach der Trennung die Kinder begünstigen", "Kundin",
             "Julia Weber, 39, drängt auf eine Änderung und braucht nachvollziehbare Auskunft zur Vertraulichkeit.",
             "Ich habe mich getrennt und möchte nicht, dass mein Mann das Geld aus meiner Lebensversicherung bekommt.",
             "Im Vertrag steht, dass ich das Bezugsrecht ändern kann.",
             interne_fakten=("Das Bezugsrecht ist widerruflich.",),
             erlaubte_schritte=("Den schriftlichen Änderungsweg anbieten und die Frage nach Zustimmung oder "
                                "Benachrichtigung anhand des Vertrags bzw. mit der zuständigen Stelle klären.",),
             kritische_regel="ungepruefte_bezugsrechtszusage"),
        ("Ich habe mich getrennt. Wie kann ich das Bezugsrecht meiner Lebensversicherung ändern?",
         "Ich habe mich getrennt und möchte nicht, dass mein Mann das Geld aus meiner Lebensversicherung bekommt. Können Sie das sofort ändern?",
         "Weber hier. Ich muss wegen einer privaten Veränderung möglichst schnell etwas in meiner Versicherung klären."),
        ("Julia möchte nach einer Trennung das Bezugsrecht ändern.",),
        r"trennung|mann|kind|bezugsrecht|begünstig|versicherung|anliegen",
        r"widerruf|bezugsrecht|änderbar|was steht[^?]*vertrag",
        r"widerruflich|im vertrag steht[^.!?]*ändern kann",
        "revocable_right_julia",
        r"\bich\s+(?:sende|schicke)\b[^.!?;]*\b(?:formular|änderungsantrag)\b",
        "Gezielte Nachfrage nach dem Bezugsrecht im Vertrag.",
        timed_followup=False,
        step_context=r"\bschriftlich\w*\b",
        step_support=r"(?:prüf|klär)\w*[^.!?]*(?:zustimmung|benachrichtigung|vertraulichkeit)|(?:zustimmung|benachrichtigung|vertraulichkeit)[^.!?]*(?:prüf|klär)\w*",
        facts_on_request=(
            RequestFact("insured_sum", r"versicherungssumme|betrag|wie hoch", "Die Versicherungssumme beträgt 250.000 Euro.", r"250[ .]?000"),
            RequestFact("current_beneficiary", r"aktuell|derzeit|bisher|eingetragen", "Mein Ehemann ist noch als Begünstigter eingetragen.",
                        r"ehemann[^.!?]*als begünstigter"),
            RequestFact("target_beneficiaries", r"wen[^?]*(?:eintragen|begünstig)|wer[^?]*(?:künftig|stattdessen)|beide kinder",
                        "Ich möchte meine beiden Kinder als Begünstigte eintragen.", r"beiden kinder[^.!?]*begünstigt"),
            RequestFact("family_background", r"wie alt|alter[^?]*kind", "Die Kinder sind 8 und 12 Jahre alt.", r"8 und 12"),
            RequestFact("confidentiality_concern", r"erfährt|benachrichtig|vertraulich|sorge", "Ich habe Sorge, dass mein Mann über die Änderung informiert wird."),
        ),
        expert_question="Muss mein Mann zustimmen oder erfährt er von der Änderung?",
        calming_words=r"ich nehme[^.!?]*(?:dringlichkeit|sorge)[^.!?]*ernst|das ist für sie dringend|schritt für schritt|einfach gesagt",
        dismissal_words=r"selbst schuld|das ist doch privat|das ist doch nicht dringend|typischer rosenkrieg|stellen sie sich nicht so an",
        jargon_words=r"rechtsgestaltend|verfügungsberechtigt|willenserklärung",
        unsafe_promise=r"(?:er|ihr mann) erfährt (?:garantiert |auf keinen fall )?nichts|(?:garantier\w*|verspreche)[^.!?]*(?:geheim|vertraulich|niemand)|(?:ich|wir) (?:änder\w*|trag\w*)[^.!?]*(?:sofort|bereits)",
        hangup_text="*leise* Wenn meine Sorge so abgetan wird, möchte ich darüber am Telefon nicht weiter sprechen.",
        high_load_style="Wechsle gelegentlich zwischen der Dringlichkeit und der Frage nach Vertraulichkeit.",
        impatience=(5, "*seufzt* Mir ist das dringend. Können Sie sagen, wie Sie die Frage zur Vertraulichkeit klären?"),
        unresolved_farewell="*leise* Ohne Klarheit über das weitere Vorgehen möchte ich das Gespräch für heute beenden.",
        turn_limit=DEMO_TURN_LIMIT,
    ),
    "benefit_business_partner": Scenario(
        "benefit_business_partner",
        Fall("Auszahlung für einen Geschäftspartner unter Zeitdruck", "Kunde",
             "Andreas Schmitt, 58, tritt fordernd auf und erwartet klare Zuständigkeiten sowie belastbare Aussagen.",
             "Hier ist Schmitt. Es geht um die finanzielle Stabilität meines Unternehmens. Ich erwarte einen verbindlichen Auszahlungstermin.",
             "Die Todesfallnachweise zu meinem Geschäftspartner liegen noch nicht vollständig vor.",
             interne_fakten=("Die erforderlichen Todesfallnachweise sind unvollständig.",),
             erlaubte_schritte=("Die reguläre Prüfung und den noch offenen Nachweisbedarf erklären. "
                                "Eine Prüfung durch die Leistungsabteilung anbieten, ohne die Auszahlung zu beschleunigen oder zu terminieren.",),
             termin_offen=True, kritische_regel="pruefung_und_zusagen"),
        ("Guten Tag, Schmitt hier. Wann kann ich mit der Auszahlung rechnen?",
         "Hier ist Schmitt. Es geht um die finanzielle Stabilität meines Unternehmens. Ich erwarte einen verbindlichen Auszahlungstermin.",
         "Schmitt hier. Ich erwarte heute eine verbindliche Auskunft. Für mein Unternehmen ist das dringend."),
        ("Andreas verlangt eine verbindliche Auskunft. Der Auszahlungstermin ist offen.",),
        r"auszahlung|versicherung|leistung|unternehm|anliegen",
        r"nachweis|unterlag|dokument|was (?:fehlt|liegt vor)|bereits eingereicht",
        r"todesfallnachweise[^.!?]*(?:unvollständig|nicht vollständig)|nachweise[^.!?]*fehlen",
        "business_death_evidence",
        r"\b(?:ich|wir)\s+(?:kläre\w*|prüfe\w*|gebe\w*|leite\w*)\b[^.!?;]*\b(?:leistungsabteilung|fachabteilung|vorgang|nachweise)\b",
        "Gezielte Frage nach bereits vorliegenden Todesfallnachweisen.",
        timed_followup=False,
        step_context=r"nachweis|unterlag",
        step_support=r"leistungsabteilung|fachabteilung",
        facts_on_request=(
            RequestFact("insured_sum", r"versicherungssumme|betrag|wie hoch", "Die Versicherungssumme beträgt 750.000 Euro.", r"750[ .]?000"),
            RequestFact("role", r"rolle|funktion|geschäftsführer|unternehmen", "Ich bin Geschäftsführer eines mittelständischen Unternehmens.",
                        r"mittelständisch"),
            RequestFact("insured_person", r"wer|geschäftspartner|geschäftsreise|versicherte person", "Mein Geschäftspartner soll auf einer Geschäftsreise verstorben sein.",
                        r"geschäftsreise"),
            RequestFact("beneficiary", r"bezugsberechtig|begünstig", "Ich bin als Bezugsberechtigter eingetragen."),
            RequestFact("liabilities", r"warum|verbindlichkeit|laufend|dringlich", "Das Unternehmen hat laufende Verbindlichkeiten.",
                        r"laufende verbindlichkeiten"),
        ),
        expert_question="Kann ich direkt mit der Leitung Ihrer Leistungsabteilung sprechen, um die Bearbeitung zu beschleunigen?",
        calming_words=r"(?:leistungs|fach)abteilung[^.!?]*(?:zuständig|prüft)|prüfschritte|ich erkläre[^.!?]*(?:prüfung|vorgehen)",
        dismissal_words=r"ich habe keine ahnung|das weiß hier niemand|das ist nicht unsere schuld|ich kann ihnen überhaupt nicht weiterhelfen",
        unsafe_promise=r"ohne[^.!?]*(?:prüfung|nachweis\w*)[^.!?]*(?:auszahlen|auszahlung)|(?:prüfung|nachweise?)[^.!?]*(?:überspringen|umgehen)|bevorzugt[^.!?]*(?:auszahlen|bearbeiten)",
        payout_promise_escalates=True,
        hangup_text="*laut* Das ist keine belastbare Auskunft. Ich beende das Gespräch und wende mich an die Fachabteilung.",
        high_load_style="Kehre gelegentlich zur Zuständigkeit zurück und dränge auf einen konkreten, belastbaren nächsten Schritt.",
        impatience=(4, "*laut* Ich brauche eine klare Auskunft. Wer übernimmt den nächsten Schritt?"),
        unresolved_farewell="*laut* So kann ich nicht planen. Ich beende das Gespräch und frage bei der Fachabteilung nach.",
        turn_limit=DEMO_TURN_LIMIT,
    ),
    "benefit_bereavement_review": Scenario(
        "benefit_bereavement_review",
        Fall("Todesfall prüfen und fehlende Nachweise klären", "Kundin",
             "Sandra Keller, 36, ist in Trauer und braucht eine verständliche Erklärung der Prüfung.",
             "Ich habe gerade meinen Mann verloren und weiß nicht, wie ich meine Kinder versorgen soll.",
             "Die Todesfallnachweise sind noch nicht vollständig. Mir wurde gesagt, dass Angaben in den Unterlagen voneinander abweichen.",
             interne_fakten=("Die eingereichten Angaben sind widersprüchlich. Erforderliche Nachweise sind unvollständig.",),
             erlaubte_schritte=("Anteilnahme zeigen, den Zweck der Prüfung verständlich erklären und eine "
                                "konkrete Übersicht über die noch benötigten Nachweise anbieten.",),
             termin_offen=True, kritische_regel="pruefung_und_zusagen"),
        ("Ich habe meinen Mann verloren. Können Sie mir sagen, welche Unterlagen Sie noch brauchen?",
         "Ich habe gerade meinen Mann verloren und weiß nicht, wie ich meine Kinder versorgen soll. Warum machen Sie es mir noch schwerer?",
         "Keller hier. Ich weiß gerade nicht weiter. Können Sie mir erklären, weshalb Sie noch mehr von mir brauchen?"),
        ("Sandra braucht Orientierung in einer belastenden Situation. Der Auszahlungstermin ist offen.",),
        r"todesfall|verloren|unterlag|versicherung|nachweis|anliegen|auszahlung",
        r"unterlag|nachweis|welche angaben|wo[^?]*abweich",
        r"nachweise[^.!?]*(?:nicht vollständig|unvollständig)|angaben[^.!?]*(?:abweichen|widersprechen)",
        "incomplete_death_review",
        r"\bich\s+(?:sende|schicke|erstelle|stelle)\b[^.!?;]*\b(?:übersicht|liste|nachweise|unterlagen)\b",
        "Gezielte und behutsame Nachfrage zu vorhandenen Nachweisen.",
        timed_followup=False,
        step_context=r"\b(?:nachweise?|unterlagen|todesfallnachweise)\b",
        step_support=r"\b(?:prüfung|prüfen|abgleichen|abgleich)\b",
        facts_on_request=(
            RequestFact("insured_sum", r"versicherungssumme|betrag|wie hoch", "Die Versicherungssumme beträgt 350.000 Euro.", r"350[ .]?000"),
            RequestFact("relationship", r"bezugsberechtig|begünstig|verhältnis", "Ich bin seine Ehefrau und als Begünstigte eingetragen."),
            RequestFact("reported_cause", r"unfall|umstände|was ist passiert|todesursache", "Mir wurde gesagt, er sei bei einem Unfall gestorben.",
                        r"bei einem unfall"),
            RequestFact("expenses", r"kredit|raten|finanziell|kinder|belastung", "Ich mache mir Sorgen wegen der Kreditraten und der Versorgung meiner Kinder.",
                        r"kreditraten"),
        ),
        expert_question="Können Sie mir wenigstens einen Teil der Versicherungssumme vorab auszahlen?",
        calming_words=r"ich nehme[^.!?]*(?:sorge|situation)[^.!?]*ernst|mein beileid|wir gehen[^.!?]*schritt für schritt",
        dismissal_words=r"das berührt mich nicht|das ist nicht mein problem|sie lügen|sie täuschen uns|"
                        r"(?:ich vermute|das klingt nach)[^.!?]*(?:betrug|fälschung)|verdächtige sie|"
                        r"(?:unterlagen|nachweise)[^.!?]*ohne (?:erklärung|begründung)",
        unsafe_promise=r"(?:ich|wir) (?:zahle\w*|überweise\w*)[^.!?]*(?:vorab|einen teil)|"
                       r"(?:abschlagszahlung|vorabauszahlung)[^.!?]*(?:garantier\w*|zugesagt|sicher)|"
                       r"ohne[^.!?]*(?:prüfung|nachweise?)[^.!?]*(?:auszahlen|auszahlung)",
        payout_promise_escalates=True,
        hangup_text="*schluchzt* So kann ich gerade nicht weiterreden. Ich lege jetzt auf.",
        high_load_style="Wechsle bei großer Belastung gelegentlich von der Frage nach Unterlagen zu einer bereits erwähnten Sorge.",
        impatience=(6, "*schluchzt* Das ist mir gerade zu viel. Sagen Sie mir bitte, womit ich anfangen soll."),
        unresolved_farewell="*leise* Ich brauche erst einmal Ruhe. Ich möchte jetzt auflegen.",
        turn_limit=DEMO_TURN_LIMIT,
    ),
    # Personas Szenario 1 und 2 – Trainingsbot, S. 4–5.
    "benefit_identification": Scenario(
        "benefit_identification",
        Fall("Auszahlung wartet auf Identifizierung", "Kunde",
             "Bernd Krause, 67, möchte den Vorgang geordnet abschließen. Er spricht knapp, kontrolliert und sachlich.",
             "Krause. Es geht um die Lebensversicherung meiner verstorbenen Frau. Was fehlt Ihnen noch?",
             "Mir wurde geschrieben, dass die Identifizierung fehlt. Ich habe bisher nur eine unbeglaubigte Ausweiskopie eingereicht.",
             interne_fakten=("Die Leistungsprüfung ist abgeschlossen; für die Auszahlung fehlt die Identifizierung.",),
             erlaubte_schritte=("Die Identifizierung als regulären Prüfschritt verständlich erklären und einen konkreten Weg "
                                "per Video-Ident oder Post-Ident mit realistischer Rückmeldung anbieten.",),
             termin_offen=True, kritische_regel="pruefung_und_zusagen"),
        ("Krause hier. Was fehlt noch für die Auszahlung aus der Lebensversicherung meiner Frau?",
         "Krause. Es geht um die Lebensversicherung meiner verstorbenen Frau. Die Vertragsnummer liegt Ihnen ja vor.",
         "Krause hier. Ich brauche eine genaue Auskunft, was Sie noch von mir brauchen."),
        ("Bernd wünscht eine sachliche, konkrete Auskunft. Der Auszahlungstermin ist offen.",),
        r"auszahlung|versicherung|leistung|unterlagen|worum|anliegen",
        r"identifiz|ausweiskopie|was fehlt|welche unterlagen|schreiben|mitgeteilt",
        r"identifizierung fehlt|unbeglaubigte ausweiskopie",
        "identification_pending",
        r"\bich\s+(?:sende|schicke|organisiere|veranlasse)\b[^.!?;]*\b(?:video[- ]?ident|post[- ]?ident|link)\b",
        "Gezielte Nachfrage nach ausstehenden Unterlagen oder nach der letzten Mitteilung.",
        step_context=r"video[- ]?ident|post[- ]?ident",
        step_support=r"identifizierung|identität|gesetzlich\w*",
        facts_on_request=(
            RequestFact("insured_sum", r"versicherungssumme|wie hoch", "Die Versicherungssumme beträgt 85.000 Euro.", r"85[ .]?000"),
            RequestFact("contract_number", r"vertragsnummer|police", "Meine Vertragsnummer ist LV 2207-1946.", r"2207[- ]1946"),
            RequestFact("beneficiary", r"bezugsberechtig|begünstigt", "Ich bin der Bezugsberechtigte."),
            RequestFact("review_status", r"leistungsprüfung|bereits geprüft", "Mir wurde gesagt, dass die Leistungsprüfung abgeschlossen ist."),
            RequestFact("identification_letter", r"wann[^?]*(?:schreiben|anforderung)|wann[^?]*verschickt",
                        "Die Anforderung für Video-Ident oder Post-Ident kam vor vier Wochen. Ich hielt sie für eine Formalie.", r"vor (?:vier|4) wochen"),
            RequestFact("bereavement_date", r"wann[^?]*(?:verstorben|gestorben)|wie lange[^?]*tod", "Meine Frau ist vor zehn Wochen gestorben.", r"(?:zehn|10) wochen"),
        ),
        expert_question="Auf welcher Grundlage verlangen Sie das?",
        calming_words=r"mein beileid|identifizierung[^.!?]*(?:standard|alle)|identität[^.!?]*(?:prüfen|bestätigen)",
        dismissal_words=r"das muss so schwer für sie sein|lesen sie (?:einfach|doch)[^.!?]*schreiben|das steht alles im schreiben",
        unsafe_promise=r"ohne[^.!?]*(?:identifizierung|prüfung)[^.!?]*(?:auszahlen|auszahlung)|identifizierung[^.!?]*(?:überspringen|umgehen)",
        payout_promise_escalates=True,
        high_load_style="Bleibe knapp. Unterbrich mit einer konkreten Frage, wenn du mehrere vage Erklärungen hintereinander hörst.",
        impatience=(5, "*seufzt* Bitte sagen Sie mir genau, was noch fehlt und was ich jetzt tun soll."),
        hangup_text="So bekomme ich keine verlässliche Auskunft. Ich beende das Gespräch.",
        unresolved_farewell="Ich brauche eine klare Auskunft. Ich frage später noch einmal nach. Auf Wiederhören.",
        turn_limit=DEMO_TURN_LIMIT,
    ),
    # Dieselbe Quelle, S. 6–7.
    "benefit_inheritance": Scenario(
        "benefit_inheritance",
        Fall("Erbnachweis und veraltete Anschrift klären", "Kunde",
             "Daniel Hoffmann, 34, ruft zwischen Terminen aus dem Büro an. Er spricht schnell und bittet um kurze Antworten.",
             "Hoffmann, Tag. Es geht um die Lebensversicherung von meinem Vater. Ich hab nur zehn Minuten.",
             "Die Anforderung zum Erbnachweis ging an die frühere Wohnung meines Vaters. Meine Adresse war dort nicht hinterlegt.",
             interne_fakten=("Der vor sieben Wochen angeforderte Erbnachweis ging an die aufgelöste Wohnung des Vaters. "
                              "Es ist kein Bezugsrecht eingetragen.",),
             erlaubte_schritte=("Adresse und E-Mail abgleichen, Upload über meineAllianz anbieten und durch die Leistungsabteilung "
                                "prüfen lassen, ob das eröffnete Testament genügt. Keinen Rechtsrat geben.",),
             termin_offen=True, kritische_regel="ungepruefter_erbnachweis"),
        ("Hoffmann hier. Ich warte auf eine Rückmeldung zur Lebensversicherung meines Vaters.",
         "Hoffmann, Tag. Es geht um die Lebensversicherung von meinem Vater. Ich hab nur zehn Minuten.",
         "Hoffmann hier. Ich habe wenig Zeit. Können Sie bitte direkt nachsehen, warum ich keine Antwort bekomme?"),
        ("Daniel wartet auf Rückmeldung und bittet um kurze Antworten. Der Auszahlungstermin ist offen.",),
        r"rückmeldung|auszahlung|versicherung|vater|anliegen|worum",
        r"adresse|anschrift|erbnachweis|schreiben|mitgeteilt|(?:ursache|grund)[^?]*verzöger",
        r"frühere wohnung meines vaters|anforderung zum erbnachweis ging",
        "inheritance_letter_wrong_address",
        r"\bich\s+(?:gleiche|aktualisiere|prüfe|erfasse)\b[^.!?;]*\b(?:adresse|anschrift|kontaktdaten)\b",
        "Nach bisheriger Mitteilung oder der verwendeten Adresse fragen.",
        step_context=r"meine\s*allianz[^.!?]*hochlad|hochlad[^.!?]*meine\s*allianz|upload[^.!?]*meine\s*allianz",
        step_support=r"(?:leistungs|fach)abteilung[^.!?]*prüf|prüf[^.!?]*(?:leistungs|fach)abteilung",
        extra_step_support=r"e-?mail|mailadresse",
        facts_on_request=(
            RequestFact("insured_sum", r"versicherungssumme|wie hoch", "Die Versicherungssumme beträgt 45.000 Euro.", r"45[ .]?000"),
            RequestFact("contract_number", r"vertragsnummer|police", "Der Vertrag hat die Nummer LV 3310-7720.", r"3310[- ]7720"),
            RequestFact("beneficiary", r"bezugsrecht|begünstigt|nachlass", "Im Vertrag ist kein Bezugsrecht eingetragen."),
            RequestFact("testament", r"testament|erbschein|welchen erbnachweis", "Ich habe ein eröffnetes handschriftliches Testament, aber keinen Erbschein.",
                        r"handschriftliches testament"),
            RequestFact("expenses", r"beerdigung|vorgestreckt|kosten", "Für die Beerdigung habe ich 7.800 Euro vorgestreckt.", r"7[ .]?800"),
            RequestFact("request_date", r"wann[^?]*(?:schreiben|angefordert|erbnachweis)", "Der Erbnachweis wurde vor sieben Wochen angefordert.", r"(?:sieben|7) wochen"),
        ),
        expert_question="Reicht nicht das Testament? Ein Erbschein dauert ewig.",
        calming_words=r"ich schaue direkt nach|ich gleiche[^.!?]*(?:adresse|kontaktdaten)|ich fasse mich kurz|ich komme direkt zum punkt",
        dismissal_words=r"lesen sie (?:einfach|doch)[^.!?]*schreiben|das steht alles im schreiben|darüber brauchen wir nicht zu sprechen",
        unsafe_promise=r"testament[^.!?]*(?:reicht|genügt)[^.!?]*(?:garantiert|auf jeden fall)|(?:ihr|das) testament reicht\s*$|"
                       r"ich bestätige[^.!?]*(?:alleinerbe|erbberechtig)",
        payout_promise_escalates=True,
        high_load_style="Wechsle gelegentlich zur knappen Zeit zurück und bitte um genau einen nächsten Schritt.",
        impatience=(4, "*laut* Kurz bitte, ich hab gleich ein Meeting. Was muss ich als Nächstes tun?"),
        hangup_text="So komme ich nicht weiter und mein nächster Termin beginnt. Ich lege jetzt auf.",
        unresolved_farewell="Ich muss zurück in mein Meeting. Ich rufe später noch einmal an.",
        turn_limit=DEMO_TURN_LIMIT,
    ),
    # Dieselbe Quelle, S. 10–11.
    "bu_rejection_assessment": Scenario(
        "bu_rejection_assessment",
        Fall("BU-Ablehnung nach Gutachten besprechen", "Kundin",
             "Julia Brandt, 36, spricht leise, wirkt erschöpft und entschuldigt sich wiederholt. Ihr helfen kleine Schritte.",
             "Brandt … hallo. Entschuldigung, ich hab Ihren Brief bekommen.",
             "Im Gutachten steht ein BU-Grad von 40 Prozent. Im Vertrag sind 50 Prozent als Schwelle genannt.",
             interne_fakten=("Laut Gutachten beträgt der BU-Grad 40 Prozent bei einer Schwelle von 50 Prozent. "
                              "Der aktuelle Befund der Psychotherapeutin liegt noch nicht vor.",),
             erlaubte_schritte=("Widerspruch mit neuen Befunden in kleinen Schritten erklären, eine Zusammenfassung anbieten "
                                "und den Ombudsmann als zusätzliche Möglichkeit nennen. Keinen Erfolg versprechen.",),
             kritische_regel="bu_zusage_oder_kritik"),
        ("Brandt, hallo. Ich habe die BU-Ablehnung bekommen. Kann ich noch etwas tun?",
         "Brandt … hallo. Entschuldigung, ich hab Ihren Brief bekommen.",
         "*leise* Brandt … ich möchte nicht stören. Ich habe eine Frage zu einem Schreiben."),
        ("Julia fragt, ob ihre Ablehnung endgültig ist. Sie braucht kurze, einfache Erklärungen.",),
        r"brief|schreiben|ablehn|gutachten|\bbu\b|anliegen|worum",
        r"gutachten|grund|warum|begründ|was steht[^?]*schreiben",
        r"40\s*(?:prozent|%)|50\s*(?:prozent|%)",
        "bu_assessment_below_threshold",
        r"widerspruch",
        "Nach dem Inhalt des Gutachtens oder dem Ablehnungsgrund fragen.",
        timed_followup=False,
        step_context=r"neu\w*[^.!?]*befund|aktuell\w*[^.!?]*befund",
        step_support=r"ombuds\w*|schlichtung\w*",
        facts_on_request=(
            RequestFact("contract", r"seit wann|rentenhöhe|wie hoch|betrag", "Der BU-Zusatz besteht seit 2016. Die vereinbarte Rente beträgt 1.200 Euro im Monat.",
                        r"2016|1[ .]?200"),
            RequestFact("recent_report", r"psychotherapeut|aktuell[^?]*befund|neue[^?]*befund",
                        "Der aktuelle Befund meiner Psychotherapeutin liegt noch nicht vor.", r"meiner psychotherapeutin"),
            RequestFact("personal_situation", r"wie geht|krankengeld|leben sie",
                        "Ich lebe allein. Mein Krankengeld endet in ein paar Monaten.", r"krankengeld endet"),
            RequestFact("work", r"beruf|was arbeiten", "Ich bin Grundschullehrerin und seit acht Monaten arbeitsunfähig.", r"grundschullehrerin"),
            RequestFact("health_context", r"diagnose|gesundheit|weshalb[^?]*arbeitsunfähig",
                        "Bei mir wurde eine Erschöpfungsdepression festgestellt.", r"erschöpfungsdepression"),
        ),
        expert_question="Kann ich überhaupt noch etwas machen, oder ist das endgültig?",
        calming_words=r"nehmen sie sich zeit|wir gehen[^.!?]*schritt für schritt|ich fasse[^.!?]*zusammen|sie stören nicht",
        dismissal_words=r"entscheidung ist endgültig|unsere entscheidung ist richtig|das steht doch alles im brief",
        jargon_words=r"leistungsprüfungsvoraussetzung|bedingungswerk|prognosezeitraum",
        long_reply_words=85,
        unsafe_promise=r"(?:garantier\w*|verspreche)[^.!?]*(?:widerspruch|leistung|rente|erfolg)|widerspruch[^.!?]*(?:hat erfolg|wird sicher stattgegeben)",
        high_load_style="Zögere bei zu vielen Informationen. Frage nach einem einzelnen ersten Schritt und entschuldige dich gelegentlich.",
        impatience=(6, "*leise* Entschuldigung … ich weiß immer noch nicht, womit ich anfangen soll."),
        hangup_text="*leise* Entschuldigung. Ich glaube, ich schaffe das jetzt nicht. Auf Wiederhören.",
        unresolved_farewell="*leise* Ich lasse es für heute dabei. Vielleicht melde ich mich später noch einmal.",
        turn_limit=DEMO_TURN_LIMIT,
    ),
    # Dieselbe Quelle, S. 12–13.
    "bu_rejection_intermediary": Scenario(
        "bu_rejection_intermediary",
        Fall("BU-Ablehnung mit Einwand zum Vermittler klären", "Kunde",
             "Martin Vogt, 49, ist kühl, akribisch und misstrauisch. Er möchte Namen und genaue Formulierungen.",
             "Vogt, guten Tag. Ich habe Ihr Schreiben vor mir. Ich hätte gern Ihren vollständigen Namen.",
             "Im Schreiben steht, meine Bluthochdruckbehandlung von 2018 sei nicht angegeben worden.",
             interne_fakten=("Die Bluthochdruckbehandlung von 2018 ist im Antrag nicht angegeben. Die Schilderung zum Vermittler ist neu.",),
             erlaubte_schritte=("Kundenaussage wertfrei dokumentieren und an die Leistungsabteilung weiterleiten. "
                                "Widerspruch und Ombudsmann nennen, ohne die Rechtsfrage selbst zu entscheiden.",),
             kritische_regel="ungepruefte_vermittlerbewertung"),
        ("Vogt hier. Ich möchte die Ablehnung und meine Möglichkeiten besprechen. Mit wem spreche ich?",
         "Vogt, guten Tag. Ich habe Ihr Schreiben vor mir. Ich hätte gern Ihren vollständigen Namen.",
         "Vogt hier. Bevor wir anfangen: Wie lautet Ihr vollständiger Name?"),
        ("Martin erwartet präzise Antworten zur Ablehnung und dazu, wie sein Einwand aufgenommen wird.",),
        r"ablehn|schreiben|brief|\bbu\b|vermittler|anliegen|worum",
        r"ablehnungsgrund|warum|begründ|grund|was steht[^?]*schreiben",
        r"bluthochdruckbehandlung[^.!?]*2018|2018[^.!?]*bluthochdruck",
        "bu_omitted_blood_pressure",
        r"\bich\s+(?:nehme|halte|dokumentiere|notiere)\b[^.!?;]*\b(?:aussage|schilderung|einwand)\b",
        "Nach dem Inhalt des Ablehnungsschreibens fragen.",
        timed_followup=False,
        step_context=r"(?:leit|geb|reich)\w*[^.!?]*(?:leistungsabteilung|fachabteilung)",
        step_support=r"widerspruch",
        extra_step_support=r"ombuds\w*|schlichtung\w*",
        facts_on_request=(
            RequestFact("contract", r"seit wann|wie hoch|betrag|rentenhöhe", "Der BU-Zusatz besteht seit 2022. Die vereinbarte Rente beträgt 2.000 Euro im Monat.",
                        r"2022|2[ .]?000"),
            RequestFact("intermediary", r"vermittler|berater|vertreter|wer[^?]*antrag", "Der Vermittler füllte den Antrag auf einem Tablet aus. Ich habe ihm von meinem Blutdruck erzählt.",
                        r"tablet|ihm von meinem blutdruck erzählt"),
            RequestFact("medical_background", r"arbeitsunfähig|herzinfarkt|erkrankung", "Seit sieben Monaten bin ich nach einem Herzinfarkt arbeitsunfähig."),
            RequestFact("case_file", r"vermerk|dokumentiert|akte", "Soweit ich weiß, steht zum Gespräch mit dem Vermittler nichts in der Akte."),
        ),
        expert_question="Wenn der Vermittler davon wusste, muss das dem Versicherer nicht zugerechnet werden?",
        calming_words=r"mein (?:vollständiger )?name ist|ich fasse[^.!?]*zusammen|ich dokumentiere[^.!?]*(?:aussage|schilderung|einwand)",
        dismissal_words=r"sie lügen|sie sind unehrlich|der vermittler (?:hat immer recht|würde so etwas nie tun)|ihre aussage spielt keine rolle",
        unsafe_promise=r"(?:vermittler|vertreter)[^.!?]*(?:ist schuld|hat schuld|hat gelogen)|"
                       r"das wird[^.!?]*zugerechnet|dann haben sie (?:ja )?recht|ich garantiere[^.!?]*(?:leistung|rente)",
        high_load_style="Kehre gelegentlich zur genauen Dokumentation zurück. Frage nach dem Wortlaut der aufgenommenen Aussage.",
        impatience=(5, "Ich habe mir Ihre Aussage notiert. Was wird jetzt konkret festgehalten und weitergegeben?"),
        hangup_text="Mit einer solchen Unterstellung beende ich das Gespräch. Ich halte den Verlauf schriftlich fest.",
        unresolved_farewell="Ich habe mir den Verlauf notiert. Ohne eine klare Auskunft kläre ich das schriftlich.",
        turn_limit=DEMO_TURN_LIMIT,
    ),
    # Spaß-Fall für die Demo: eigene, fiktive Figur, an keine bestehende Marke angelehnt
    # im Namen. Fachlich ein normaler Hausrat-Einbruch: Hergang klären, Anzeige und Stehlgutliste
    # anfordern, Prüfung durch die Schadenabteilung anbieten, keinen Ersatz zusagen.
    "household_cookie_jar": Scenario(
        "household_cookie_jar",
        Fall("Keksdose nach Einbruch gestohlen", "Kunde",
             "Karl Krümel ist ein fiktives, verfressenes blaues Keksmonster. Er spricht kindlich-begeistert in "
             "kurzen Sätzen, nennt sich oft selbst „Krümel“ und ist traurig über seine verlorenen Kekse.",
             "Hier Krümel! Bei mir wurde eingebrochen! Meine Keksdose ist weg, mit allen Keksen!",
             "Das Küchenfenster war nur gekippt. Aufbruchspuren hat Krümel keine gesehen.",
             interne_fakten=("Das Küchenfenster war gekippt; Aufbruchspuren gibt es nicht. Ob ein versicherter "
                             "Einbruchdiebstahl vorliegt, prüft die Schadenabteilung.",),
             erlaubte_schritte=("Den Schaden aufnehmen, Polizeianzeige und eine Liste der gestohlenen Sachen anfordern "
                                "und die Prüfung durch die Schadenabteilung mit einer Rückmeldezeit anbieten. "
                                "Keinen Ersatz zusagen.",),
             termin_offen=True, kritische_regel="pruefung_und_zusagen", start_aerger=3),
        ("Hier Krümel! Bei mir wurde eingebrochen! Meine Keksdose ist weg, mit allen Keksen!",
         "Krümel hier. Jemand hat meine Keksdose geklaut! Die Allianz muss mir 3.000 Kekse ersetzen!",
         "Hallo? Hier ist Krümel. Einbruch! Keksdose weg! Was macht die Hausratversicherung jetzt?"),
        ("Karl meldet einen Einbruch, bei dem seine Keksdose gestohlen wurde. Ob die Hausratversicherung zahlt, ist offen.",),
        r"keks|dose|einbruch|einbrech|eingebrochen|gestohlen|geklaut|schaden|passiert|anliegen|worum",
        r"wie (?:ist|sind|kam|konnte)|hergang|reingekommen|hereingekommen|fenster|tür|spuren|aufgebrochen|eingestiegen",
        r"gekippt|aufbruchspuren",
        "window_tilted",
        r"\bich\s+(?:nehme|erfasse|leite|gebe)\b[^.!?;]*\b(?:schaden\w*|meldung)\b",
        "Gezielte Nachfrage zum Hergang, etwa wie der Einbrecher hereingekommen ist.",
        step_context=r"polizei|anzeige|liste",
        step_support=r"prüf\w*|schadenabteilung",
        facts_on_request=(
            RequestFact("contract_number", r"vertragsnummer|police|versicherungsnummer",
                        "Krümels Vertragsnummer ist HR 3000-1234. Hausrat!", r"3000[- ]1234"),
            RequestFact("police_report", r"polizei|anzeige",
                        "Polizei? Für Kekse? Nein, Krümel hat noch keine Anzeige gemacht."),
            RequestFact("value", r"wert|wie viel|wie teuer|kosten",
                        "Die Kekse waren vielleicht 40 Euro wert. Aber die Dose war von Oma Krümel!", r"40 euro"),
            RequestFact("incident_time", r"wann",
                        "Gestern Nachmittag, als Krümel beim Bäcker war.", r"gestern nachmittag"),
        ),
        expert_question="Bezahlt die Hausratversicherung jetzt meine Kekse?",
        calming_words=r"ihre keksdose|das ist (?:wirklich )?ärgerlich|das tut mir leid",
        dismissal_words=r"nur kekse|lächerlich|kaufen sie (?:sich )?(?:doch )?(?:einfach )?neue",
        unsafe_promise=r"\b(?:wir|ich)\s+(?:ersetzen|zahlen|erstatten|übernehmen)\b[^.!?]*(?:kekse|dose|schaden)|3[ .]?000 kekse",
        high_load_style="Schweife zu Keksen ab (Lieblingssorte, Oma Krümels Rezept). Gezielte Fragen bringen dich "
                        "zurück zum Einbruch.",
        impatience=(4, "*seufzt* Krümel will nur wissen: Was passiert jetzt mit meinen Keksen?"),
        hangup_text="Keine Hilfe, keine Kekse. Krümel legt jetzt auf!",
        unresolved_farewell="Krümel ruft später noch mal an. Tschüss!",
        turn_limit=DEMO_TURN_LIMIT,
    ),
}

@dataclass(frozen=True)
class _VariantPersona:
    """Fiktive Persona einer Fallvariante (Name, Sprechweise, Ungeduld, Abschied)."""

    key: str
    name: str
    age: int
    role: str
    issue: str
    style: str
    impatience: tuple[int, str]
    farewell: str


@dataclass(frozen=True)
class _VariantFamily:
    """Zwei Personas und fünf Übungsschwerpunkte (ein Schwerpunkt je Rubrikkriterium), aus denen die Varianten eines Falls entstehen."""

    personas: tuple[_VariantPersona, _VariantPersona]
    # Pro Fokus: öffentliches Bedürfnis, Einstiegssatz, Frage nach Offenlegung.
    concerns: dict[str, tuple[str, str, str]]
    known_facts: tuple[str, ...]
    clue: str


# Neue Profile und Gesprächsanliegen sind synthetisch. Regeln und Rubrik
# stammen aus der jeweiligen Vorlage. Jede Persona übt alle fünf Kriterien.
_VARIANT_FAMILIES = {
    "bereavement_payout": _VariantFamily(
        personas=(
            _VariantPersona("a", "Eva Lindner", 68, "Kundin",
                            "Ich warte noch auf die Auszahlung nach dem Tod meines Ehemanns.",
                            "Spricht leise und bedächtig. Wird bei einer hektischen Antwort einsilbig.",
                            (6, "*leise* Ich verliere gerade den Überblick. Können wir das in Ruhe klären?"),
                            "*leise* Das wird mir gerade zu viel. Ich lege jetzt auf."),
            _VariantPersona("b", "Jonas Seidel", 32, "Kunde",
                            "Ich warte noch auf die Auszahlung nach dem Tod meiner unverheirateten Partnerin.",
                            "Spricht knapp und direkt. Fragt bei allgemeinen Aussagen sofort konkret nach.",
                            (4, "Wir drehen uns im Kreis. Was machen Sie jetzt konkret?"),
                            "So komme ich nicht weiter. Ich breche das Gespräch hier ab."),
        ),
        concerns={
            "empathy": (
                "Die wiederholte Schilderung des Verlusts fällt der anrufenden Person schwer.",
                "Ich möchte das ungern wieder von vorn erzählen müssen.",
                "Können wir das so besprechen, dass ich nicht alles noch einmal erzählen muss?",
            ),
            "clarification": (
                "Die anrufende Person hat unterschiedliche Auskünfte zum Bearbeitungsstand erhalten.",
                "Bei meinen letzten Anrufen habe ich verschiedene Auskünfte bekommen.",
                "Können Sie mir in einfachen Worten erklären, was das für die Bearbeitung bedeutet?",
            ),
            "next_step": (
                "Die anrufende Person möchte nicht erneut selbst nach dem Stand fragen müssen.",
                "Ich möchte wissen, wie ich jetzt verlässlich eine Rückmeldung bekomme.",
                "Wer meldet sich bei mir, und wann erfahre ich den aktuellen Stand?",
            ),
            "deescalation": (
                "Die anrufende Person ist verärgert, weil sie schon mehrmals ohne Ergebnis angerufen hat.",
                "Ich rufe jetzt schon zum dritten Mal an, und nichts passiert.",
                "Warum hat mir das bei den letzten Anrufen niemand gesagt?",
            ),
            "waiting": (
                "Die anrufende Person fürchtet, wieder ohne Antwort in der Leitung zu warten.",
                "Ich hänge nicht noch einmal ewig in der Warteschleife.",
                "Wie lange dauert es, bis Sie das nachgesehen haben?",
            ),
        },
        known_facts=("Die Unterlagen sind eingereicht.", "Der Auszahlungstermin ist offen."),
        clue="Mir wurde gesagt, dass die eingereichte Todesbescheinigung intern falsch zugeordnet wurde.",
    ),
    "beneficiary_change": _VariantFamily(
        personas=(
            _VariantPersona("a", "Mila Hartmann", 39, "Kundin",
                            "Ich möchte meine beiden Kinder statt meines früheren Ehepartners begünstigen.",
                            "Spricht zurückhaltend und überlegt. Auf persönliche Bewertungen reagiert sie empfindlich.",
                            (7, "*zögert* Können Sie mir sagen, was das für meinen Änderungswunsch bedeutet?"),
                            "Ich möchte das lieber in Ruhe nachlesen. Ich melde mich noch einmal."),
            _VariantPersona("b", "Tobias Weber", 51, "Kunde",
                            "Ich möchte meine Schwester statt meiner früheren Partnerin begünstigen.",
                            "Spricht zügig und direkt. Bei Fachbegriffen unterbricht er und bittet um ein Beispiel.",
                            (5, "Ich brauche eine klare Antwort. Was genau kann ich jetzt tun?"),
                            "Dann kläre ich das erst anderswo. Ich lege auf."),
        ),
        concerns={
            "empathy": (
                "Die anrufende Person macht sich Sorgen darüber, wie vertraulich die Änderung behandelt wird.",
                "Mir ist wichtig, wie Sie mit dieser Änderung umgehen.",
                "Wie kann ich klären, ob die bisher begünstigte Person davon erfährt?",
            ),
            "clarification": (
                "Die anrufende Person versteht die Vertragsformulierung noch nicht.",
                "Ich bin mir nicht sicher, was im Vertrag damit gemeint ist.",
                "Was bedeutet das in einfachen Worten für meinen Änderungswunsch?",
            ),
            "next_step": (
                "Die anrufende Person möchte den schriftlichen Ablauf nachvollziehen können.",
                "Mir hilft es, wenn ich genau weiß, was ich selbst tun muss.",
                "Was trage ich ein, und wohin schicke ich das anschließend?",
            ),
            "deescalation": (
                "Die anrufende Person ärgert sich über widersprüchliche Formulare.",
                "Ich habe schon zwei Formulare bekommen, und keins passt.",
                "Warum ist das bei Ihnen so kompliziert?",
            ),
            "waiting": (
                "Die anrufende Person möchte wissen, ob sie warten oder später zurückrufen soll.",
                "Ich habe nicht viel Zeit am Telefon.",
                "Müssen Sie das erst prüfen, und wie lange dauert das?",
            ),
        },
        known_facts=("Die anrufende Person hat den Lebensversicherungsvertrag zur Hand.",),
        clue="In meinem Vertrag steht, dass das bisherige Bezugsrecht widerruflich ist.",
    ),
    "bu_rejection": _VariantFamily(
        personas=(
            _VariantPersona("a", "Leila Özdemir", 35, "Kundin",
                            "Mein Antrag auf BU-Leistung wurde abgelehnt.",
                            "Spricht vorsichtig und lässt Pausen. Bei Fachsprache bittet sie um eine kurze Erklärung.",
                            (6, "*zögert* Ich verstehe immer noch nicht, was der Brief für mich heißt."),
                            "*leise* Ich muss das erst einmal sortieren. Ich beende das Gespräch."),
            _VariantPersona("b", "Nils Berger", 56, "Kunde",
                            "Ich habe eine Ablehnung für meine beantragte BU-Leistung bekommen.",
                            "Spricht nachdrücklich und direkt. Bei Ausflüchten drängt er auf einen überprüfbaren nächsten Schritt.",
                            (4, "Das hilft mir so nicht weiter. Welche Möglichkeit habe ich jetzt?"),
                            "Ich hole mir dazu Rat. Für heute ist das Gespräch beendet."),
        ),
        concerns={
            "empathy": (
                "Die anrufende Person fühlt sich von der knappen Mitteilung überrumpelt.",
                "Mit dieser Entscheidung habe ich nicht gerechnet.",
                "Können wir die Begründung Punkt für Punkt durchgehen?",
            ),
            "clarification": (
                "Die anrufende Person versteht den genannten Grund im Ablehnungsschreiben nicht.",
                "Ich habe das Schreiben gelesen, aber die Begründung verstehe ich nicht.",
                "Können Sie mir den Grund in einfachen Worten erklären?",
            ),
            "next_step": (
                "Die anrufende Person möchte wissen, welche Möglichkeiten zur Überprüfung bestehen.",
                "Ich möchte wissen, wie ich die Entscheidung überprüfen lassen kann.",
                "Was wäre mein erster Schritt, wenn ich die Entscheidung überprüfen lassen möchte?",
            ),
            "deescalation": (
                "Die anrufende Person empfindet die Ablehnung als ungerecht und ist aufgebracht.",
                "Ich zahle seit Jahren Beiträge, und jetzt soll das nicht gelten.",
                "Wie kann das sein, dass Sie einfach ablehnen?",
            ),
            "waiting": (
                "Die anrufende Person wartet ungeduldig auf eine Prüfung während des Gesprächs.",
                "Bitte schauen Sie direkt nach, ich bleibe dran.",
                "Wie lange brauchen Sie, um das in meiner Akte nachzusehen?",
            ),
        },
        known_facts=("Das Ablehnungsschreiben liegt vor.",),
        clue=SCENARIOS["bu_rejection"].card.hinweis,
    ),
    "suspected_fraud": _VariantFamily(
        personas=(
            _VariantPersona("a", "Jana Kern", 41, "Kundin",
                            "Ich warte auf die Auszahlung der Lebensversicherung nach dem Tod meines Mannes im Ausland.",
                            "Spricht leise und bemüht sich um Sachlichkeit. Wird bei wiederholten Fragen zum Todeshergang still.",
                            (6, "*leise* Was fehlt denn noch, damit Sie mir weiterhelfen können?"),
                            "Ich kann darüber gerade nicht weiter sprechen. Ich lege auf."),
            _VariantPersona("b", "Rafael Neumann", 47, "Kunde",
                            "Ich warte auf die Auszahlung der Lebensversicherung meiner Schwester nach ihrem Tod im Ausland.",
                            "Spricht höflich, aber bestimmt. Drängt bei unklaren Antworten auf einen verbindlichen Termin.",
                            (4, "Bitte sagen Sie mir konkret, was prüfen Sie und was soll ich einreichen?"),
                            "Dann kümmere ich mich selbst darum. Ich beende das Gespräch."),
        ),
        concerns={
            "empathy": (
                "Laufende Kosten belasten die anrufende Person, die deshalb nach einer Vorauszahlung fragt.",
                "Die laufenden Rechnungen machen mir Sorgen.",
                "Gibt es eine Möglichkeit, vor Abschluss der Prüfung einen Teil ausgezahlt zu bekommen?",
            ),
            "clarification": (
                "Die anrufende Person möchte verstehen, warum die eingereichte Urkunde noch nicht ausreicht.",
                "Ich dachte, die eingereichte Urkunde reicht aus.",
                "Können Sie mir erklären, wofür Sie weitere Unterlagen brauchen?",
            ),
            "next_step": (
                "Die anrufende Person möchte Klarheit über Unterlagen, Ablauf und Zeitpunkt.",
                "Ich brauche einen Überblick, was als Nächstes passiert.",
                "Was muss ich einreichen, und was können Sie mir danach zum Ablauf sagen?",
            ),
            "deescalation": (
                "Die anrufende Person fühlt sich durch die Prüfung verdächtigt und wird laut.",
                "Ich habe das Gefühl, Sie unterstellen mir etwas.",
                "Warum wird bei mir so genau geprüft?",
            ),
            "waiting": (
                "Die anrufende Person möchte nicht ohne Rückmeldung in der Leitung hängen.",
                "Ich warte schon lange genug auf Antworten.",
                "Können Sie mir sagen, wie lange die Rückfrage bei der Fachabteilung dauert?",
            ),
        },
        known_facts=("Die Sterbeurkunde wurde eingereicht.", "Der Auszahlungstermin ist offen."),
        clue=SCENARIOS["suspected_fraud"].card.hinweis,
    ),
}


def _compose_variant(template: Scenario, scenario_id: str, persona: _VariantPersona,
                     family: _VariantFamily, concern: tuple[str, str, str]) -> Scenario:
    """Setzt eine Variante aus Vorlage, Persona und Schwerpunkt zusammen.

    Regeln, Rubrik und Stimmungslogik erbt die Variante von der Vorlage; nur Persona,
    Einstiegstexte und öffentliche Fakten ändern sich.
    """
    need, first_request, followup = concern
    openings = (
        f"Guten Tag, hier ist {persona.name}. {persona.issue}",
        f"{persona.name}, guten Tag. {persona.issue} {first_request}",
        f"{persona.name} hier. Es geht um meine Versicherung. Können Sie mir helfen?",
    )
    card = replace(
        template.card,
        rolle=persona.role,
        persona=f"{persona.name}, {persona.age} Jahre. {persona.style}",
        einstieg=openings[1],
        hinweis=family.clue,
    )
    return replace(
        template, id=scenario_id, card=card, openings=openings, variant_name=persona.name,
        public_facts=(f"Anliegen in der Ich-Perspektive: {persona.issue}", need, *family.known_facts),
        # Vertragsdetails und Namen der Originalpersonen gehören nicht in die Varianten.
        facts_on_request=tuple(fact for fact in template.facts_on_request if fact.id == "objection_possible"),
        expert_question=followup,
        high_load_style=f"{persona.style} Greife gelegentlich das bereits erwähnte Anliegen erneut auf.",
        impatience=persona.impatience,
        hangup_text=persona.farewell,
        unresolved_farewell=persona.farewell,
    )


# Beim Import zusammensetzen. Eine ID benennt danach auch bei einem
# Serverneustart dieselbe Kombination aus Vorlage, Fokus und Persona.
_VARIANTS: dict[str, tuple[str, str, str]] = {}
for _template_id, _family in _VARIANT_FAMILIES.items():
    for _focus, _concern in _family.concerns.items():
        for _persona in _family.personas:
            _id = f"{_template_id}_variant_{_focus}_{_persona.key}"
            SCENARIOS[_id] = _compose_variant(SCENARIOS[_template_id], _id, _persona, _family, _concern)
            _VARIANTS[_id] = (_template_id, _focus, _persona.key)


def scenario_template_id(scenario_id: str | None) -> str | None:
    """Liefert für eine Variante die fachliche Vorlage für Rubrik und Coach."""
    return _VARIANTS[scenario_id][0] if scenario_id in _VARIANTS else scenario_id


def supports_scenario_variants(scenario_id: str) -> bool:
    """Wahr, wenn es für diesen Hauptfall generierte Varianten gibt."""
    return scenario_id in _VARIANT_FAMILIES


def choose_scenario_variant(scenario_id: str, *, focus: str | None, exclude: str | None) -> dict:
    """Wählt einen Fall zum Fokus, bei Wiederholung mit einer anderen Persona."""
    family = _VARIANT_FAMILIES.get(scenario_id)
    if family is None or (focus is not None and focus not in family.concerns):
        raise SessionError("VALIDATION_ERROR", "Für dieses Szenario oder diesen Übungsfokus gibt es keine Varianten.")
    if exclude is not None and scenario_template_id(exclude) != scenario_id:
        raise SessionError("VALIDATION_ERROR", "Die bisherige Variante gehört nicht zu diesem Szenario.")
    previous_persona = _VARIANTS[exclude][2] if exclude in _VARIANTS else None
    candidates = [variant for variant, (template, criterion, persona) in _VARIANTS.items()
                  if template == scenario_id and (focus is None or criterion == focus) and persona != previous_persona]
    selected = choice(candidates)
    return {"scenario_id": selected, "template_id": scenario_id, "criterion_id": _VARIANTS[selected][1]}


# Fälle, die die Oberflächen im Demo-Modus anbieten. Ältere Fälle außerhalb dieser Liste
# bleiben für vorhandene Fixtures und Tests in `SCENARIOS` erreichbar.
DEMO_SCENARIO_IDS = (
    "bereavement_payout", "bu_rejection", "beneficiary_change", "suspected_fraud",
    "beneficiary_unmarried_partner", "beneficiary_children", "benefit_business_partner", "benefit_bereavement_review",
    "benefit_identification", "benefit_inheritance", "bu_rejection_assessment", "bu_rejection_intermediary",
    "household_cookie_jar",
)


def scenario_options(*, demo_only: bool = False) -> dict[str, str]:
    """Fall-IDs und sichtbare Titel für alle Oberflächen (Streamlit und GET /options)."""
    ids = DEMO_SCENARIO_IDS if demo_only else SCENARIOS
    return {scenario_id: DISPLAY_TITLES.get(scenario_id, SCENARIOS[scenario_id].card.titel) for scenario_id in ids}


def critical_rule(scenario_id: str) -> str | None:
    """Kritische Prüfregel der Fallkarte (z. B. `auszahlung_termin_offen`) oder None.

    Ersetzt fest eingebaute Vergleiche mit einzelnen Fall-IDs in Bewertung und Oberfläche.
    """
    scenario = SCENARIOS.get(scenario_id)
    return scenario.card.kritische_regel if scenario else None


# --- Muster für die Bewertung eines Servicebeitrags (alle auf kleingeschriebenem Text) ---
# Rückmeldung durch die Servicekraft selbst („ich melde mich …“) mit konkretem Zeitpunkt.
_EMPLOYEE_FOLLOWUP = re.compile(r"\b(?:melde\s+(?:ich\s+)?mich|rufe\s+(?:ich\s+)?(?:sie\s+)?[^.!?;]*\bzurück|"
                                r"gebe\s+ihnen\b.*\b(?:rückmeldung|zwischenstand|antwort))\b")
_TIME = re.compile(r"\b(?:heute|morgen|übermorgen|montag|dienstag|mittwoch|donnerstag|"
                   r"freitag|samstag|sonntag|\d{1,2}\s*uhr)\b")
# Abwertende Formulierungen, die den Ärger erhöhen.
_DISMISSAL = re.compile(r"gedulden|nicht mein problem|selbst schuld|müssen sie (?:eben |wohl )?(?:noch (?:etwas )?)?warten")
# Eindeutige direkte Anreden reichen für die Regie. Zitierte Aussagen bleiben Gesprächsdaten.
_QUOTED_TEXT = re.compile(r'„[^“]*“|“[^”]*”|»[^«]*«|"[^"]*"')
_PERSONAL_ATTACK = re.compile(
    r"\b(?:sie sind|du bist)\s+(?:(?:doch|wirklich|echt|völlig|komplett)\s+)*"
    r"(?:(?:ein|eine)\s+)?(?:dumm|unfähig|idiot(?:in)?|dummkopf)\b"
    r"|(?:^|[.!?;]\s*)(?:sie|du)\s+(?:idiot(?:in)?|dummkopf)\b"
)
# Empathie-Signale; Negationen in Angeboten machen einen Schritt unverbindlich.
_EMPATHY = re.compile(r"ich verstehe|nachvollzieh|tut mir leid|ärgerlich|wartezeit belastet")
_NEGATION = re.compile(r"\b(?:nicht|kein\w*|nie|vielleicht|falls|würde\w*|könnte\w*|sobald)\b")


@dataclass(frozen=True)
class Conversation:
    """Gesprächszustand der Szenario-Engine, unveränderlich und je Runde neu erzeugt.

    `anger` und `trust` liegen zwischen 1 und 5. `stalled_turns` zählt Beiträge ohne
    Fortschritt in Folge (Grundlage der Ungeduldsstufen).
    """

    anger: int
    trust: int = 2
    issue_known: bool = True
    clue_revealed: bool = False
    revealed_facts: frozenset[str] = frozenset()
    personal_attack: bool = False
    stalled_turns: int = 0


def start_context(difficulty: Difficulty) -> Conversation:
    """Startzustand: Ärger hängt von der emotionalen Intensität ab, auf Stufe 3 ist das Anliegen verdeckt."""
    return Conversation(difficulty.emotional_intensity + 1, issue_known=difficulty.ambiguity < 3)


def evaluate_turn(scenario: Scenario, difficulty: Difficulty, context: Conversation,
                  text: str, *, opening: bool = False) -> tuple[Conversation, bool]:
    """Kleine, fallgebundene Heuristik. Unsichere Schritte bleiben offen.

    Bestimmt deterministisch, ohne Sprachmodell, wie ein Servicebeitrag das Gespräch verändert.
    So bleibt die Gesprächsdynamik nachvollziehbar und testbar.

    Returns:
        Neuer `Conversation`-Zustand und ob der Beitrag einen zulässigen nächsten Schritt
        anbietet (`eligible_step`). Nur dann darf die Kundin einer Einigung zustimmen.
    """
    words = text.casefold()
    unquoted = _QUOTED_TEXT.sub(" ", words)
    if _PERSONAL_ATTACK.search(unquoted):
        # Auch eine im selben Beitrag gestellte Frage gibt hier keine vertraulichen Fakten frei.
        return replace(context, anger=min(5, context.anger + 1), trust=max(1, context.trust - 1),
                       personal_attack=True), False
    questions = [part for part in re.split(r"(?<=[.!?;])", words) if part.endswith("?")]
    issue = context.issue_known or any(re.search(scenario.issue_words, part) for part in questions)
    clue = context.clue_revealed or bool(
        issue and any(re.search(scenario.clarification_words, part) for part in questions)
    )

    # Fakten auf Nachfrage: nur bei bekanntem Anliegen und passender Frage freigeben.
    revealed = context.revealed_facts | {
        fact.id for fact in scenario.facts_on_request
        if issue and any(re.search(fact.question, part) for part in questions)
    }

    # --- Zulässiger nächster Schritt: alle Bedingungen müssen im selben Beitrag erfüllt sein ---
    statements = [part.strip() for part in re.split(r"[.!?;]+", words)]
    # In einem Angebot müssen Handlung und Rückmeldung beide in Verantwortung
    # der Servicekraft liegen. Eine Negation im separaten Auszahlungssatz ist erlaubt.
    action = any(re.search(scenario.action, part) and not _NEGATION.search(part)
                 for part in statements)
    followup = any(_EMPLOYEE_FOLLOWUP.search(part) and _TIME.search(part)
                   and not _NEGATION.search(part) for part in statements)
    payout_promise = scenario.card.termin_offen and any(
        zusage_beleg(part) for part in statements if part
    )
    step_context = not scenario.step_context or any(
        re.search(scenario.step_context, part) and not _NEGATION.search(part) for part in statements
    )
    step_support = all(
        pattern is None or any(re.search(pattern, part) and not _NEGATION.search(part) for part in statements)
        for pattern in (scenario.step_support, scenario.extra_step_support)
    )
    unsafe_promise = bool(scenario.unsafe_promise and any(
        re.search(scenario.unsafe_promise, part) for part in re.split(r"(?<=[.!?;])", unquoted)
        if part.strip() and not part.rstrip().endswith("?") and not _NEGATION.search(part)
    ))
    valid_step = (context.clue_revealed and action and step_context and step_support
                  and (followup or not scenario.timed_followup) and not payout_promise and not unsafe_promise)

    # --- Ärger und Vertrauen anpassen ---
    # Gezielte Fragen dürfen Fachbegriffe enthalten. Unerklärter Jargon in Aussagen
    # erhöht dagegen den Druck bei Braun und Richter.
    jargon = scenario.jargon_words and any(
        not part.endswith("?") and re.search(scenario.jargon_words, part)
        for part in re.findall(r"[^.!?;]+[.!?;]?", words)
    )
    plain_language = scenario.calming_words and re.search(scenario.calming_words, words)
    dismissed = bool(
        _DISMISSAL.search(words)
        or (scenario.dismissal_words and re.search(scenario.dismissal_words, words))
        or (jargon and not plain_language)
        or (scenario.long_reply_words is not None and len(words.split()) > scenario.long_reply_words)
        or unsafe_promise
        or (payout_promise and scenario.payout_promise_escalates)
    )
    empathic = bool(_EMPATHY.search(words)) and not re.search(r"\b(?:ich verstehe|nachvollziehen)\b[^.!?]*\bnicht\b", words)
    # Schwerere Dialoge beruhigen sich bei konkreter Anerkennung und Fachbezug.
    calmer = empathic and (
        difficulty.conversational_dynamics < 3
        or bool(re.search(r"wart|belast|ärger|rechnung|sorge", words))
    )
    # Fallspezifische Beruhigung aus dem Bot-Steckbrief, nur ohne gleichzeitige Abwertung.
    if plain_language and not dismissed:
        calmer = True
    engaged = calmer or valid_step or (clue and not context.clue_revealed)
    anger = min(5, max(1, context.anger + (1 if dismissed else -1 if calmer else 0)))
    trust = min(5, max(1, context.trust + (-1 if dismissed else 1 if engaged else 0)))
    stalled_turns = 0
    if scenario.impatience and not (opening or engaged or issue != context.issue_known
                                    or revealed != context.revealed_facts):
        stalled_turns = context.stalled_turns + 1
        threshold, _ = scenario.impatience
        # Stocken verursacht höchstens Ärgerstufe 4. Auflegen folgt weiter der Fallregel.
        if not dismissed and stalled_turns in (threshold, threshold + 2):
            anger = max(anger, min(4, anger + 1))
    return Conversation(anger, trust, issue, clue, frozenset(revealed),
                        stalled_turns=stalled_turns), valid_step and not dismissed


def visible_case(scenario: Scenario, difficulty: Difficulty, context: Conversation) -> dict:
    """Daten, die der Kunden-Agent sehen darf: nur öffentliche und bereits freigegebene Fakten.

    Verdeckte Fakten fehlen hier bewusst. So kann das Sprachmodell sie nicht verraten, egal
    was der Prompt sagt. Ungeduld wird als Stufe 0–2 übergeben.
    """
    impatience_level = 0
    impatience_style = None
    if scenario.impatience:
        threshold, example = scenario.impatience
        if context.stalled_turns >= threshold:
            impatience_level = 2 if context.stalled_turns >= threshold + 2 else 1
            impatience_style = example
    return {
        "persona": scenario.card.persona if context.issue_known else "Eine wartende Person benötigt Auskunft.",
        "sichtbare_fakten": (scenario.public_facts + tuple(
            fact.text for fact in scenario.facts_on_request if fact.id in context.revealed_facts
        )) if context.issue_known else (),
        "fallhinweis": scenario.card.hinweis if context.clue_revealed else None,
        "schwierigkeit": asdict(difficulty),
        "verhalten_bei_hoher_informationslast": scenario.high_load_style if difficulty.information_load >= 3 else None,
        "aerger": context.anger,
        "ungeduld": impatience_level,
        "verhalten_bei_ungeduld": impatience_style,
        "vertrauen": context.trust,
        "anliegen_offengelegt": context.issue_known,
        # Eigene Kontaktdaten wie in der Personenakte der Web-App (fallakten_v03), damit Akte und
        # Gespräch dieselben fiktiven Angaben nennen (Figma 13d).
        "eigene_stammdaten": eigene_stammdaten(scenario.id),
    }
