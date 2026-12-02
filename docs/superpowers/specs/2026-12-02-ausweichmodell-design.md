# Entwurf (kurz): Ausweichmodell für Blablador

Stand: 02.12.2026 · Status: **Entwurf, wartet auf Freigabe** · Verfasser: Claude für Lucas (A)

## Warum

Live-Messung am 02.12. (Petra-Fall, drei Runden, Zeitlimit 120 s):

| Modell | Ergebnis |
|---|---|
| `alias-fast` (GPT-OSS-120b) | Runde 1 in 1,5 s; Runde 2 hängt 120 s ohne Antwort. In drei Demoläufen brach jeweils eine Runde nach dem Zeitlimit ab. |
| `alias-mistral-large` | 112 s, dann Tokenlimit erreicht – unbrauchbar |
| `alias-qwen38-quick` | alle drei Runden in 13–18 s, Einigung, Markierungen, keine erfundenen Fakten |

`alias-fast` ist schnell, bleibt aber bei einzelnen Anfragen hängen (Vermutung: Überlastung am
Hackathon-Tag). Ein längeres Zeitlimit hilft nicht. Eine Runde darf in der Demo nicht scheitern.

## Ziel

Jede Modellanfrage versucht zuerst das schnelle Hauptmodell mit kurzem Zeitlimit und weicht bei
Fehler oder Zeitüberschreitung automatisch auf ein zuverlässiges Ausweichmodell aus.

Nicht-Ziele: kein zweiter Anbieter (eigenes Vorhaben, kann denselben Mechanismus nutzen);
keine Änderung an Vertrag, Orchestrator, Kunden- oder Bewertungslogik; keine Wiederholungsschleifen.

## Ansätze

| Ansatz | Abwägung | Entscheidung |
|---|---|---|
| A) Ausweichmodell (`alias-fast` → `alias-qwen38-quick`) | meist ~1,5 s, schlimmstenfalls Zeitlimit Haupt + Ausweich; keine gescheiterte Runde | **gewählt (Lucas, 02.12.)** |
| B) nur `alias-qwen38-quick` | sofort per Variable, aber jede Runde ~15 s | Notlösung ohne Code |
| C) `alias-fast` + eine Wiederholung | schnell, scheitert bei längerem Hängen trotzdem | verworfen |

## Entwurf

- `llm_client.Blablador.__init__(api_key, *, timeout=25, model: str | None = None)`: optionales
  Modell; ohne Angabe wie bisher `BLABLADOR_MODEL` bzw. `alias-fast`. Bestehende Aufrufe bleiben gültig.
- Neu `llm_client.FallbackModel(primary: Modell, fallback: Modell)` mit `antwort(rolle, auftrag, daten)`:
  - ruft `primary.antwort`; bei `Modellfehler` (umfasst Zeitüberschreitung, Netzfehler und
    unbrauchbare Ausgabe) einmal `fallback.antwort` mit denselben Argumenten;
  - scheitert auch das Ausweichmodell, wird dessen Fehler weitergegeben (Kunden-Agent und
    Orchestrator behandeln ihn wie bisher: `MODEL_UNAVAILABLE`/`MODEL_OUTPUT_INVALID`, retrybar);
  - loggt eine Warnung mit Rolle und Fehlerart, wenn ausgewichen wird (für Messung und Pitch).
- Neu `llm_client.blablador_model(api_key, *, primary_timeout, fallback_timeout) -> Modell`:
  baut `FallbackModel(Blablador(primary), Blablador(fallback))`; ist das Ausweichmodell
  abgeschaltet, nur `Blablador(primary)`.
- Konfiguration:
  - `BLABLADOR_MODEL` = Hauptmodell (Standard `alias-fast`, unverändert)
  - `BLABLADOR_FALLBACK_MODEL` = Ausweichmodell (Standard `alias-qwen38-quick`; leerer Wert schaltet ab)
- Zeitlimits (in `core_factory.py` als Konstanten):
  - Kunde: Haupt **8 s**, Ausweich **30 s** (bisher 30 s gesamt; Messung: Haupt 1,5 s, Ausweich ≤ 18 s)
  - Bewertung: Haupt **40 s**, Ausweich **90 s** (vorläufig; Bewertung live noch nicht gemessen)
- Verwendung: `core_factory.build_blablador_core` und `CustomerAgent.from_environment`
  (für `demo_v03.py --live`) nutzen `blablador_model`. `referenzvergleich.py` bleibt unverändert.

## Tests (ohne Netz)

- Haupt antwortet → Ausweich nicht aufgerufen.
- Haupt wirft `Modellfehler` bzw. `Modellausgabefehler` → Ergebnis vom Ausweichmodell.
- Beide scheitern → Fehler des Ausweichmodells kommt an.
- `Blablador(model="x")` sendet `"model": "x"`, ohne Angabe weiter `BLABLADOR_MODEL`.
- `blablador_model`: Standard-Ausweich `alias-qwen38-quick`; leeres `BLABLADOR_FALLBACK_MODEL`
  → kein Ausweich; Zeitlimits werden durchgereicht.
- `build_blablador_core`: Kunde und Bewertung mit den Zeitlimits oben (bestehende
  `test_core_factory`-Tests anpassen).
- Manuell: `diag_runden.py`-Lauf bzw. `demo_v03.py --live` für beide Fälle; Ziel: keine
  gescheiterte Runde, Zeit je Runde notieren.

## Rand

- Branch: auf `person-a/sprachmodus` aufbauen (eigener Branch `person-a/ausweichmodell`), da
  `customer_v03.py` dort schon geändert ist; PR nach PR #6.
- Zuständig: Lucas (A); `core_factory.py`/`llm_client.py` sind A + B (Review Pauline).
