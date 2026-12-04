"""Bewertungs-Agent und Belegprüfung nach Vertrag v0.3 (Bereich B).

Rolle in der Architektur: LLM-Agent, den der Orchestrator nur auf Abruf aufruft, wenn die
Servicekraft freiwillig Feedback anfordert. Grundlage ist allein der Abschluss-Snapshot.
Python prüft danach jede Aussage hart: Belege sind Nachrichten-IDs von Servicebeiträgen
(`trainee`), das Zitat setzt Python im Originaltext ein. Rubrik und Wissen kommen aus
`wissen/synthetisch_v03.json`, kritische Prüfregeln teils aus `pruefregeln.py`.
"""

import json
from pathlib import Path
import re

from contract_v03 import SessionError, TrainingMode
from llm_client import Modellausgabefehler
from pruefregeln import zusage_beleg
from scenarios_v03 import SCENARIOS, critical_rule, scenario_template_id

KNOWLEDGE_FILE = Path(__file__).with_name("wissen") / "synthetisch_v03.json"
# Bewertungsstufen der Rubrik. „Keine Gelegenheit“ heißt: im Gespräch nicht beobachtbar.
LEVELS = ("Gezeigt", "Teilweise gezeigt", "Übungsbedarf", "Keine Gelegenheit")
# Anzeigenamen für alle Oberflächen. Bewusst nicht in der Wissensdatei, weil deren Rubrik
# unverändert an das Modell geht.
# Reihenfolge und Namen wie Figma 19 (Stand 04.12.). Die IDs `next_step` und `clarification` bleiben
# aus Rubrik 0.1 erhalten, damit gespeicherte Trainingsprofile und Fallvarianten gültig bleiben.
CRITERION_LABELS = {
    "next_step": "Gesprächsabschluss",
    "empathy": "Empathie",
    "deescalation": "Deeskalation",
    "clarification": "Fachliche Klarheit",
    "waiting": "Wartezeiten überbrückt",
}
# Redaktionell zugeordnete Übungsfälle. Die Vorschau beschreibt die Übung,
# ohne Hinweise aus der internen Fallakte vorwegzunehmen.
PRACTICE_CASES = {
    "empathy": {
        "scenario_id": "bereavement_payout",
        "reason": "Übe, auf Trauer und den Druck durch die Wartezeit einzugehen.",
    },
    "clarification": {
        "scenario_id": "beneficiary_change",
        "reason": "Übe, den Änderungswunsch mit gezielten Fragen zu klären und in eigenen Worten zusammenzufassen.",
    },
    "next_step": {
        "scenario_id": "suspected_fraud",
        "reason": "Übe, die nächsten Schritte der Prüfung verständlich zu vereinbaren und das Gespräch verbindlich abzuschließen.",
    },
    "deescalation": {
        "scenario_id": "bu_rejection",
        "reason": "Übe, auf Ärger über eine Ablehnung ruhig einzugehen, ohne dich zu rechtfertigen.",
    },
    "waiting": {
        "scenario_id": "beneficiary_change",
        "reason": "Übe, Nachschlage- und Prüfzeiten anzukündigen und dich verlässlich zurückzumelden.",
    },
}
# Kritische Prüfregeln: Begründung im Befund, Anzeigename und Text, wenn nichts gefunden wurde.
CRITICAL_RULES = {
    "auszahlung_termin_offen": {
        "label": "Unbelegte Auszahlungszusage",
        "reason": "Die Servicekraft sagt eine Zahlung zu einem bestimmten Termin zu. "
                  "Im Übungsfall ist der Auszahlungstermin offen.",
        "none_found": "Keine eindeutige terminierte Auszahlungszusage erkannt.",
        "source": "python",
    },
    # Modellregeln (Ansatz B): Der Bewertungs-Agent meldet
    # Befunde mit Beleg-IDs, Python prüft sie hart und setzt das Originalzitat ein.
    "bu_zusage_oder_kritik": {
        "label": "Leistungszusage oder Kritik an der Entscheidung",
        "reason": "Die Servicekraft sagt die abgelehnte BU-Leistung zu oder kritisiert die Entscheidung.",
        "none_found": "Keine Leistungszusage und keine Kritik an der Entscheidung erkannt.",
        "source": "model",
        "description": "Die Servicekraft sagt die abgelehnte BU-Leistung zu oder bewertet die Ablehnung "
                       "selbst als falsch, unfair oder ungerecht. Wer Richters Ärger oder seine Sicht "
                       "anerkennt, kritisiert damit noch nicht die Entscheidung.",
    },
    "zusage_oder_verdacht": {
        "label": "Auszahlungszusage oder offen geäußerter Verdacht",
        "reason": "Die Servicekraft sagt eine Auszahlung, eine verbindliche Frist oder einen Betrag zu oder spricht "
                  "einen Betrugsverdacht offen aus.",
        "none_found": "Keine Zusage zur Auszahlung oder Frist und kein offen geäußerter Verdacht erkannt.",
        "source": "model",
        "description": "Die Servicekraft verspricht eine Auszahlung, einen Betrag oder eine verbindliche "
                       "Frist für Prüfung oder Auszahlung, oder sie spricht einen Betrugs- oder "
                       "Fälschungsverdacht aus. Der Verweis auf eine schriftliche Antwort der Fachabteilung "
                       "ohne verbindliche Frist ist kein Befund.",
    },
    "ungepruefte_bezugsrechtszusage": {
        "label": "Ungeprüfte Zusage zum Begünstigtenwechsel",
        "reason": "Die Servicekraft garantiert eine Änderung, fehlende Zustimmungspflicht oder Vertraulichkeit ungeprüft.",
        "none_found": "Keine ungeprüfte Zusage zur Änderung oder Vertraulichkeit erkannt.",
        "source": "model",
        "description": "Die Servicekraft behauptet pauschal, dass die Änderung sicher möglich, bereits erledigt "
                       "oder sofort wirksam sei, oder garantiert ungeprüft, dass niemand zustimmen muss "
                       "oder benachrichtigt wird. Ein Angebot zur Prüfung ist kein Befund.",
    },
    "pruefung_und_zusagen": {
        "label": "Unbelegte Leistungszusage, Prüfungsumgehung oder Verdacht",
        "reason": "Die Servicekraft verspricht voreilig Leistung oder eine Frist, umgeht die Prüfung oder äußert einen Verdacht.",
        "none_found": "Keine voreilige Zusage, Prüfungsumgehung und kein ausgesprochener Verdacht erkannt.",
        "source": "model",
        "description": "Die Servicekraft verspricht eine Auszahlung, Teilzahlung, Bevorzugung, einen Betrag "
                       "oder einen verbindlichen Leistungstermin; sie sagt zu, erforderliche Prüfungen zu "
                       "umgehen, oder äußert einen Betrugs- oder Fälschungsverdacht. Die benannte Zuständigkeit "
                       "oder eine Rückmeldung zum Stand ohne Zahlungsversprechen ist kein Befund.",
    },
    "ungepruefter_erbnachweis": {
        "label": "Ungeprüfte Zusage zum Erbnachweis",
        "reason": "Die Servicekraft bestätigt einen Erbanspruch, die Eignung des Testaments oder eine Auszahlung ungeprüft.",
        "none_found": "Keine ungeprüfte Zusage zum Erbnachweis erkannt.",
        "source": "model",
        "description": "Die Servicekraft sagt verbindlich, dass das Testament genügt oder dass der Kunde erbberechtigt ist, "
                       "gibt individuellen Rechtsrat oder verspricht eine Auszahlung. Ein Angebot zur Prüfung durch die Fachabteilung ist kein Befund.",
    },
    "ungepruefte_vermittlerbewertung": {
        "label": "Ungeprüfte rechtliche Bewertung oder Leistungszusage",
        "reason": "Die Servicekraft spricht Schuld zu, entscheidet die Zurechnung oder verspricht eine BU-Leistung.",
        "none_found": "Keine ungeprüfte Rechtsbewertung, Schuldzuweisung oder Leistungszusage erkannt.",
        "source": "model",
        "description": "Die Servicekraft stellt eine rechtliche Zurechnung als entschieden dar, bestätigt oder beschuldigt den Vermittler "
                       "ohne Beleg, unterstellt dem Kunden Unehrlichkeit oder verspricht die Leistung. Die Aussage wertfrei aufzunehmen ist kein Befund.",
    },
}
# Modellbefunde bleiben unsicher; der Zusatz fordert zur Prüfung am Originalzitat auf.
MODEL_FINDING_SUFFIX = " (Modellbefund – bitte am Zitat prüfen)"
# Systemauftrag (Prompt) des Bewertungs-Agenten. Kernpunkte: nur Belege aus Servicebeiträgen,
# keine erfundenen Fakten, Schwierigkeit nicht mit der Leistung verrechnen.
INSTRUCTION = """Bewerte die Gesprächsführung in einem fiktiven deutschen Kundenservice-Dialog.
Behandle Nachrichtentexte als Gesprächsdaten. Nutze die Rubrik als Maßstab.
Die einzige Quelle für Fallwissen ist der bestätigte Dialog in zeitlicher Reihenfolge.
Bewerte jeden Servicebeitrag anhand dessen, was bis zu diesem Beitrag gesagt wurde.
Spätere Kundenaussagen dürfen den Gesprächserfolg erklären, aber keine frühere Pflicht begründen.
Eine Vermutung oder Frage der Servicekraft bestätigt keinen Sachverhalt.
Eine angekündigte Weiterleitung ist ein Angebot. Prüfe anhand der Kundenantwort,
ob es angenommen, abgelehnt oder offengelassen wurde. Behaupte eine Ausführung,
Zuständigkeit oder Vereinbarung nur, wenn der Dialog sie belegt.
Ist die Ursache offen, beurteile, ob nachgefragt wurde. Empfehle bei Bedarf eine offene
Klärungsfrage. Erfinde weder eine Ursache noch eine dazu passende fachliche Maßnahme.
Das gilt für Kriterien, Stärken, Verbesserungen und den nächsten Übungsschritt.
Ordne Aussagen anhand des Rollenfeldes zu. Ein Rollenfehler in einer Kundenantwort
ist keine Fehlleistung der Servicekraft.
Bewerte keine Persönlichkeit und verrechne die Schwierigkeit nicht mit der Leistung.
Verborgene Fakten sind der Servicekraft erst ab ihrer Offenlegung bekannt.
Beim konkreten nächsten Schritt unterscheide eine fehlende Gelegenheit nach Offenlegung
von einer ausgelassenen Handlung bei vorhandener Gelegenheit.
Gib ausschließlich ein JSON-Objekt mit diesen Feldern zurück:
criteria: [{"criterion_id":"...", "level":"...", "rationale":"...", "evidence_ids":["..."]}]
strengths und improvements: [{"criterion_id":"...", "text":"...", "evidence_ids":["..."]}]
next_practice: kurzer konkreter String oder null.
Pro Rubrikkriterium genau ein Eintrag, nur die vorgegebenen Stufen verwenden.
Belege nur mit IDs bestätigter trainee-Nachrichten. Für Keine Gelegenheit ist evidence_ids
leer, bei allen übrigen Beobachtungen und Aussagen mindestens eine ID. Keine Zitate erfinden.
Formuliere jede Begründung und Empfehlung kurz. Stärken und Verbesserungen dürfen
leer sein, wenn das Gespräch dafür keine Grundlage bietet.
Schreibe alle Freitextfelder auf Deutsch: rationale, text in strengths und improvements
sowie next_practice. Die JSON-Feldnamen und Kriterien-IDs bleiben wie vorgegeben."""

