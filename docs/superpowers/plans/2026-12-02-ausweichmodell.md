# Ausweichmodell Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Jede Blablador-Anfrage versucht zuerst `alias-fast` mit kurzem Zeitlimit und weicht bei Fehler automatisch auf `alias-qwen38-quick` aus.

**Architecture:** `llm_client.py` bekommt ein optionales Modell für `Blablador`, eine Hülle `FallbackModel` (gleiche `antwort`-Schnittstelle wie `Modell`) und die Fabrik `blablador_model`. `core_factory.py` und `CustomerAgent.from_environment` bauen ihre Modelle über diese Fabrik. Vertrag, Orchestrator, Kunden- und Bewertungslogik bleiben unverändert.

**Tech Stack:** Python 3.10+, `urllib`, `logging`, `unittest`.

**Spec:** `docs/superpowers/specs/2026-12-02-ausweichmodell-design.md`

## Global Constraints

- Hauptmodell `BLABLADOR_MODEL` (Standard `alias-fast`), Ausweich `BLABLADOR_FALLBACK_MODEL` (Standard `alias-qwen38-quick`; leer → kein Ausweich).
- Zeitlimits: Kunde Haupt 8 s / Ausweich 30 s; Bewertung Haupt 40 s / Ausweich 90 s.
- Ausgewichen wird bei jedem `Modellfehler` (inkl. `Modellausgabefehler`), genau einmal, ohne Schleife.
- Bestehende Aufrufe `Blablador(key, timeout=…)` bleiben gültig.
- Kommentare mit Autorenangabe (`Autor: Lucas (A)`); Tests ohne Netz (`patch("llm_client.urlopen")` bzw. Stub-Modelle).
- Tests in `ISE_Telefontraining_B/`: `python -m unittest discover -q`.

## Review Focus

1. **Ausweich gleich Hauptmodell** (`BLABLADOR_FALLBACK_MODEL=alias-fast`): kein doppelter Aufruf desselben hängenden Modells → `blablador_model` liefert dann nur `Blablador`. → Test in Task 1.
2. **Leerzeichen in der Variablen** (`" alias-qwen38-quick "`, `"  "`): wird getrimmt; nur Leerzeichen gilt als abgeschaltet. → Test in Task 1.
3. **Protokoll beim Ausweichen** darf keine Gesprächsdaten enthalten (Servicebeiträge sind Nutzereingaben): nur Rolle und Fehlerart. → Test in Task 1.
4. **Fehler, der kein `Modellfehler` ist** (Programmierfehler im Hauptmodell): wird nicht verschluckt, sondern weitergereicht. → Test in Task 1.
5. **`demo_v03.py --live`** nutzt ebenfalls das Ausweichmodell (über `from_environment`). → Test in Task 2.

---

### Task 1: Ausweichmodell in `llm_client.py`

**Files:**
- Modify: `ISE_Telefontraining_B/llm_client.py`
- Create: `ISE_Telefontraining_B/test_llm_client.py`

**Interfaces:**
- Produces:
  - `Blablador(api_key: str, *, timeout: float = 25, model: str | None = None)`; Attribut `modellname` (Argument, sonst `BLABLADOR_MODEL`, sonst `alias-fast`), `timeout`.
  - `FALLBACK_MODEL_DEFAULT = "alias-qwen38-quick"`
  - `class FallbackModel` mit `__init__(self, primary: Modell, fallback: Modell)`, Attributen `primary`, `fallback`, Methode `antwort(self, rolle: str, auftrag: str, daten: dict) -> str`.
  - `blablador_model(api_key: str, *, primary_timeout: float, fallback_timeout: float) -> Modell`

- [ ] **Step 1: Write the failing tests** in `test_llm_client.py` (Umgebung je Test isolieren: `BLABLADOR_MODEL` und `BLABLADOR_FALLBACK_MODEL` entfernen):
  - `test_blablador_modell_aus_argument`: `Blablador("k", model="x").modellname == "x"`; mit gepatchtem `urlopen` enthält der Body `"model": "x"`.
  - `test_blablador_modell_aus_umgebung`: ohne Argument, `BLABLADOR_MODEL="y"` → `modellname == "y"`; ohne beides → `"alias-fast"`.
  - `test_hauptmodell_antwortet_ohne_ausweich`: Stub-Haupt liefert `"A"`, Stub-Ausweich zählt Aufrufe → Ergebnis `"A"`, Ausweich 0 Aufrufe.
  - `test_zeitueberschreitung_weicht_aus`: Haupt wirft `Modellfehler("Zeit")` → Ergebnis vom Ausweich, gleiche Argumente.
  - `test_unbrauchbare_ausgabe_weicht_aus`: Haupt wirft `Modellausgabefehler` → Ergebnis vom Ausweich.
  - `test_beide_scheitern_fehler_des_ausweichs`: beide werfen; ankommender Fehler ist der des Ausweichmodells.
  - `test_anderer_fehler_wird_nicht_verschluckt`: Haupt wirft `KeyError` → `KeyError`, Ausweich nicht aufgerufen. *(Review Focus 4)*
  - `test_protokoll_ohne_gespraechsdaten`: `assertLogs("llm_client", "WARNING")` beim Ausweichen; Log enthält `"Kunde"`, aber nicht den Text aus `daten` (z. B. `"geheimer Servicebeitrag"`). *(Review Focus 3)*
  - `test_fabrik_standard`: `blablador_model("k", primary_timeout=8, fallback_timeout=30)` → `FallbackModel`; `primary.modellname == "alias-fast"`, `primary.timeout == 8`, `fallback.modellname == "alias-qwen38-quick"`, `fallback.timeout == 30`.
  - `test_fabrik_ohne_ausweich`: `BLABLADOR_FALLBACK_MODEL="  "` → Ergebnis ist `Blablador` mit `timeout == 8`. *(Review Focus 2)*
  - `test_fabrik_trimmt_variable`: `BLABLADOR_FALLBACK_MODEL=" alias-large "` → `fallback.modellname == "alias-large"`. *(Review Focus 2)*
  - `test_fabrik_gleiches_modell_kein_ausweich`: `BLABLADOR_MODEL="alias-fast"`, `BLABLADOR_FALLBACK_MODEL="alias-fast"` → nur `Blablador`. *(Review Focus 1)*

