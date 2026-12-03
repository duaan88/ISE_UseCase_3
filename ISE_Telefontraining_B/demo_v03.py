"""Mehrzügiger Textlauf, lokal oder mit dem konfigurierten Modellanbieter.

Terminal-Demo des Orchestrators ohne Oberfläche: feste, synthetische Servicebeiträge je Fall,
die Kundenantworten kommen vom Kunden-Agenten (lokales Beispielmodell oder mit `--live`).
Aufruf: python demo_v03.py [--scenario FALL] [--live]
"""

import argparse

from contract_v03 import CONTRACT_VERSION, SessionError
from customer_v03 import CustomerAgent, ExampleCustomerModel
from llm_client import selected_provider
from orchestrator_v03 import Orchestrator

# Feste Servicebeiträge je Fall; mit dem lokalen Beispielmodell enden sie in einer Einigung.
TURNS = {
    "payout_missing": (
        "Ich verstehe, dass die Wartezeit Sie belastet. Was wurde Ihnen zuletzt zur Auszahlung mitgeteilt?",
        "Haben Sie einen Brief oder eine Nachricht zu den benötigten Unterlagen erhalten?",
        "Ich sende Ihnen das Formular zu und melde mich morgen bis 12 Uhr mit einem Zwischenstand. "
        "Einen Auszahlungstermin kann ich noch nicht bestätigen. Passt das für Sie?",
    ),
    "bereavement": (
        "Das tut mir leid. Nehmen Sie sich die Zeit, die Sie brauchen.",
        "Was würde Ihnen im Moment helfen?",
        "Ich sende Ihnen eine kurze Übersicht und melde mich morgen bei Ihnen. Passt das für Sie?",
    ),
    "missing_followup": (
        "Ich verstehe, dass die Wartezeit Sie belastet. An welche Adresse ging die letzte Nachricht?",
        "Ich prüfe Ihre Adresse und melde mich morgen bis 12 Uhr mit einem Zwischenstand. Passt das für Sie?",
    ),
    "bereavement_payout": (
        "Ihr Verlust tut mir leid. Ich verstehe, dass Sie die lange Wartezeit zusätzlich belastet.",
        "Was wurde Ihnen bisher zur Ursache der Verzögerung mitgeteilt?",
        "Ich kläre die Zuordnung intern und rufe Sie morgen bis 12 Uhr zurück. Passt das für Sie?",
    ),
    "beneficiary_change": (
        "Ich verstehe, dass Sie das in Ruhe klären möchten. Was steht im Vertrag zum Bezugsrecht?",
        "Sie können die Änderung schriftlich erklären. Ich sende Ihnen das Formular. "
        "Was wäre für Sie danach der erste Schritt?",
    ),
    # Richter und Engel: führen mit dem lokalen Beispielmodell zur Einigung.
    "bu_rejection": (
        "Ich verstehe Ihren Ärger. Warum wurde Ihr Antrag laut Brief abgelehnt?",
        "Einfach gesagt: Eine frühere Behandlung fehlte im Antrag. Sie können Widerspruch einlegen "
        "oder sich an den Ombudsmann wenden. Ist das für Sie in Ordnung?",
    ),
    "suspected_fraud": (
        "Ich verstehe, dass Sie auf die Auszahlung warten. Welche Unterlagen haben Sie bereits eingereicht?",
        "Diese Prüfung ist bei jedem Fall Standard. Bitte senden Sie uns einen ärztlichen Bericht, einen "
        "Polizeibericht und eine beglaubigte Sterbeurkunde. Ist das in Ordnung für Sie?",
    ),
    "beneficiary_unmarried_partner": (
        "Guten Tag, hier ist Anna. Ich gehe Ihre Frage gern noch einmal durch. Was steht im Vertrag zum Bezugsrecht?",
        "Ich sende Ihnen das Formular. Die Änderung reichen Sie schriftlich ein. "
        "Ich kläre die Vertragsvoraussetzungen zur fehlenden Heirat.",
    ),
    "beneficiary_children": (
        "Guten Tag, hier ist Anna. Ich nehme Ihre Sorge ernst. Was steht im Vertrag zum Bezugsrecht?",
        "Ich sende Ihnen das Formular. Wir brauchen die Änderung schriftlich. "
        "Ich prüfe, ob eine Benachrichtigung nötig ist.",
    ),
    "benefit_business_partner": (
        "Guten Tag, hier ist Anna. Welche Todesfallnachweise liegen bereits vor?",
        "Ich prüfe, welche Nachweise offen sind. Ich leite den Vorgang an die Leistungsabteilung weiter.",
    ),
    "benefit_bereavement_review": (
        "Guten Tag, hier ist Anna. Mein Beileid. Welche Nachweise zum Todesfall liegen vor?",
        "Ich sende Ihnen eine Übersicht der noch benötigten Nachweise. Wir gleichen die Angaben in der Prüfung ab.",
    ),
    "benefit_identification": (
        "Guten Tag, mein Name ist Anna Berger. Mein Beileid. Was fehlt laut Ihrem Schreiben noch?",
        "Die Identifizierung ist ein regulärer Prüfschritt. Ich sende Ihnen den Link für Video-Ident. "
        "Ich melde mich morgen mit einem Zwischenstand.",
    ),
    "benefit_inheritance": (
        "Guten Tag, ich bin Anna Berger. An welche Adresse ging das Schreiben zum Erbnachweis?",
        "Ich gleiche Ihre Adresse und E-Mail ab. Über meineAllianz können Sie das eröffnete Testament hochladen. "
        "Ob es genügt, prüft die Leistungsabteilung. Ich melde mich morgen mit einem Zwischenstand.",
    ),
    "bu_rejection_assessment": (
        "Guten Tag, ich bin Anna Berger. Sie stören nicht. Was steht im Gutachten?",
        "Sie können Widerspruch mit neuen Befunden einlegen. Zusätzlich können Sie sich an den Ombudsmann wenden. "
        "Ich fasse das gern schriftlich für Sie zusammen.",
    ),
    "bu_rejection_intermediary": (
        "Guten Tag, mein vollständiger Name ist Anna Berger. Was steht im Schreiben zum Ablehnungsgrund?",
        "Was hat der Vermittler damals zum Antrag gesagt?",
        "Ich dokumentiere Ihre Aussage und leite sie an die Leistungsabteilung weiter. "
        "Sie können Widerspruch einlegen und den Ombudsmann kontaktieren.",
    ),
    "household_cookie_jar": (
        "Guten Tag, hier ist Anna Berger. Das tut mir leid mit Ihrer Keksdose. Wie ist der Einbrecher denn reingekommen?",
        "Ich nehme den Schaden jetzt auf und leite die Meldung an die Schadenabteilung weiter. Bitte erstatten Sie "
        "Anzeige bei der Polizei und schicken Sie uns eine Liste der gestohlenen Sachen. Ob die Hausratversicherung "
        "zahlt, prüft die Schadenabteilung. Ich melde mich morgen mit einem Zwischenstand.",
    ),
}


