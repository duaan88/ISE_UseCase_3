# Kurzentwurf: Sprachmodus Stufe 2 – ElevenLabs-Stimme in der Web-App

Stand: 03.12.2026 · Status: **freigegeben (Lucas, 03.12.)** · Verfasser: Claude für Lucas (A)

## Absicht
Kundenantworten in der Web-App mit ausdrucksstarker Cloud-Stimme (Weinen, Seufzen, Ärger hörbar)
statt Browser-Stimme. Ziel ist eine glaubwürdige Live-Demo. Der Text bleibt immer sichtbar.

## Ziele, Nicht-Ziele, Anti-Ziele
- Ziel: Sprachausgabe über ElevenLabs (`voice.speak`, Eleven v3), eine Stimme je Fall.
- Nicht-Ziel: Spracherkennung über ElevenLabs (Browser-Erkennung läuft live, ist schneller, kostet keine Credits).
  Keine Änderung an `contract_v03.py`, Orchestrator oder Bewertung.
- Anti-Ziel: Die Demo hängt an der Stimme. Fehlt der Key oder antwortet ElevenLabs nicht, liest
  automatisch die Browser-Stimme (Stufe 1) vor. Keys nur im Backend, nie im Frontend.

## Rahmen und Messwerte
- Live-Test 03.12.: Kundenrunde (Blablador) 3–7 s; ElevenLabs-Testsatz etwa 3 s. Bis die Kundin zu
  hören ist also etwa 7–8 s. Bewusst in Kauf genommen (Entscheidung Lucas), obwohl CLAUDE.md Stufe 2
  nur bei 2–3 s Blablador-Antwortzeit vorsah.
- Kostenloser ElevenLabs-Tarif: Library-Stimmen sind über die API gesperrt (`paid_plan_required`).
  Daher Standardstimmen (premade), per Umgebungsvariable je Fall (siehe README/API.md).

## Ansätze
| Ansatz | Abwägung | Entscheidung |
|---|---|---|
| A) Audio-Endpunkt in der API-Schicht je Kundennachricht, Frontend spielt MP3 | Key bleibt im Backend; Text kommt aus der Sitzung (kein freier Text nach außen); Rückfall einfach | **gewählt** |
| B) Audio direkt in der Antwort von `turns` | Ändert die SessionView (Vertrag), verzögert auch den Text | verworfen |
| C) Frontend ruft ElevenLabs direkt | Key im Browser | verworfen (CLAUDE.md) |

## Entwurf
1. `api_v03.py`: `GET /api/v03/sessions/{session_id}/messages/{message_id}/speech` liest die Sitzung
   über den Orchestrator (`get_session`), nimmt den Text der Kundennachricht und gibt `voice.speak(...)`
   als `audio/mpeg` zurück. Keine Fachlogik. Fehler: unbekannte Sitzung → `SESSION_NOT_FOUND`;
   keine Kundennachricht mit dieser ID → `VALIDATION_ERROR`; keine Stimme → `VOICE_UNAVAILABLE` (503).
   `/options` meldet `cloud_voice: true|false` (Key gesetzt).
2. Frontend: `client.speechUrl(...)`; `speech.ts` bekommt `speakCloud(url, onDone, onFail)` über ein
   Audio-Element. `useVoice` nimmt optional eine URL-Funktion; ist sie gesetzt, wird zuerst die
   Cloud-Stimme versucht, bei Fehler die Browser-Stimme. Zustand „spricht“ bleibt gleich.
3. Tests: API-Tests mit nachgebildeter Stimme (kein Netz, keine Credits); Vitest für Rückfall.
4. Doku: `docs/API.md`, `PROGRESS.md`, `DECISIONS.md`.
