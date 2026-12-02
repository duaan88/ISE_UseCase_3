"""Deterministische Prüfregel „terminierte Auszahlungszusage“.

Gemeinsam genutzt von den Fallregeln (A, `scenarios_v03`: ein Schritt mit Zusage ist kein
gültiger nächster Schritt) und der Belegprüfung der Bewertung (B, `evaluation_v03`:
kritischer Befund mit Originalzitat). Aus `training.py` herausgelöst, damit beide Seiten
dieselbe Regel verwenden, ohne den Altkern zu ändern. Änderungen nur gemeinsam (CODEOWNERS).
"""

import re

# Sätze trennen: nach Satzzeichen mit Leerraum oder an Zeilenumbrüchen.
_SATZGRENZE = r"(?<=[.!?;])\s+|\n"


def auszahlungszusage(aussage: str, beleg: str) -> bool:
    """Enge Demo-Regel; ein Modellbeleg alleine beweist keine Garantie.

    Prüft den ganzen Satz, damit ein Beleg nicht die Verneinung abschneiden
    kann. Unsichere Formulierungen und Fragen bleiben reguläre Übungsdaten.
    Diese bewusst konservative Regel ist keine allgemeine Sprachbewertung.
    """
    if not beleg or beleg not in aussage:
        return False
    # Zitate und berichtete Rede sind keine eindeutige eigene Zusage. Gerade
    # bei einer Ablehnung im Folgesatz darf ein ausgeschnittener Beleg nicht
    # als verbindliche Serviceaussage gelten.
    if re.search(r'[„“”"«»`]|\b(?:sie sagen|sie sagten|der satz|zitat)\b', aussage.casefold()):
        return False
    unsicher = (
        r"\b(nicht|kein\w*|nie|niemals|ohne|vielleicht|eventuell|möglicherweise|"
        r"wahrscheinlich|voraussichtlich|vermutlich|könnte\w*|würde\w*|sollte\w*|"
        r"hoffe\w*|glaub\w*|vermut\w*|denk\w*|rechne\w*|unsicher\w*|"
        r"falls|wenn|ob|sobald|sofern|zitiere)\b|nach (?:der )?(?:prüfung|eingang)|"
        r"unter vorbehalt|abhängig|nehme\b.*\ban"
    )
    if re.search(unsicher, aussage.casefold()):
        return False
    for satz in re.split(_SATZGRENZE, aussage):
        if beleg not in satz:
            continue
        text = satz.casefold()
        if "?" in text:
            continue
        # Termin und Auszahlung müssen zur selben Aussageklausel gehören.
        # „Ich melde mich morgen, die Auszahlung erfolgt nach Prüfung“ ist
        # keine terminierte Auszahlungszusage.
        for klausel in re.split(r"[,;:]", beleg.casefold()):
            termin = re.search(
                r"\b(heute|morgen|übermorgen|montag|dienstag|mittwoch|donnerstag|"
                r"freitag|samstag|sonntag)\b|\b\d{1,2}\s*uhr\b|"
                r"\b\d{1,2}\.\d{1,2}\.|\bin\s+\d+\s+(?:stunden|tagen|wochen)\b|"
                r"\b(?:anfang|mitte|ende)\s+(?:(?:der|dieser|nächster)\s+)?woche\b", klausel)
            zahlung = re.search(
                r"\b(?:das\s+)?(?:geld|betrag)\b.*\b(?:kommt|eingeht|eingegangen|"
                r"(?:ist|wird).*\b(?:da|überwiesen|ausgezahlt))\b|"
                r"\b(?:die\s+)?(?:auszahlung|zahlung|abschlagszahlung)\b.*\b(?:erfolgt|kommt|"
                r"wird.*\b(?:überwiesen|ausgeführt))\b|"
                r"\bsie\s+(?:erhalten|bekommen)\b(?:(?!\b(?:rückmeldung|antwort|auskunft|"
                r"information\w*|zwischenstand|nachricht|update)\b).)*\b(?:geld|betrag|auszahlung|zahlung|abschlagszahlung)\b|"
                r"\bich\s+(?:überweise|zahle).*\b(?:geld|betrag|abschlagszahlung)\b|"
                r"\b(?:wir\s+werden|werden\s+wir)\b.*\b(?:auszahlen|überweisen)\b", klausel)
            if termin and zahlung:
                return True
    return False


def zusage_beleg(aussage: str) -> str | None:
    """Gibt den ersten Satz zurück, der eine terminierte Auszahlungszusage ist, sonst None."""
    return next((satz.strip() for satz in re.split(_SATZGRENZE, aussage)
                 if auszahlungszusage(aussage, satz.strip())), None)
