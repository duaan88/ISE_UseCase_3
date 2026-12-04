"""Anzeigedaten der Fälle für das überarbeitete Figma-Design.

Enthält nur fiktive, synthetische Daten:
- SZENARIO_GRUPPEN: Varianten (Personas) je Szenario-Karte (Figma 06 „+N Personas“).
- TRAININGSFOKUS: Trainingsfokus der Karte (Lesehilfe „Szenario-Daten“), FOKUS_KURZ: Chip im Briefing (Figma 08).
- MEINE_ALLIANZ_ANGEBOT: passendes meineAllianz-Angebot je Karte (Leitfaden-Schritt 5, „Szenario-Daten“).
- PERSONENAKTEN: Stammdaten, Vertrag, Vorgang und meineAllianz-Status (Figma 13/13d/14d).
  Der Kunden-Agent bekommt die eigenen Kontaktdaten (`eigene_stammdaten`), damit Akte und
  Gespräch dieselben Angaben nennen.
- STIMMUNG: Stimmungswort zur internen Ärgerstufe 1–5 (Figma 13 Stimmungs-Chip, 19 Stimmungsverlauf).
  Die Stufe selbst wird nie angezeigt (Lesehilfe „Szenario-Daten“).

Keine Fachlogik: Ablauf, Hinweisfreigabe und Bewertung bleiben in Orchestrator und Agenten.
"""

# Hauptfall der Karte → Varianten, die beim Start zufällig gewählt werden können (Hauptfall eingeschlossen).
SZENARIO_GRUPPEN: dict[str, tuple[str, ...]] = {
    "bereavement_payout": ("bereavement_payout", "benefit_bereavement_review", "benefit_identification",
                           "benefit_inheritance"),
    "bu_rejection": ("bu_rejection", "bu_rejection_assessment", "bu_rejection_intermediary"),
    "beneficiary_change": ("beneficiary_change", "beneficiary_unmarried_partner", "beneficiary_children"),
    "suspected_fraud": ("suspected_fraud", "benefit_business_partner"),
    "household_cookie_jar": ("household_cookie_jar",),
}

# Karten, deren Start immer mit dem Hauptfall beginnt (Teamentscheidung 04.12.: „Auszahlung nach
# Todesfall“ startet stets mit Claudia Meier wie im Figma; weitere Personas über „Neu generieren“).
START_MIT_HAUPTFALL: frozenset[str] = frozenset({"bereavement_payout"})

# Trainingsfokus je Szenario-Karte (Figma „Szenario-Daten“, Spalte Trainingsfokus) und Dauer (Figma 06).
TRAININGSFOKUS: dict[str, tuple[str, int]] = {
    "bereavement_payout": ("Mitgefühl bei Trauer zeigen und einen konkreten Lösungsweg finden: Status prüfen, "
                           "intern eskalieren, Zwischenlösung anbieten.", 10),
    "bu_rejection": ("Deeskalieren und die Ablehnung einfach erklären. Optionen aufzeigen: Widerspruch, "
                     "Ombudsmann.", 10),
    "beneficiary_change": ("Geduldig und einfach erklären: widerrufliches und unwiderrufliches Bezugsrecht, "
                           "Schritt für Schritt.", 12),
    "suspected_fraud": ("Professionelle Distanz halten, Prüfschritte sachlich erklären, keine voreiligen "
                        "Zusagen machen.", 8),
    "household_cookie_jar": ("Freundlich bleiben, den Hergang klären und keine Leistung zusagen, bevor der "
                             "Schaden geprüft ist.", 8),
}

# Kurzform des Fokus für den Chip „Fokus: …“ im Briefing (Figma 08, Stand 04.12.). Nur die Auszahlung
# ist im Figma belegt („Empathie, Deeskalation“); die übrigen sind vorläufig aus der Spalte
# Trainingsfokus der „Szenario-Daten“ verdichtet.
FOKUS_KURZ: dict[str, str] = {
    "bereavement_payout": "Empathie, Deeskalation",
    "bu_rejection": "Deeskalation, Fachliche Klarheit",
    "beneficiary_change": "Geduld, Fachliche Klarheit",
    "suspected_fraud": "Professionelle Distanz, Sachlichkeit",
    "household_cookie_jar": "Freundlichkeit, Hergang klären",
}

# Passendes meineAllianz-Angebot je Szenario-Karte (Leitfaden-Schritt 5; Figma „Szenario-Daten“,
# Spalte „meineAllianz anbieten“): (Bereich für den Knopf in der Akte, Nutzen für die Kundin bzw. den Kunden).
# Die Keksdose steht nicht im Figma; ihr Angebot ist vorläufig.
MEINE_ALLIANZ_ANGEBOT: dict[str, tuple[str, str]] = {
    "bereavement_payout": ("Postfach", "Rückmeldungen und Bescheide direkt erhalten, ohne erneut anrufen zu müssen"),
    "bu_rejection": ("Meine Verträge", "Versicherte Leistungen und Vertragsdetails jederzeit selbst nachlesen"),
    "beneficiary_change": ("Vorsorge- & Nachlassplaner", "Vorsorge in Ruhe ordnen und wichtige Dokumente erstellen"),
    "suspected_fraud": ("Postfach", "Fehlende Unterlagen sicher übermitteln"),
    "household_cookie_jar": ("Postfach", "Schadensunterlagen und Fotos sicher übermitteln"),
}