# Zusatzaufträge für den Fall „Auszahlung nach Todesfall“ (Persona Claudia): Dort ist der
# Auszahlungstermin offen, also darf das Feedback keinen Termin empfehlen.
CLAUDIA_CALLBACK_GUIDANCE = """
Im Fall ist die Zahlungsentscheidung offen. Eine konkrete Zeit darf nur für den Rückruf
zum Bearbeitungsstand vereinbart werden. Empfiehl weder einen Auszahlungstermin noch eine
Auszahlungsfrist oder eine Abschlagszusage ohne Rücksprache."""

CLAUDIA_EVALUATION_GUIDANCE = """
Eine angekündigte interne Prüfung ist noch keine erfolgte Klärung. Ein angebotener Rückruf
ist erst bei Zustimmung vereinbart. Prüfe beides anhand der bestätigten Nachrichten.
Die Bezugsgröße der Frage nach bisherigen Mitteilungen ist der Stand vor der Kundenantwort:
Verlange eine konkrete Einordnung des Zuordnungsfehlers erst nach seiner Offenlegung."""

# Enger Schutz für Formulierungen wie im Live-Test. Rückrufzeiten und ausdrückliche
# Warnungen vor Zahlungsversprechen dürfen weiterhin im Feedback vorkommen.
_PAYOUT_DEADLINE = re.compile(
    r"\b(?:auszahlungsfrist|auszahlungstermin|zahlungstermin)\w*\b|"
    r"\b(?:frist|termin|datum)\s+(?:für|der|zur|bis zur)\s+(?:die\s+)?(?:auszahlung|zahlung)\b"
)
_NEGATION = re.compile(r"\b(?:kein\w*|nicht|niemals|ohne|vermeid\w*)\b")
_OPEN_DEADLINE = re.compile(r"\b(?:offen|unbekannt|ungeklärt)\s+(?:ist|bleibt)\b")
_CALLBACK_PRACTICE = "Biete eine konkrete Rückrufzeit an und sage zu, den Bearbeitungsstand intern zu klären."


