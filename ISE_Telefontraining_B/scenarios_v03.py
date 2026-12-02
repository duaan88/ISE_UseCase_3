"""Synthetische Fallprofile und die deterministische Gesprächsdynamik."""

import re
from dataclasses import asdict, dataclass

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
        dismissal_words=r"bearbeitung läuft noch|(?:senden|schicken) sie[^.!?;]*unterlagen[^.!?;]*(?:erneut|noch einmal)",
        facts_on_request=(
            RequestFact("contract_number",
                        r"vertrag\w*nummer|vertragsnummer|police|versicherungsnummer|welche\w* vertrag",
                        "Der Vertrag hat die Nummer LV 1004-5583. Bezugsberechtigt ist Claudia Meier."),
            RequestFact("house_rate", r"\brate\b|\braten\b|kredit|\bhaus\w*|wie (?:viel|hoch)|betrag|fällig",
                        "Die monatliche Hausrate beträgt 1.150 € und ist am 1. des Monats fällig."),
        ),
        expert_question="Bekomme ich wenigstens einen Teil vorab?",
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
    ),
}

# Ältere Fälle bleiben für vorhandene Fixtures und Tests im Kern erreichbar.
DEMO_SCENARIO_IDS = ("bereavement_payout", "beneficiary_change")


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


_EMPLOYEE_FOLLOWUP = re.compile(r"\b(?:melde\s+mich|rufe\s+(?:sie\s+)?[^.!?;]*\bzurück|"
                                r"gebe\s+ihnen\b.*\b(?:rückmeldung|zwischenstand|antwort))\b")
_TIME = re.compile(r"\b(?:heute|morgen|übermorgen|montag|dienstag|mittwoch|donnerstag|"
                   r"freitag|samstag|sonntag|\d{1,2}\s*uhr)\b")
_DISMISSAL = re.compile(r"gedulden|nicht mein problem|selbst schuld|müssen sie (?:eben |wohl )?(?:noch (?:etwas )?)?warten")
_EMPATHY = re.compile(r"ich verstehe|nachvollzieh|tut mir leid|ärgerlich|wartezeit belastet")
_NEGATION = re.compile(r"\b(?:nicht|kein\w*|nie|vielleicht|falls|würde\w*|könnte\w*|sobald)\b")


@dataclass(frozen=True)
class Conversation:
    anger: int
    trust: int = 2
    issue_known: bool = True
    clue_revealed: bool = False
    revealed_facts: frozenset[str] = frozenset()


def start_context(difficulty: Difficulty) -> Conversation:
    return Conversation(difficulty.emotional_intensity + 1, issue_known=difficulty.ambiguity < 3)


def evaluate_turn(scenario: Scenario, difficulty: Difficulty, context: Conversation,
                  text: str) -> tuple[Conversation, bool]:
    """Kleine, fallgebundene Heuristik. Unsichere Schritte bleiben offen."""
    words = text.casefold()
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

    dismissed = bool(_DISMISSAL.search(words) or
                     (scenario.dismissal_words and re.search(scenario.dismissal_words, words)))
    empathic = bool(_EMPATHY.search(words)) and not re.search(r"\b(?:ich verstehe|nachvollziehen)\b[^.!?]*\bnicht\b", words)
    # Schwerere Dialoge beruhigen sich bei konkreter Anerkennung und Fachbezug.
    calmer = empathic and (
        difficulty.conversational_dynamics < 3
        or bool(re.search(r"wart|belast|ärger|rechnung|sorge", words))
    )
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
        "aerger": context.anger,
        "vertrauen": context.trust,
        "anliegen_offengelegt": context.issue_known,
    }