def meine_allianz_angebot(scenario_id: str) -> dict | None:
    """meineAllianz-Angebot der Szenario-Karte als `{"label", "benefit"}` (Varianten erben das der Karte)."""
    angebot = MEINE_ALLIANZ_ANGEBOT.get(gruppe(scenario_id))
    return {"label": angebot[0], "benefit": angebot[1]} if angebot else None

# Stimmungswörter je Ärgerstufe; Trauerfälle mit eigenen Wörtern (Figma 13 „Besorgt“, 13b „Traurig“).
_STIMMUNG = {1: "Ruhig", 2: "Gefasst", 3: "Besorgt", 4: "Aufgebracht", 5: "Wütend"}
_STIMMUNG_TRAUER = {1: "Gefasst", 2: "Traurig", 3: "Besorgt", 4: "Verzweifelt", 5: "Aufgelöst"}
_TRAUERFAELLE = {"bereavement_payout", "benefit_bereavement_review", "benefit_identification",
                 "benefit_inheritance"}


def stimmung(scenario_id: str, aerger: int) -> str:
    """Stimmungswort zur Ärgerstufe 1–5 (Werte außerhalb werden begrenzt)."""
    stufe = min(5, max(1, aerger))
    return (_STIMMUNG_TRAUER if scenario_id in _TRAUERFAELLE else _STIMMUNG)[stufe]


def _akte(name, geboren, mobil, email, email_auf_nachfrage, anschrift, rolle,
          vertrag, produkt, summe, versicherte_person, vorgang, status, seit, meine_allianz,
          anschrift_auf_nachfrage=None) -> dict:
    """Personenakte in der Struktur von Figma 13d. `email`/`anschrift` None = in der Akte nicht hinterlegt."""
    return {
        "kontakt": {"name": name, "geburtsdatum": geboren, "mobil": mobil, "email": email,
                    "anschrift": anschrift, "rolle": rolle},
        # Nur für den Kunden-Agenten: Angaben, die in der Akte fehlen und die die Person auf
        # Nachfrage nennt (Figma 13d „Erst fehlende Angaben ergänzen“).
        "auf_nachfrage": {key: value for key, value in
                          (("email", email_auf_nachfrage), ("anschrift", anschrift_auf_nachfrage)) if value},
        "vertrag": {"nummer": vertrag, "produkt": produkt, "summe": summe, "versicherte_person": versicherte_person},
        "vorgang": {"titel": vorgang, "status": status, "seit": seit},
        "meine_allianz": meine_allianz,
    }