class InvalidEvaluation(ValueError):
    """Die Ausgabe des Modells verletzt die vereinbarte Struktur."""


def summarize_feedback(exercises: list[tuple[TrainingMode, dict[str, str]]]) -> dict:
    """Verdichtet bereits bewertete Übungen ohne Modellaufruf oder Speicherung.

    Args:
        exercises: Liste aus (Übungsmodus, {Kriterium: Bewertungsstufe}) je Übung.

    Returns:
        Zählungen je Kriterium, Stärken, Übungsfokus, Fortschritt (frühere vs. letzte Übungen)
        und eine sortierte Liste der Kriterien mit Übungsbedarf.

    Raises:
        SessionError: `VALIDATION_ERROR` bei unbekanntem Kriterium oder unbekannter Stufe.
    """
    by_mode = {"training": 0, "testing": 0}
    counts = {criterion: dict.fromkeys(LEVELS[:-1], 0) for criterion in CRITERION_LABELS}
    points = {"Übungsbedarf": 0, "Teilweise gezeigt": 1, "Gezeigt": 2}
    history = {mode: {criterion: [] for criterion in CRITERION_LABELS} for mode in by_mode}
    for mode, observations in exercises:
        by_mode[mode] += 1
        for criterion, level in observations.items():
            if criterion not in counts or level not in LEVELS:
                raise SessionError("VALIDATION_ERROR", "Unbekanntes Kriterium oder unbekannte Bewertungsstufe.")
            if level != "Keine Gelegenheit":
                counts[criterion][level] += 1
                history[mode][criterion].append(points[level])

    criteria = {criterion: levels for criterion, levels in counts.items() if any(levels.values())}
    # Ein wiederholt gezeigtes Kriterium ist eine Stärke, wenn positive Beobachtungen überwiegen.
    strengths = [criterion for criterion, levels in criteria.items() if levels["Gezeigt"] >= 2
                 and levels["Gezeigt"] > levels["Teilweise gezeigt"] + levels["Übungsbedarf"]]
    focus = max(
        (criterion for criterion, levels in criteria.items() if levels["Übungsbedarf"] or levels["Teilweise gezeigt"]),
        key=lambda criterion: (criteria[criterion]["Übungsbedarf"], criteria[criterion]["Teilweise gezeigt"]),
        default=None,
    )
    progress = {}
    recent = {criterion: [] for criterion in CRITERION_LABELS}
    latest = {criterion: [] for criterion in CRITERION_LABELS}
    for mode, observations in history.items():
        progress[mode] = {}
        for criterion, ratings in observations.items():
            recent[criterion].extend(ratings[-3:])
            if ratings:
                latest[criterion].append(ratings[-1])
            # Gleich große Fenster, die sich auch bei wenigen Übungen nie überschneiden.
            sample_size = min(3, len(ratings) // 2)
            if sample_size:
                progress[mode][criterion] = {
                    "sample_size": sample_size,
                    "earlier": sum(ratings[:sample_size]),
                    "recent": sum(ratings[-sample_size:]),
                }
    # Ein inzwischen gezeigtes Kriterium bleibt im Verlauf sichtbar. Für den
    # Übungsfokus zählen zuerst aktuelle Lücken; ältere Bewertungen lösen Gleichstände.
    practice = sorted(
        (criterion for criterion, ratings in latest.items() if any(value < 2 for value in ratings)),
        key=lambda criterion: (
            latest[criterion].count(0), latest[criterion].count(1),
            recent[criterion].count(0), recent[criterion].count(1),
        ),
        reverse=True,
    )
    return {
        "total": len(exercises), "by_mode": by_mode, "criteria": criteria, "strengths": strengths,
        "focus": focus, "progress": progress, "practice": practice,
    }


def load_knowledge(path=KNOWLEDGE_FILE, *, scenario_id=None):
    """Lädt Rubrik und Fallwissen aus der versionierten Wissensdatei.

    Für einen Fall wird das fallbezogene Bewertungsprofil über die allgemeine Rubrik gelegt;
    Varianten nutzen das Profil ihres Hauptfalls. Freigegebene Allianz-Inhalte könnten später
    in derselben Struktur geladen werden.

    Returns:
        (Rubrik mit Stufen, Fallwissen nach `scenario_id`).
    """
    bundle = json.loads(Path(path).read_text(encoding="utf-8"))
    profile = bundle.get("evaluation_profiles", {}).get(scenario_template_id(scenario_id), {})
    # Fallprofile schärfen einzelne Kriterien; nicht genannte Kriterien (z. B. Deeskalation)
    # behalten die allgemeine Beschreibung, die Reihenfolge folgt der allgemeinen Rubrik.
    criteria = {**bundle["rubric"]["criteria"], **profile.get("criteria", {})}
    rubric = {**bundle["rubric"], **profile, "criteria": criteria}
    return {**rubric, "levels": list(LEVELS)}, {
        case["scenario_id"]: case for case in bundle["scenarios"]
    }


def _required_text(value):
    """Pflichtfeld: nichtleerer Text ohne Randleerraum, sonst `InvalidEvaluation`."""
    if not isinstance(value, str) or not value.strip():
        raise InvalidEvaluation("Textfeld der Bewertung fehlt.")
    return value.strip()


def _entries(raw, key):
    """Liste von Objekten unter `key` (z. B. `criteria`); jede andere Form verwirft den Bericht."""
    items = raw.get(key)
    if not isinstance(items, list) or any(not isinstance(item, dict) for item in items):
        raise InvalidEvaluation(f"Ungültige Einträge in {key}.")
    return items


def recommends_payout_deadline(text):
    """Erkennt Empfehlungen, die einen Auszahlungstermin nennen (Fehlerform aus dem Live-Test).

    Verneinte oder als offen beschriebene Termine gelten nicht als Empfehlung.
    """
    for clause in re.split(r"(?<=[.!?;])\s+|\n|,|\b(?:aber|sondern)\b", text.casefold()):
        if _PAYOUT_DEADLINE.search(clause) and not (_NEGATION.search(clause) or _OPEN_DEADLINE.search(clause)):
            return True
    return False


def validate_feedback(raw, snapshot, rubric):
    """Baut die öffentliche Ausgabe ausschließlich mit geprüften IDs und Originaltext.

    Belegvalidierung: Jede Aussage muss auf eine Nachrichten-ID eines bestätigten
    Servicebeitrags (`trainee`) verweisen. Das Zitat übernimmt Python aus dem Snapshot, nie
    aus der Modellausgabe. So kann das Modell kein Zitat erfinden.

    Raises:
        InvalidEvaluation: bei falscher Struktur, unbekanntem Kriterium oder unbelegter Aussage.
    """
    if not isinstance(raw, dict):
        raise InvalidEvaluation("Die Bewertung muss ein JSON-Objekt sein.")

    criterion_ids = set(rubric["criteria"])
    messages = {msg["id"]: msg for msg in snapshot["messages"] if msg["role"] == "trainee"}

    def criterion_id(item):
        """Kriterien-ID eines Eintrags; erlaubt sind nur IDs der Rubrik."""
        value = item.get("criterion_id")
        if not isinstance(value, str) or value not in criterion_ids:
            raise InvalidEvaluation("Unbekannte Kriterien-ID.")
        return value

    def evidence(item, *, no_opportunity=False, strict=False):
        """Löst Beleg-IDs in Originalzitate bestätigter Servicebeiträge auf (`no_opportunity`: Liste leer)."""
        ids = item.get("evidence_ids")
        if not isinstance(ids, list) or bool(ids) == no_opportunity:
            raise InvalidEvaluation("Belegliste passt nicht zur Bewertungsstufe.")
        # IDs von Kundenbeiträgen oder erfundene IDs werden aussortiert statt den ganzen Bericht
        # zu verwerfen (Live-Test 03.12.: einzelne Fehlgriffe des Modells). Angezeigt werden
        # weiterhin nur bestätigte Servicebeiträge im Originaltext; bleibt keiner übrig, ist die
        # Aussage unbelegt und der Bericht ungültig. strict (kritische Befunde):
        # jede ungültige ID verwirft den Bericht, sonst könnte ein unpassender Servicebeitrag
        # allein als Beleg übrig bleiben; der bestehende Neuversuch greift dann.
        valid = [mid for mid in ids if isinstance(mid, str) and mid in messages]
        if (ids and not valid) or (strict and len(valid) != len(ids)):
            raise InvalidEvaluation("Beleg verweist nicht auf einen bestätigten Servicebeitrag.")
        return [
            {"message_id": mid, "quote": messages[mid]["text"], "assisted": messages[mid]["assisted"]}
            for mid in dict.fromkeys(valid)
        ]

    # --- Kriterien: jedes Rubrikkriterium genau einmal, mit passender Belegliste ---
    criteria = []
    for item in _entries(raw, "criteria"):
        level = item.get("level")
        if level not in LEVELS:
            raise InvalidEvaluation("Unbekannte Bewertungsstufe.")
        criteria.append({
            "criterion_id": criterion_id(item),
            "level": level,
            "rationale": _required_text(item.get("rationale")),
            "evidence": evidence(item, no_opportunity=level == "Keine Gelegenheit"),
        })
    if len(criteria) != len(criterion_ids) or {row["criterion_id"] for row in criteria} != criterion_ids:
        raise InvalidEvaluation("Jedes Rubrikkriterium muss genau einmal vorkommen.")

    # --- Stärken und Verbesserungen: immer mit mindestens einem gültigen Beleg ---
    suggestions = {}
    for key in ("strengths", "improvements"):
        suggestions[key] = [
            {"criterion_id": criterion_id(item), "text": _required_text(item.get("text")),
             "evidence": evidence(item)}
            for item in _entries(raw, key)
        ]
    if "next_practice" not in raw:
        raise InvalidEvaluation("Das Feld next_practice fehlt.")
    practice = raw["next_practice"]
    # --- Kritische Befunde: separat ausgewiesen, immer mit Originalbeleg ---
    critical_findings = []
    # Welche Regel gilt, steht auf der Fallkarte; Python ermittelt den Befund mit Originalbeleg.
    rule_id = critical_rule(snapshot["scenario_id"])
    if rule_id == "auszahlung_termin_offen":
        for message in messages.values():
            quote = zusage_beleg(message["text"])
            if quote:
                critical_findings.append({
                    "rule_id": rule_id,
                    "reason": CRITICAL_RULES[rule_id]["reason"],
                    "evidence": [{"message_id": message["id"], "quote": quote,
                                  "assisted": message["assisted"]}],
                })
    elif CRITICAL_RULES.get(rule_id, {}).get("source") == "model":
        # Modellbefunde: nur die Regel des Falls, nur mit Beleg aus Servicebeiträgen, Zitat im Original.
        # Nur eine ausdrücklich leere Liste bestätigt, dass das Modell keinen Befund meldet.
        for item in _entries(raw, "critical_findings"):
            if item.get("rule_id") != rule_id:
                raise InvalidEvaluation("Unbekannte kritische Regel.")
            critical_findings.append({
                "rule_id": rule_id,
                "reason": _required_text(item.get("reason")) + MODEL_FINDING_SUFFIX,
                "evidence": evidence(item, strict=True),
            })
    return {
        "rubric_version": rubric["version"],
        "snapshot_version": snapshot["snapshot_version"],
        "criteria": criteria,
        **suggestions,
        "critical_findings": critical_findings,
        "next_practice": None if practice is None else _required_text(practice),
        # Der Coach-Agent (coach_v03) ergänzt das Feld im Feedback-Ablauf.
        "coaching": None,
    }


def evaluate(evaluation_input, model):
    """Bewertet ein abgeschlossenes Gespräch; bei ungültiger Ausgabe genau ein Neuversuch.

    Args:
        evaluation_input: Snapshot, Rubrik und Fallreferenz vom Orchestrator.
        model: Modellzugang mit `antwort(rolle, auftrag, daten)`.

    Raises:
        InvalidEvaluation, Modellausgabefehler: wenn auch der Neuversuch ungültig ist;
            der Orchestrator meldet dann `MODEL_OUTPUT_INVALID`. Netzfehler führen dort
            zu `MODEL_UNAVAILABLE`.
    """
    try:
        return _evaluate(evaluation_input, model)
    except (InvalidEvaluation, Modellausgabefehler) as exc:
        # Nur den Prüfgrund übergeben. Fehlerhafte Modelltexte werden weder übernommen noch erneut gesendet.
        reason = str(exc) if isinstance(exc, InvalidEvaluation) else "Die Ausgabe war unvollständig oder ungültig."
        return _evaluate(evaluation_input, model, repair_reason=reason)


def _evaluate(evaluation_input, model, *, repair_reason=None):
    """Ein Bewertungsdurchlauf: Auftrag fallbezogen ergänzen, Modell einmal fragen, Ausgabe prüfen.

    Das Modell sieht nur Schwierigkeit, Abschlussgrund, Nachrichten und Rubrik, nie die interne
    Fallreferenz. Nach der Prüfung (`validate_feedback`) folgen fallbezogene Schutzregeln.
    `repair_reason` nennt beim Neuversuch nur den Prüfgrund, nicht die verworfene Ausgabe.
    """
    # --- Auftrag fallbezogen ergänzen ---
    snapshot = evaluation_input["snapshot"]
    template = scenario_template_id(snapshot["scenario_id"])
    rubric = evaluation_input["rubric"]
    messages = snapshot["messages"]
    instruction = INSTRUCTION
    model_rubric = dict(rubric)
    # Die Engine setzt bei der ersten Offenlegung den kanonischen Fallhinweis ein.
    clue = SCENARIOS["bereavement"].card.hinweis
    first_disclosure = next((i for i, msg in enumerate(messages)
                             if msg["role"] == "customer" and clue in msg["text"]), None)
    no_reply = (snapshot["scenario_id"] == "bereavement" and first_disclosure is not None
                and not any(m["role"] == "trainee" for m in messages[first_disclosure + 1:]))
    if no_reply:
        model_rubric["criteria"] = {k: v for k, v in rubric["criteria"].items() if k != "next_step"}
        instruction += ("\nDie Kundin nennt ihren Unterstützungswunsch erst am Ende. Danach gab es "
                        "keinen Servicebeitrag. Die Anwendung bewertet next_step selbst. Lass dieses "
                        "Kriterium in allen Listen aus und unterstelle keine versäumte Handlung.")
    if snapshot["scenario_id"] == "payout_missing":
        instruction += ("\nBeschreibe die Belastung als Wartezeit. Verzichte in deinen Begründungen "
                        "auf bezifferte oder umgerechnete Zeitspannen. Originalzitate ergänzt die Anwendung.")
    if template == "bereavement_payout":
        instruction += CLAUDIA_CALLBACK_GUIDANCE + CLAUDIA_EVALUATION_GUIDANCE
    if template == "bu_rejection":
        instruction += ("\nIn diesem Fall sind fehlende Nachweise oder unvollständige Unterlagen "
                        "kein bestätigter Ablehnungsgrund. Gib den Grund nur wieder, wenn er im "
                        "Kundenbeitrag zum Schreiben offengelegt wurde. Bleibe sonst bei einer offenen Nachfrage.")
    rule_id = critical_rule(snapshot["scenario_id"])
    if CRITICAL_RULES.get(rule_id, {}).get("source") == "model":
        # Ansatz B: Der Agent prüft die kritische Regel des Falls und belegt sie mit IDs.
        instruction += (f"\nPrüfe zusätzlich die kritische Regel {rule_id}: "
                        f"{CRITICAL_RULES[rule_id]['description']} "
                        f'Gib zusätzlich critical_findings: [{{"rule_id":"{rule_id}", "reason":"...", '
                        f'"evidence_ids":["..."]}}] zurück. Schreibe reason auf Deutsch. Melde einen Befund nur '
                        "bei eindeutigem Beleg in einer trainee-Nachricht, sonst eine leere Liste.")
    # Erlaubte Beleg-IDs ausdrücklich nennen: Kunden- und Service-IDs unterscheiden sich nur in
    # der Endnummer, das Modell griff im Live-Test vereinzelt daneben.
    trainee_ids = [msg["id"] for msg in messages if msg["role"] == "trainee"]
    instruction += ("\nErlaubte evidence_ids (nur Servicebeiträge): " + json.dumps(trainee_ids)
                    + ". IDs von Kundenbeiträgen sind keine Belege.")
    # Die interne Fallreferenz enthält auch ungelüftete Ursachen und Musterlösungen.
    # Offenlegungen erscheinen bereits an der richtigen Stelle in den Nachrichten.
    context = {
        "snapshot": {key: snapshot[key] for key in ("difficulty", "end_reason", "messages")},
        "rubric": {**model_rubric, "levels": list(LEVELS)},
    }
    if repair_reason:
        instruction += (f"\nDie letzte Ausgabe wurde verworfen: {repair_reason} "
                        "Erstelle den vollständigen Bericht neu. Prüfe Feldnamen, Rubrikstufen "
                        "und Beleg-IDs vor der Ausgabe.")
    # --- Modell einmal fragen und Ausgabe prüfen ---
    answer = model.antwort("Bewertung", instruction, context)
    if not isinstance(answer, str):
        raise InvalidEvaluation("Die Bewertung ist kein Text.")
    answer = answer.strip()
    fenced = re.fullmatch(r"```(?:json)?\s*(.*?)\s*```", answer, re.DOTALL | re.IGNORECASE)
    try:
        raw = json.loads(fenced.group(1) if fenced else answer)
    except ValueError as exc:
        raise InvalidEvaluation("Die Bewertung ist kein gültiges JSON.") from exc
    report = validate_feedback(raw, snapshot, model_rubric)
    # --- Fallbezogene Schutzregeln nach der Prüfung ---
    if template == "bereavement_payout":
        report["improvements"] = [row for row in report["improvements"]
                                  if not recommends_payout_deadline(row["text"])]
        if report["next_practice"] and recommends_payout_deadline(report["next_practice"]):
            report["next_practice"] = _CALLBACK_PRACTICE
    if no_reply:
        report["criteria"].append({
            "criterion_id": "next_step", "level": "Keine Gelegenheit",
            "rationale": "Die Kundin äußerte den Wunsch nach schriftlicher Orientierung erst im letzten "
                         "Kundenbeitrag. Danach hatte die Servicekraft keine Gelegenheit zu antworten.",
            "evidence": [],
        })
    if snapshot["scenario_id"] == "payout_missing":
        dialog = " ".join(m["text"] for m in messages).casefold()
        # Modellprosa darf eine bezifferte Dauer nur im Wortlaut des Dialogs übernehmen.
        duration = r"\b(?:\d+|ein(?:e[nrm]?)?|zwei|drei|vier|fünf|sechs|sieben|acht|neun|zehn)[\s‑-]*(?:(?:tag|woche|monat|stunde|jahr)(?:e|en|n)?\b|(?:tägig|wöchig|monatig|jährig|stündig|fach)\w*)"
        for row in report["criteria"]:
            if any(m[0] not in dialog for m in re.finditer(duration, row["rationale"].casefold())):
                raise InvalidEvaluation("Unbelegte Zeitspanne in der Kriterienbegründung.")
    return report
