"""Synthetische Fallprofile und die deterministische Gesprächsdynamik."""

import re
from dataclasses import asdict, dataclass, replace

from contract_v03 import Difficulty
from faelle import FAELLE, Fall
from pruefregeln import zusage_beleg

RUNDENLIMIT = 6
VERSION = "synthetic-0.1"

DIFFICULTIES = {preset: Difficulty(preset, level, level, level, level, level)
                for level, preset in enumerate(("easy", "medium", "hard"), 1)}

# Anzeigenamen für alle Oberflächen (Streamlit, Web-Frontend). Die Schwierigkeit gehört
# zum Fall, nicht zur Bewertung; deshalb liegen die Bezeichnungen hier.
DIFFICULTY_LABELS = {"easy": "Leicht", "medium": "Mittel", "hard": "Schwer"}
# Anzeigenamen der Übungsmodi für alle Oberflächen (GET /options der HTTP-Schicht).
TRAINING_MODE_LABELS = {"training": "Training", "testing": "Testing"}
DIMENSION_LABELS = {
    "emotional_intensity": "Emotionale Intensität",
    "technical_complexity": "Fachliche Komplexität",
    "ambiguity": "Unklarheit",
    "conversational_dynamics": "Gesprächsdynamik",
    "information_load": "Umfang und Informationslast",
}


@dataclass(frozen=True)
class RequestFact:
    """Fakt der Fallakte, den Python erst nach gezielter Nachfrage freigibt (Autor: Lucas (A))."""

    id: str
    question: str  # Regex auf Fragen der Servicekraft (kleingeschrieben)
    text: str


@dataclass(frozen=True)
class Scenario:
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
            RequestFact("contract_number",
                        r"vertrag\w*nummer|vertragsnummer|police|versicherungsnummer|welche\w* vertrag",
                        "Der Vertrag hat die Nummer LV 1004-5583. Bezugsberechtigt ist Claudia Meier."),
            RequestFact("house_rate", r"\brate\b|\braten\b|kredit|\bhaus\w*|wie (?:viel|hoch)|betrag|fällig",
                        "Die monatliche Hausrate beträgt 1.150 € und ist am 1. des Monats fällig."),
        ),
        expert_question="Bekomme ich wenigstens einen Teil vorab?",
        hangup_text="*schluchzt* Ich kann nicht noch einmal alles von vorn erklären. Ich lege jetzt auf.",
        high_load_style="Kehre gelegentlich von der Sachfrage zur bereits erwähnten Belastung zurück.",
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
    ),
    # Persona-Unterlage, S. 5–6 (Autor: Lucas (A)). Ziel: Grund, Widerspruch und Ombudsmann kennen.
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
    ),
    # Persona-Unterlage, S. 9–10 (Autor: Lucas (A)). Ziel: Unterlagen anfordern, keine Zusage,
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
    ),
}

# Ältere Fälle bleiben für vorhandene Fixtures und Tests im Kern erreichbar.
DEMO_SCENARIO_IDS = ("bereavement_payout", "bu_rejection", "beneficiary_change", "suspected_fraud")


def scenario_options(*, demo_only: bool = False) -> dict[str, str]:
    """Fall-IDs und Titel für die Streamlit-Auswahl."""
    ids = DEMO_SCENARIO_IDS if demo_only else SCENARIOS
    return {scenario_id: SCENARIOS[scenario_id].card.titel for scenario_id in ids}


def critical_rule(scenario_id: str) -> str | None:
    """Kritische Prüfregel der Fallkarte (z. B. `auszahlung_termin_offen`) oder None.

    Ersetzt fest eingebaute Vergleiche mit einzelnen Fall-IDs in Bewertung und Oberfläche.
    """
    scenario = SCENARIOS.get(scenario_id)
    return scenario.card.kritische_regel if scenario else None


_EMPLOYEE_FOLLOWUP = re.compile(r"\b(?:melde\s+(?:ich\s+)?mich|rufe\s+(?:ich\s+)?(?:sie\s+)?[^.!?;]*\bzurück|"
                                r"gebe\s+ihnen\b.*\b(?:rückmeldung|zwischenstand|antwort))\b")
_TIME = re.compile(r"\b(?:heute|morgen|übermorgen|montag|dienstag|mittwoch|donnerstag|"
                   r"freitag|samstag|sonntag|\d{1,2}\s*uhr)\b")
_DISMISSAL = re.compile(r"gedulden|nicht mein problem|selbst schuld|müssen sie (?:eben |wohl )?(?:noch (?:etwas )?)?warten")
# Eindeutige direkte Anreden reichen für die Regie. Zitierte Aussagen bleiben Gesprächsdaten.
_QUOTED_TEXT = re.compile(r'„[^“]*“|“[^”]*”|»[^«]*«|"[^"]*"')
_PERSONAL_ATTACK = re.compile(
    r"\b(?:sie sind|du bist)\s+(?:(?:doch|wirklich|echt|völlig|komplett)\s+)*"
    r"(?:(?:ein|eine)\s+)?(?:dumm|unfähig|idiot(?:in)?|dummkopf)\b"
    r"|(?:^|[.!?;]\s*)(?:sie|du)\s+(?:idiot(?:in)?|dummkopf)\b"
)
_EMPATHY = re.compile(r"ich verstehe|nachvollzieh|tut mir leid|ärgerlich|wartezeit belastet")
_NEGATION = re.compile(r"\b(?:nicht|kein\w*|nie|vielleicht|falls|würde\w*|könnte\w*|sobald)\b")


@dataclass(frozen=True)
class Conversation:
    anger: int
    trust: int = 2
    issue_known: bool = True
    clue_revealed: bool = False
    revealed_facts: frozenset[str] = frozenset()
    personal_attack: bool = False


def start_context(difficulty: Difficulty) -> Conversation:
    return Conversation(difficulty.emotional_intensity + 1, issue_known=difficulty.ambiguity < 3)


def evaluate_turn(scenario: Scenario, difficulty: Difficulty, context: Conversation,
                  text: str) -> tuple[Conversation, bool]:
    """Kleine, fallgebundene Heuristik. Unsichere Schritte bleiben offen."""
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
    valid_step = (context.clue_revealed and action and step_context
                  and (followup or not scenario.timed_followup) and not payout_promise)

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
    return Conversation(anger, trust, issue, clue, frozenset(revealed)), valid_step and not dismissed


def visible_case(scenario: Scenario, difficulty: Difficulty, context: Conversation) -> dict:
    return {
        "persona": scenario.card.persona if context.issue_known else "Eine wartende Person benötigt Auskunft.",
        "sichtbare_fakten": (scenario.public_facts + tuple(
            fact.text for fact in scenario.facts_on_request if fact.id in context.revealed_facts
        )) if context.issue_known else (),
        "fallhinweis": scenario.card.hinweis if context.clue_revealed else None,
        "schwierigkeit": asdict(difficulty),
        "verhalten_bei_hoher_informationslast": scenario.high_load_style if difficulty.information_load >= 3 else None,
        "aerger": context.anger,
        "vertrauen": context.trust,
        "anliegen_offengelegt": context.issue_known,
    }