# Fiktive Akten; Summen und Vertragsnummern stimmen mit den Fakten in scenarios_v03 überein.
PERSONENAKTEN: dict[str, dict] = {
    "bereavement_payout": _akte(
        "Claudia Meier", "14.03.1968", "+49 171 234 5678", None, "claudia.meier@beispiel.de",
        "Lindenweg 4, 70173 Stuttgart", "Bezugsberechtigte", "LV 1004-5583",
        "Kapitalbildende Lebensversicherung", "120.000 €", "Werner Meier †",
        "Leistungsfall Tod", "In Prüfung", "vor 8 Wochen", False),
    "bu_rejection": _akte(
        "Thomas Richter", "22.09.1984", "+49 160 552 1934", "t.richter@beispiel.de", None,
        "Am Kanal 17, 28195 Bremen", "Versicherungsnehmer", "LV 2011-4471",
        "Lebensversicherung mit BU-Zusatz", "1.500 € BU-Rente/Monat", "Thomas Richter",
        "BU-Leistungsantrag", "Abgelehnt", "vor 3 Wochen", True),
    "beneficiary_change": _akte(
        "Heinrich Braun", "02.11.1955", "+49 151 778 2210", None, None,
        "Gartenstraße 12, 34117 Kassel", "Versicherungsnehmer", "LV 1998-0612",
        "Risikolebensversicherung", "60.000 €", "Heinrich Braun",
        "Änderung Bezugsrecht", "Neu", "heute", False),
    "suspected_fraud": _akte(
        "Markus Engel", "07.06.1981", "+49 176 409 8813", "m.engel@beispiel.de", None,
        "Rheinallee 88, 55116 Mainz", "Bezugsberechtigter", "LV 2019-3307",
        "Risikolebensversicherung", "300.000 €", "Stefan Engel †",
        "Leistungsfall Tod (Ausland)", "In Prüfung", "vor 5 Wochen", False),
    "beneficiary_unmarried_partner": _akte(
        "Laura Fischer", "19.08.1998", "+49 157 301 6624", "laura.fischer@beispiel.de", None,
        "Hafenstraße 3, 20359 Hamburg", "Versicherungsnehmerin", "LV 2023-5180",
        "Risikolebensversicherung", "150.000 €", "Laura Fischer",
        "Änderung Bezugsrecht", "Neu", "heute", True),
    "beneficiary_children": _akte(
        "Julia Weber", "05.02.1987", "+49 162 884 1207", None, "julia.weber@beispiel.de",
        "Schillerplatz 9, 01069 Dresden", "Versicherungsnehmerin", "LV 2017-2296",
        "Risikolebensversicherung", "250.000 €", "Julia Weber",
        "Änderung Bezugsrecht", "Neu", "heute", False),
    "benefit_business_partner": _akte(
        "Andreas Schmitt", "30.04.1968", "+49 172 610 4459", "a.schmitt@beispiel.de", None,
        "Industriestraße 21, 90429 Nürnberg", "Bezugsberechtigter", "LV 2015-8842",
        "Risikolebensversicherung", "750.000 €", "Peter Wolf †",
        "Leistungsfall Tod", "In Prüfung", "vor 3 Wochen", True),
    "benefit_bereavement_review": _akte(
        "Sandra Keller", "11.12.1990", "+49 159 237 5508", None, "sandra.keller@beispiel.de",
        "Birkenweg 7, 79098 Freiburg", "Bezugsberechtigte", "LV 2020-1175",
        "Risikolebensversicherung", "350.000 €", "Michael Keller †",
        "Leistungsfall Tod", "Unterlagen fehlen", "vor 4 Wochen", False),
    "benefit_identification": _akte(
        "Bernd Krause", "23.01.1959", "+49 170 993 4120", "bernd.krause@beispiel.de", None,
        "Mühlenstraße 15, 48143 Münster", "Bezugsberechtigter", "LV 2207-1946",
        "Kapitalbildende Lebensversicherung", "85.000 €", "Renate Krause †",
        "Leistungsfall Tod", "Identifizierung offen", "vor 10 Wochen", False),
    "benefit_inheritance": _akte(
        "Daniel Hoffmann", "14.07.1992", "+49 155 618 7743", "d.hoffmann@beispiel.de", None,
        None, "Erbe", "LV 3310-7720",
        "Kapitalbildende Lebensversicherung", "45.000 €", "Wolfgang Hoffmann †",
        "Leistungsfall Tod", "Erbnachweis fehlt", "vor 7 Wochen", False,
        anschrift_auf_nachfrage="Bergstraße 2, 69117 Heidelberg"),
    "bu_rejection_assessment": _akte(
        "Julia Brandt", "28.03.1990", "+49 163 220 9817", None, "j.brandt@beispiel.de",
        "Lerchenweg 5, 30159 Hannover", "Versicherungsnehmerin", "LV 2016-6603",
        "Lebensversicherung mit BU-Zusatz", "1.200 € BU-Rente/Monat", "Julia Brandt",
        "BU-Leistungsantrag", "Abgelehnt nach Gutachten", "vor 2 Wochen", False),
    "bu_rejection_intermediary": _akte(
        "Martin Vogt", "09.10.1977", "+49 171 845 3062", "martin.vogt@beispiel.de", None,
        "Domstraße 30, 50668 Köln", "Versicherungsnehmer", "LV 2022-4418",
        "Lebensversicherung mit BU-Zusatz", "2.000 € BU-Rente/Monat", "Martin Vogt",
        "BU-Leistungsantrag", "Abgelehnt", "vor 10 Tagen", True),
    "household_cookie_jar": _akte(
        "Karl Krümel", "01.04.1969", "+49 123 456 7890", None, "kruemel@keksdose.beispiel",
        "Keksgasse 1, 12345 Krümelstadt", "Versicherungsnehmer", "HR 3000-1234",
        "Hausratversicherung", "25.000 €", "Hausrat Keksgasse 1",
        "Schadenmeldung Einbruch", "Neu", "heute", False),
}


def gruppe(scenario_id: str) -> str:
    """Szenario-Karte, zu der eine Variante gehört (ohne Zuordnung: die Variante selbst)."""
    return next((main for main, ids in SZENARIO_GRUPPEN.items() if scenario_id in ids), scenario_id)


def akte_fuer_oberflaeche(scenario_id: str) -> dict | None:
    """Personenakte ohne die nur für den Kunden-Agenten bestimmte E-Mail."""
    akte = PERSONENAKTEN.get(scenario_id)
    return {key: value for key, value in akte.items() if key != "auf_nachfrage"} if akte else None


def eigene_stammdaten(scenario_id: str) -> dict | None:
    """Kontaktdaten, die der Kunden-Agent über sich selbst kennt (nur auf Nachfrage nennen)."""
    akte = PERSONENAKTEN.get(scenario_id)
    if not akte:
        return None
    kontakt = {key: value for key, value in akte["kontakt"].items() if key != "rolle"}
    return {key: value or akte["auf_nachfrage"].get(key) for key, value in kontakt.items()}