def demo(customer: CustomerAgent, scenario_id: str) -> None:
    """Spielt einen Fall Runde für Runde durch, beendet ihn und verwirft die Sitzung danach."""
    orchestrator = Orchestrator(customer)
    view = orchestrator.start_session(
        contract_version=CONTRACT_VERSION, request_id="demo-start",
        scenario_id=scenario_id, difficulty_preset="medium", usage_mode="anonymous",
        training_mode="training", coach_enabled=False, profile_id=None, consent_to_store=False,
    )
    session_id = view["session_id"]
    print(f"Fall: {view['scenario_id']} ({view['difficulty']['preset']})")
    for number, text in enumerate(TURNS[scenario_id], 1):
        view = orchestrator.submit_turn(
            session_id, expected_version=view["version"], request_id=f"demo-turn-{number}", text=text,
        )
        print(f"Service: {view['messages'][-2]['text']}")
        print(f"Kunde: {view['messages'][-1]['text']}")
        if view["status"] != "active":
            break
    if view["status"] == "active":
        view = orchestrator.end_conversation(
            session_id, expected_version=view["version"], request_id="demo-finish", action="finish",
        )
    snapshot = orchestrator.get_completed_snapshot(session_id)
    print(f"Abschluss: {view['end_reason']} | Snapshot: {snapshot.snapshot_version} | "
          f"Nachrichten: {len(snapshot.messages)} | Feedback: {view['feedback_status']}")
    orchestrator.discard_session(session_id)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scenario", choices=TURNS, default="payout_missing")
    parser.add_argument("--live", action="store_true", help="Konfigurierten Anbieter mit synthetischen Beiträgen verwenden")
    args = parser.parse_args()
    try:
        agent = CustomerAgent.from_environment() if args.live else CustomerAgent(ExampleCustomerModel())
        print("Modus:", selected_provider().provider_name if args.live else "Lokales Beispielmodell")
        demo(agent, args.scenario)
    except SessionError as exc:
        parser.exit(1, f"{exc.code}: {exc.message}\n")