- [ ] **Step 2: Run** `python -m unittest test_llm_client -v` → FAIL (`ImportError`/`TypeError` für `model`, `FallbackModel`, `blablador_model`).

- [ ] **Step 3: Implement** in `llm_client.py`: `model`-Parameter in `Blablador.__init__`; `FallbackModel` fängt nur `Modellfehler`, loggt `logging.getLogger(__name__).warning("Ausweichmodell für %s nach %s", rolle, type(exc).__name__)`; `blablador_model` liest und trimmt beide Variablen. Modulkommentar und Autorenangabe ergänzen.

- [ ] **Step 4: Run** `python -m unittest test_llm_client -v` → PASS; `python -m unittest discover -q` → alle grün.

- [ ] **Step 5: Commit** `llm_client.py`, `test_llm_client.py` — „Ausweichmodell für Blablador in llm_client“.

---

### Task 2: Verwendung in `core_factory.py` und `CustomerAgent.from_environment`

**Files:**
- Modify: `ISE_Telefontraining_B/core_factory.py` (Konstanten, `build_blablador_core`)
- Modify: `ISE_Telefontraining_B/customer_v03.py` (`CustomerAgent.from_environment`)
- Modify: `ISE_Telefontraining_B/test_core_factory.py`, `ISE_Telefontraining_B/test_v03.py:225`
- Modify: `docs/DECISIONS.md`, `docs/PROGRESS.md`, `.github/CODEOWNERS` (`test_llm_client.py` → A + B)

**Interfaces:**
- Consumes: `blablador_model`, `FallbackModel`, `Blablador` aus Task 1.
- Produces: `core_factory.CUSTOMER_TIMEOUT_S = 8`, `CUSTOMER_FALLBACK_TIMEOUT_S = 30`, `EVALUATION_TIMEOUT_S = 40`, `EVALUATION_FALLBACK_TIMEOUT_S = 90`.

- [ ] **Step 1: Tests anpassen bzw. schreiben (failing)**
  - `test_core_factory.test_live_kunde_und_bewertung_mit_eigenen_zeitlimits`: Kunde und Bewertung sind `FallbackModel`; Kunde `primary.timeout == 8`, `fallback.timeout == 30`; Bewertung `primary.timeout == 40`, `fallback.timeout == 90`.
  - `test_core_factory.test_gespraechskern_nutzt_lokales_kundenmodell`: Bewertung ist `FallbackModel` (statt `Blablador`).
  - `test_v03.test_live_adapter_sends_only_customer_context`: erwartetes Zeitlimit des ersten Aufrufs `8` statt `30`; `"model": "fixture-model"` bleibt (Hauptmodell aus `BLABLADOR_MODEL`).
  - neu `test_v03.test_from_environment_nutzt_ausweichmodell`: mit `BLABLADOR_API_KEY="k"` ist `CustomerAgent.from_environment().model` ein `FallbackModel`. *(Review Focus 5)*

- [ ] **Step 2: Run** `python -m unittest test_core_factory test_v03 -v` → die geänderten/neuen Tests FAIL.

- [ ] **Step 3: Implement**: Konstanten in `core_factory.py`; `build_blablador_core` baut Kunde (nur bei `live_customer`) und Bewertung mit `blablador_model(api_key, primary_timeout=…, fallback_timeout=…)`; `from_environment` nutzt `blablador_model(key, primary_timeout=8, fallback_timeout=30)` (Werte aus `core_factory` nicht importieren, um keinen Importzyklus zu bauen – Kommentar mit Verweis).

- [ ] **Step 4: Run** `python -m unittest discover -q` → alle grün.

- [ ] **Step 5: Doku**: `docs/DECISIONS.md` Eintrag „Ausweichmodell `alias-fast` → `alias-qwen38-quick`“ mit Messwerten aus dem Entwurf; `docs/PROGRESS.md` Stand und Tests; CODEOWNERS ergänzen.

- [ ] **Step 6: Commit** — „Ausweichmodell in Kern-Zusammenbau und Live-Demo nutzen“.

- [ ] **Step 7 (manuell, Lucas im Terminal-Panel)**: `demo_v03.py --live` für `payout_missing` und `bereavement`; Erwartung: keine gescheiterte Runde; Zeiten und Ausweich-Warnungen notieren.
