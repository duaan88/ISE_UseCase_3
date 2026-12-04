# Graph Report - ISE_UseCase_3  (2026-12-04)

## Corpus Check
- 176 files · ~195,493 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 5 file(s) not represented in the graph (top: (none) 4, .bat 1)

## Summary
- 2243 nodes · 4551 edges · 136 communities (114 shown, 22 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 430 edges (avg confidence: 0.92)
- Token cost: 758,953 input · 7,000 output

## Graph Freshness
- Built from commit: `6edaf740`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Deterministischer Python-Orchestrator (orchestrator_v03.py)
- MAS-Coding & CrewAI
- Backend-Prototyp mit simplem Frontend
- Double Diamond & UX-Tests
- Information Systems Engineering (Modul)
- Szenario-Engine & Kunden-Agent
- Innovation & Hemmnisse
- Kursablauf & Workshops
- Generative Modellarchitekturen
- Techstack Backend
- GenAI Ebenenmodell
- Design Thinking & Personas
- GenAI Risiken & Alignment
- Bewertung & Deliverables
- Generative artificial intelligence (Electronic Markets Fundamentals, Banh & Strobel 2023)
- Halluzination & Prompting
- Ergaenzende Erklaerungen zur Morphologischen Box
- TextFlowTests
- BISE-Forschungsagenda nach Departments (Table 2)
- Morphologische Box: Orchestrierungsspektrum GenAI-basierter Multi-Agentensysteme
- Soziotechnische GenAI-Sicht
- Agentenrolle & Architektur
- Execution constraints (Exclusive)
- _Session
- Participating agents (Partly exclusive)
- LernprofilTest
- System Insights
- ISE-Einordnung der Person-1-Erweiterung
- Memory-Dimension
- Scrum & Teamorganisation
- Common Ground
- Personas Lea & Thomas
- ILIAS Kurs-Guidelines
- package.json
- json
- SessionPanels.tsx
- AGENTS.md – ISE Use Case 3 · Trainingssystem für herausfordernde Telefonate
- CLAUDE.md – ISE Use Case 3 · Trainingssystem für herausfordernde Telefonate
- render_session
- types.ts
- Datenvertrag v0.3 (contract_v03.py)
- Kunden-Agent (customer_v03.py)
- Referenzvergleich für Petra und Nora
- button
- Masterprompt ISE Use Case 3
- IntroDialog.tsx
- Entwurf: Sprachmodus mit ausdrucksstarker Cloud-Stimme
- evaluate_turn
- Case-Vorschlag 3: Trainingssystem für herausfordernde Telefonate
- Ablauf der Lehrveranstaltung
- useTraining
- evaluation_v03.py (Bewertung Person B)
- GenAI-basiertes Multiagentensystem (MAS)
- Hybride Intelligenz
- Case-Mitteilung bis 31.10.2026
- naechste_runde
- .reply
- Entscheidungen
- test_lernprofil.py
- SessionError
- test_kritische_modellbefunde.py
- build_blablador_core
- validate_feedback
- .start
- eigene_stammdaten
- PHASE_B_PERSON_A.md
- test_training.py
- Abgleich Figma-Design ↔ Programm (Web-Frontend)
- speech.ts
- App.test.tsx
- 3. Stand Code und Git
- zusage_beleg
- Arbeitsstand
- HTTP-Schicht v0.3 (`api_v03.py`)
- InvalidEvaluation
- MUST-Abnahme · Anonymer Textdialog v0.3
- orchestrator_v03.py
- useTraining.ts
- FeedbackScreen.tsx
- Entscheidungsliste: Widersprüche Figma ↔ Programm
- FixtureOrchestrator
- SessionScreen.tsx
- App.tsx
- scripts
- SessionRouter
- compilerOptions
- compilerOptions
- Entwurf (kurz): Ausweichmodell für Blablador
- Kurzentwurf: Sprachmodus Stufe 2 – ElevenLabs-Stimme in der Web-App
- test_coach_v03.py
- voice.py
- Übergabe 03.12.2026 – Live-Test mit Modell-Key (Lucas, Person A)
- VisitModelAccess
- Modellfehler
- feedback
- react
- SessionRouter
- Task 3: Sprachmodus in Streamlit
- api_v03.py
- Entwurf
- VisitModelAccess
- start_body
- .oxlintrc.json
- fixture_audio
- TelefontrainingTest
- frontend/README.md
- tsconfig.json
- ReExportTests
- Übergabeprotokoll – 02.12.2026, Hackathon Tag 1 (Lucas, Person A)
- useLearningProfile.ts
- api_v03.py
- 2. Funktionsliste des Programms
- personas.ts
- SpeechTests
- .from_environment
- FakeRecognition
- summarize_feedback
- Orchestrator
- useVoice.ts
- CompletedSessionSnapshot
- Abgleich überarbeitetes Figma (v6, Stand 03.12.) ↔ Web-App
- ExampleCustomerModel
- Endpunkte
- FeedbackLifecycleTests
- VoiceError
- purge_legacy_cache
- CoachTests
- Übergabeprotokoll – 02.12.2026, Hackathon Tag 1 (Lucas, Person A)
- FixtureError
- _compose_variant
- 2. Funktionsliste des Programms
- FakeRecognition
- Abgleich überarbeitetes Figma (v6, Stand 03.12.) ↔ Web-App
- OptionsTest
- FixturesTests

## God Nodes (most connected - your core abstractions)
1. `Arbeitsstand` - 68 edges
2. `Orchestrator` - 56 edges
3. `Modellfehler` - 52 edges
4. `naechste_runde()` - 46 edges
5. `starte()` - 46 edges
6. `SessionError` - 45 edges
7. `CustomerAgent` - 43 edges
8. `load_knowledge()` - 39 edges
9. `ExampleCustomerModel` - 36 edges
10. `create_app()` - 35 edges

## Surprising Connections (you probably didn't know these)
- `03.12.2026 abends – Lucas (A): Spaß-Fall „Keksdose nach Einbruch gestohlen“ (Karl Krümel)` --references--> `CookieJarTests`  [INFERRED]
  docs/PROGRESS.md → ISE_Telefontraining_B/test_api_v03.py
- `02.12.2026 spät – Lucas (A): Web-Frontend `frontend/` (React + Vite + TS) nach Figma v6` --references--> `useTraining()`  [INFERRED]
  docs/PROGRESS.md → frontend/src/state/useTraining.ts
- `Fehler` --references--> `SessionError`  [INFERRED]
  docs/API.md → ISE_Telefontraining_B/contract_v03.py
- `Ablauf einer Dialogrunde (`submit_turn`)` --references--> `SessionError`  [INFERRED]
  docs/ARCHITEKTUR.md → ISE_Telefontraining_B/contract_v03.py
- `1. Markierungen im Kundentext (`customer_v03.py`, A)` --references--> `ExampleCustomerModel`  [INFERRED]
  docs/superpowers/specs/2026-12-02-sprachmodus-design.md → ISE_Telefontraining_B/customer_v03.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Kern-Architekturen generativer Modelle (GAN, VAE, Transformer/LLM, Diffusion)** — docs_lecture_em_catchword_genai_gan, docs_lecture_em_catchword_genai_vae, docs_lecture_em_catchword_genai_transformer_llm, docs_lecture_em_catchword_genai_ldm, docs_lecture_em_catchword_genai_dgm [EXTRACTED 1.00]
- **Kursablauf Kick-off bis Hackathon** — docs_lecture_00_kickoff_16_10_2026_kickoff, docs_lecture_00_kickoff_16_10_2026_ws_innovation, docs_lecture_00_kickoff_16_10_2026_ws_uiux, docs_lecture_00_kickoff_16_10_2026_ws_coding, docs_lecture_00_kickoff_16_10_2026_hackathon [EXTRACTED 1.00]
- **Bewertungsschema (75/15/10)** — docs_lecture_00_kickoff_16_10_2026_deliverables, docs_lecture_00_kickoff_16_10_2026_grading_prototypes_75, docs_lecture_00_kickoff_16_10_2026_grading_pitch_15, docs_lecture_00_kickoff_16_10_2026_grading_report_10 [EXTRACTED 1.00]
- **Lösungsidee Use Case 3** — docs_lecture_00_kickoff_16_10_2026_use_case_3, docs_lecture_00_kickoff_16_10_2026_training_bot, docs_lecture_00_kickoff_16_10_2026_case_dropdown, docs_lecture_00_kickoff_16_10_2026_optional_ai_feedback [EXTRACTED 1.00]
- **Discover-Define-Develop-Deliver Prozess** — docs_lecture_kxl_uni_hohenheim_nov_2026_discover, docs_lecture_kxl_uni_hohenheim_nov_2026_define, docs_lecture_kxl_uni_hohenheim_nov_2026_develop, docs_lecture_kxl_uni_hohenheim_nov_2026_deliver, docs_lecture_kxl_uni_hohenheim_nov_2026_entwickeln_live_gehen [EXTRACTED 1.00]
- **Innovation = Neuheit + Umsetzung + Nutzen** — docs_lecture_2026_11_06_innovationsmethoden_innovation, docs_lecture_2026_11_06_innovationsmethoden_neuheit, docs_lecture_2026_11_06_innovationsmethoden_umsetzung, docs_lecture_2026_11_06_innovationsmethoden_nutzen [EXTRACTED 1.00]
- **Innovationsmethoden des Workshops** — docs_lecture_2026_11_06_innovationsmethoden_design_thinking, docs_lecture_2026_11_06_innovationsmethoden_double_diamond, docs_lecture_2026_11_06_innovationsmethoden_persona, docs_lecture_2026_11_06_innovationsmethoden_value_proposition_canvas [EXTRACTED 1.00]
- **Value Proposition Canvas: Value Map trifft Customer Profile** — docs_lecture_2026_11_06_innovationsmethoden_value_proposition_canvas, docs_lecture_2026_11_06_innovationsmethoden_value_map, docs_lecture_2026_11_06_innovationsmethoden_customer_profile, docs_lecture_2026_11_06_innovationsmethoden_mensa_app_example [EXTRACTED 1.00]
- **CrewAI-Bausteine: Agent, Task, Tools, Crew mit Interaktionsstruktur** — docs_lecture_30_10_2026_workshop_coding_crewai_core_concepts, docs_lecture_30_10_2026_workshop_coding_agent_task_instantiation, docs_lecture_30_10_2026_workshop_coding_crewai_tools, docs_lecture_30_10_2026_workshop_coding_interaction_structures [EXTRACTED 1.00]
- **Uebungsablauf: Crew mit PDF-Tool, dann Streamlit-Frontend** — docs_lecture_30_10_2026_workshop_coding_task1_pdf_crew, docs_lecture_30_10_2026_workshop_coding_task2_streamlit, docs_lecture_30_10_2026_workshop_coding_streamlit, docs_lecture_30_10_2026_workshop_coding_crewai [EXTRACTED 1.00]
- **Drei Hauptkategorien der Morphologischen Box** — docs_lecture_30_10_2026_workshop_coding_morphological_box, docs_lecture_30_10_2026_workshop_coding_task_representation, docs_lecture_30_10_2026_workshop_coding_agent_architectures, docs_lecture_30_10_2026_workshop_coding_delegation_mechanisms [EXTRACTED 1.00]
- **Agent architecture dimensions** — docs_lecture_morphologische_box_1_agent_architectures, docs_lecture_morphologische_box_1_role, docs_lecture_morphologische_box_1_tools, docs_lecture_morphologische_box_1_additional_knowledge_base, docs_lecture_morphologische_box_1_memory, docs_lecture_morphologische_box_1_system_insights [EXTRACTED 1.00]
- **Delegation mechanism dimensions** — docs_lecture_morphologische_box_1_delegation_mechanisms, docs_lecture_morphologische_box_1_responsibility_distribution, docs_lecture_morphologische_box_1_rights_distribution, docs_lecture_morphologische_box_1_interaction_structure [EXTRACTED 1.00]
- **Task representation dimensions** — docs_lecture_morphologische_box_1_task_representation, docs_lecture_morphologische_box_1_process_specification, docs_lecture_morphologische_box_1_execution_constraints, docs_lecture_morphologische_box_1_participating_agents [EXTRACTED 1.00]
- **v0.3-Ablauf: Orchestrator steuert Kunden- und Bewertungs-Agent über Vertrag** — docs_handover_ise_uebergabe_chat_a_orchestrator, docs_handover_ise_uebergabe_chat_a_kunden_agent, docs_handover_ise_uebergabe_chat_a_bewertungs_agent, docs_handover_ise_uebergabe_chat_a_contract_v03, docs_handover_ise_uebergabe_chat_a_completed_snapshot [EXTRACTED 1.00]
- **Integration und Abnahme bis Hackathon** — docs_handover_uebergabeprotokoll_chat_b_commit_a45003a, docs_handover_ise_use_case_3_uebergabeprotokoll_gemeinsame_abnahme, docs_handover_ise_use_case_3_uebergabeprotokoll_live_abnahme, docs_handover_ise_use_case_3_prompt_hackathon_plan [INFERRED 0.75]
- **Journey Map -> User Flow -> Wireframe -> Screendesign** — docs_lecture_kxl_uni_hohenheim_nov_2026_user_journey_mapping, docs_lecture_kxl_uni_hohenheim_nov_2026_user_flow, docs_lecture_kxl_uni_hohenheim_nov_2026_wireframe, docs_lecture_kxl_uni_hohenheim_nov_2026_screendesign [INFERRED 0.75]
- **Belegtes Feedback: Bewertung, Rubrik, Wissen, Belegvalidierung** — docs_handover_ise_use_case_3_uebergabeprotokoll_evaluation_v03, docs_handover_uebergabeprotokoll_chat_b_rubric_provisional_0_1, docs_handover_ise_use_case_3_uebergabeprotokoll_wissen_synthetisch, docs_handover_ise_use_case_3_prompt_belegvalidierung, docs_handover_ise_uebergabe_chat_a_feedback [INFERRED 0.85]
- **Schichtensicht auf GenAI-Systeme (Model/System/Application bzw. Model/Connection/Application)** — docs_lecture_bise_catchword_genai_model_level, docs_lecture_bise_catchword_genai_system_level, docs_lecture_bise_catchword_genai_application_level, docs_lecture_em_catchword_genai_model_layer, docs_lecture_em_catchword_genai_connection_layer, docs_lecture_em_catchword_genai_application_layer [INFERRED 0.85]
- **Limitationen/Herausforderungen von GenAI über beide Papers** — docs_lecture_bise_catchword_genai_incorrect_outputs, docs_lecture_bise_catchword_genai_bias_fairness, docs_lecture_bise_catchword_genai_copyright, docs_lecture_bise_catchword_genai_environmental, docs_lecture_em_catchword_genai_hallucinations, docs_lecture_em_catchword_genai_bias, docs_lecture_em_catchword_genai_transparency, docs_lecture_em_catchword_genai_misuse, docs_lecture_em_catchword_genai_societal_impact [INFERRED 0.85]

## Communities (136 total, 22 thin omitted)

### Community 0 - "Deterministischer Python-Orchestrator (orchestrator_v03.py)"
Cohesion: 0.18
Nodes (9): demo_v03.py / test_v03.py, Person B (Pauline), Streamlit-Oberfläche (streamlit_app.py), Umsetzungskonzept.docx (CrewAI, vier Agenten), Short-Term Memory (flüchtiger Gesprächskontext), build_core(customer_model, evaluation_model), A-Stand 73bd34e (origin/person-a/backend-v03), Integrationscommit a45003a (B auf A-Stand 73bd34e) (+1 more)

### Community 1 - "MAS-Coding & CrewAI"
Cohesion: 0.07
Nodes (31): Agent Architectures pro Agent (Role, Tools, Knowledge Base, Memory, System Insights), Instanziierung von Agent und Task (CrewAI), KI-Coding-Tools (Claude Code, Cursor, Codex, Google Antigravity, GitHub Copilot), KI-basierter Software-Agent, Multi-Agent AI verschiebt Automatisierungsgrenze von Wissensarbeit, LLM-Kontextfenster / Context Engineering, Ablauf ISE (Kick-off, Coding, Innovationsmethoden, UI/UX, Hackathon 02.-04.12.2026), CrewAI (+23 more)

### Community 2 - "Backend-Prototyp mit simplem Frontend"
Cohesion: 0.18
Nodes (10): Backend-Prototyp mit simplem Frontend, Blablador (GenAI-Modelle per API, Empfehlung ALIAS-FAST), CrewAI, Alternative: CustomGPTs mit manuellen Output-Übergaben, Weitere kostenlose GenAI-Zugänge (NVIDIA, Gemini, Academic Cloud), PyCharm / Visual Studio Code, Streamlit, Beispielhafter Technologie-Stack (+2 more)

### Community 3 - "Double Diamond & UX-Tests"
Cohesion: 0.06
Nodes (35): A/B Testing, Allianz, Focus Groups & Co-Creation Workshops, Concept Testing, KXL @ Uni Hohenheim Workshop (Nov. 2026), Define, Deliver, Develop (+27 more)

### Community 4 - "Information Systems Engineering (Modul)"
Cohesion: 0.17
Nodes (10): FIM Forschungsinstitut für Informationsmanagement, Fraunhofer FIT, Institutsteil Wirtschaftsinformatik, Prof. Dr. Henner Gimpel, HohCampus-Anmeldung bis 30.11.2026, Information Systems Engineering (Modul), ISE Kick-Off 16.10.2026, Lernziele des Kurses, Moderne Vorgehensweisen (Design Thinking, Design Sprints, RE, Rapid Prototyping, KI-basierte SW-Entwicklung) (+2 more)

### Community 5 - "Szenario-Engine & Kunden-Agent"
Cohesion: 0.18
Nodes (10): Fixtures beispiele/v03 (regular, emotional, unclear), Fall missing_followup (Samir, fehlende Rückmeldung), Fall payout_missing (Petra, verzögerte Auszahlung), Person A (Lucas), Szenario-Engine (scenarios_v03.py), Referenztranskripte (gut/mittel/problematisch je Fall), Fall Todesfall eines Angehörigen (vorgeschlagen), Offene Fallauswahl (Samir vs. Todesfall) (+2 more)

### Community 6 - "Innovation & Hemmnisse"
Cohesion: 0.10
Nodes (21): Workshop-Agenda (Allianz, Cases, Innovation, Methoden, Hands on), Agiles Arbeiten, Innovationsbeispiele Allianz (AI-Ausweiserkennung, AI-Tools wie Claude Code, Scanner-App), Allianz Lebensversicherungs-AG, Purpose: We secure your future, Hemmnis: Kannibalisierung alter Produkte, Hemmnis: Kundenfeedback (Henry Ford, schnellere Pferde), Hemmnis: Zurückliegende Erfahrungen (Nokia) (+13 more)

### Community 7 - "Kursablauf & Workshops"
Cohesion: 0.20
Nodes (11): Aufgabe: Figma-Studierendenaccount anlegen und 1-2 App-Screens nachbauen, Kaiser X Labs, Kurzer Team-Pitch (1-2 Min.) zu Case-Stand und UI/UX-Fragen, Aufgabe: Abschnitt Frontend des Techstacks lesen, UI/UX-Design-Workshop 13.11.2026 (Figma), Uebersicht: Frontend Prototype, Application Frontend, Agenten & Orchestrierung, Tools, Service APIs, Backend, Techstack fuer Information Systems Engineering, Figma (+3 more)

### Community 8 - "Generative Modellarchitekturen"
Cohesion: 0.19
Nodes (15): Diffusion Probabilistic Models, Generative Adversarial Network (GAN), Glossar Schlüsselkonzepte (Table 1), (Large) Language Model, Sequence-to-Sequence (seq2seq), Transformer (Self-Attention), Variational Autoencoder (VAE), Vaswani et al. 2017 – Attention is all you need (+7 more)

### Community 9 - "Techstack Backend"
Cohesion: 0.22
Nodes (10): Backend-Techstack, Blablador (GenAI-Modelle, AI@JSC), Git, GitHub Copilot, LangChain, Pinecone (Vektordatenbank), PyCharm oder Visual Studio Code, Python (+2 more)

### Community 10 - "GenAI Ebenenmodell"
Cohesion: 0.20
Nodes (13): Generative AI Application (Human-Task-Technology-System), Bommasani et al. 2021 – Opportunities and risks of foundation models, Foundation Models (Emergence, Homogenization), Generative AI Model (Model-Level), Erweiterung um Echtzeit-Informationsabruf / externe Wissensdatenbanken, Generative AI System (Model + Infrastruktur + UI + Datenverarbeitung), Model-, System- und Application-Level View, Unimodale vs. multimodale Modelle (+5 more)

### Community 11 - "Design Thinking & Personas"
Cohesion: 0.17
Nodes (11): Archetypen, Customer Profile (Jobs, Gains, Pains), Design Thinking, Design und User Experience, Double Diamond (kein linearer Prozess), Design Thinking Toolset (Understand, Observe, Define, ...; Allianz Innovation Toolbox), Beispiel: Mensa-Vorbestell-App für Studierende, Persona Profiles (nach Alan Cooper) (+3 more)

### Community 12 - "GenAI Risiken & Alignment"
Cohesion: 0.21
Nodes (12): Bias and Fairness, Copyright Violation (Reproduktions-/Transformationsrecht), Environmental Concerns (CO2-Fußabdruck), Vier Limitationen aktueller Generative AI, Reinforcement Learning from Human Feedback (RLHF), Alignment-Training: SFT, Reward Model, PPO (semi-supervised), Bias (Data Bias vs. Algorithmic Bias), Fünf Kernherausforderungen GenAI-basierter Systeme (+4 more)

### Community 13 - "Bewertung & Deliverables"
Cohesion: 0.25
Nodes (8): Deliverables und Bewertungskriterien, Bewertung Pitch 15% (Gesamtbild inkl. Live-Demo, Fachkompetenz, Präsentationstechnik, Diskussion), Bewertung Prototypen 75% (Komplexität MAS, Architektur inkl. Orchestrierung, Backend-Performance, UX/UI), Projektbericht 10% (Einzelabgabe, 2-3 Seiten Reflexion), Jury (Abschlusspräsentation Hackathon), Pitch mit Live-Demo & Backup-Folie Rollenverteilung, Anmeldung bis 22.10.2026, Teambildung (4-6 Studierende, Gruppen- vs. Individualnote)

### Community 14 - "Generative artificial intelligence (Electronic Markets Fundamentals, Banh & Strobel 2023)"
Cohesion: 0.29
Nodes (7): HCI: personalisierte interaktive Trainingsmaterialien & User Assistance, GenAI statt Wizard-of-Oz-Experimente für virtuelle Assistenten, Unterstützung von Kundenservice-Mitarbeitenden (Brynjolfsson et al. 2023), Output-Modalitäten: Text, Bild, Video, Code, Audio, Sonstige (Table 2), Generative artificial intelligence (Electronic Markets Fundamentals, Banh & Strobel 2023), Strobel et al. 2024 – GenAI Taxonomy and Types (HICSS), X-to-Audio (Text-to-Speech, Speech-to-Speech, z. B. VALL-E)

### Community 15 - "Halluzination & Prompting"
Cohesion: 0.47
Nodes (4): Domänenspezifische Anpassung & Zuverlässigkeit (Decision Analytics), Incorrect Outputs / Hallucination, Ji et al. 2023 – Survey of hallucination in NLG, Hallucinations

### Community 16 - "Ergaenzende Erklaerungen zur Morphologischen Box"
Cohesion: 0.14
Nodes (14): Ergaenzende Erklaerungen zur Morphologischen Box, Delegation mechanisms (per agent group), Interaction structure (Exclusive), Interaction structure: Centralized, Interaction structure: Deterministic, Interaction structure: Emergent, Responsibility distribution (Exclusive), Responsibility distribution: Centralized (+6 more)

### Community 18 - "BISE-Forschungsagenda nach Departments (Table 2)"
Cohesion: 0.18
Nodes (11): Definition Generative AI (neuer Content aus Trainingsdaten), Design Principles für GenAI-Systeme (ISE & Technology), Generative vs. diskriminative Modellierung, Neue Generation von Process Guidance Systems (BPM), Prompt Learning, BISE-Forschungsagenda nach Departments (Table 2), Shadow IT & API-Management (Enterprise Engineering), Prozedurale Unterschiede generative vs. diskriminative AI (Fig. 2) (+3 more)

### Community 19 - "Morphologische Box: Orchestrierungsspektrum GenAI-basierter Multi-Agentensysteme"
Cohesion: 0.22
Nodes (9): Ablauf der Lehrveranstaltung ISE, Coding-Workshop 30.10.2026 (MAS-Programmierung), Arbeitsauftrag 06.11.2026 (Innovationsmethoden), Hackathon 02.-04.12.2026 (Prototyp Frontend & Backend, Pitch), Innovationsmethoden 06.11.2026, Kick-off 16.10.2026, CrewAI, Morphologische Box: Orchestrierungsspektrum GenAI-basierter Multi-Agentensysteme (+1 more)

### Community 20 - "Soziotechnische GenAI-Sicht"
Cohesion: 0.25
Nodes (8): Agentic IT Artifacts (Baird & Maruping 2021), Co-Creation statt Delegation, Hybrid Intelligence (Dellermann et al. 2019), Generative AI (BISE Catchword, Feuerriegel et al. 2024), Park et al. 2023 – Generative Agents, Socio-Technical View on Generative AI, Teubner et al. 2023 – Welcome to the era of ChatGPT, Theory of Mind / Theory of the Artificial Mind

### Community 21 - "Agentenrolle & Architektur"
Cohesion: 0.18
Nodes (8): Additional knowledge base (Partly exclusive), Additional knowledge base: Examples, Additional knowledge base: None, Additional knowledge base: Web, Agent architectures (per agent), Role (Exclusive), Role: Generalist, Role: Specialist

### Community 22 - "Execution constraints (Exclusive)"
Cohesion: 0.14
Nodes (11): Execution constraints (Exclusive), Execution constraints: None, Execution constraints: Soft, Execution constraints: Strict, Execution constraints: Strict & Soft, Process specification (Exclusive), Process specification: Declarative process modelling, Process specification: Imperative process modelling (+3 more)

### Community 23 - "_Session"
Cohesion: 0.10
Nodes (5): SessionError, SessionView, _check_id(), _request_conflict(), _Session

### Community 24 - "Participating agents (Partly exclusive)"
Cohesion: 0.17
Nodes (10): Participating agents (Partly exclusive), Participating agents: Agent generation at runtime, Participating agents: Agent marketplace integration, Participating agents: Dedicated, Participating agents: Defined pool, Tools (Partly exclusive), Tools: Dedicated, Tools: Defined pool (+2 more)

### Community 25 - "LernprofilTest"
Cohesion: 0.09
Nodes (9): _beobachtungen_pruefen(), _db_pfad(), fortschritt_speichern(), _kennung(), profil_vorschlag(), _schema(), _verbindung(), LernprofilTest (+1 more)

### Community 26 - "System Insights"
Cohesion: 0.33
Nodes (5): System insights (Partly exclusive), System insights: Global observations, System insights: Selected observations, System insights: Self-knowledge, System insights: Specified transparency

### Community 27 - "ISE-Einordnung der Person-1-Erweiterung"
Cohesion: 0.06
Nodes (29): 1 · Direktstart und Fallkarten, 2 · Regie und Kundin, 4 · Bewertung und abschließender Coach, 5 · Freiwilliges Lernprofil, 6 · Übergabe und Abnahme, Abgeschlossene Schritte, Arbeitsschritte, Arbeitsstand Person 1 (+21 more)

### Community 28 - "Memory-Dimension"
Cohesion: 0.40
Nodes (4): Memory (Partly exclusive), Memory: Long-term, Memory: None, Memory: Short-term

### Community 29 - "Scrum & Teamorganisation"
Cohesion: 0.50
Nodes (3): Lernmaterial Scrum (LinkedIn Learning), Scrum, Scrum-Rollen: Product Owner, Scrum Master, Entwicklungsteam

### Community 30 - "Common Ground"
Cohesion: 0.50
Nodes (4): Common Ground, Inhalt: Stand der Diskussion, relevante Literatur und Vorwissen praezise darstellen, Hinweise zum Common Ground, Zu vermeiden: eigene Ergebnisse, Loesungsansaetze, Kernargumente oder Detailanalysen vorwegnehmen

### Community 31 - "Personas Lea & Thomas"
Cohesion: 0.67
Nodes (3): Persona Lea Schneider (Berufseinsteigerin), Persona Thomas Berger (erfahren), Value Proposition Canvas

### Community 33 - "package.json"
Cohesion: 0.11
Nodes (25): devDependencies, jsdom@^31.0.1, oxlint@^1.94.0, @testing-library/react@^16.3.3, @testing-library/user-event@^14.6.14, @types/node@^26.6.6, @types/react@^19.3.0, @types/react-dom@^19.3.0 (+17 more)

### Community 34 - "json"
Cohesion: 0.18
Nodes (5): evaluate(), load_knowledge(), FixtureModel, load_fixture(), EvaluationTests

### Community 35 - "SessionPanels.tsx"
Cohesion: 0.13
Nodes (8): CaseFile, guideSteps(), AkteState, CaseFileView(), GuidePanel(), initialAkte(), RightPanel(), SideRail()

### Community 36 - "AGENTS.md – ISE Use Case 3 · Trainingssystem für herausfordernde Telefonate"
Cohesion: 0.13
Nodes (14): AGENTS.md – ISE Use Case 3 · Trainingssystem für herausfordernde Telefonate, Arbeitsbeginn in Codex, Architektur (Stand: Vertrag v0.3), Code & Befehle, Coding Guidelines, Fachliche Leitplanken, Figma & Web-Frontend, Kontext (+6 more)

### Community 37 - "CLAUDE.md – ISE Use Case 3 · Trainingssystem für herausfordernde Telefonate"
Cohesion: 0.13
Nodes (14): Architektur (Stand: Vertrag v0.3), CLAUDE.md – ISE Use Case 3 · Trainingssystem für herausfordernde Telefonate, Code & Befehle, Coding Guidelines, Fachliche Leitplanken, Figma & Web-Frontend, graphify, Kontext (+6 more)

### Community 38 - "render_session"
Cohesion: 0.13
Nodes (12): 02.12.2026 – Lucas (A): Sprachmodus (PR #6), Übergabe, act(), evidence_rows(), main(), model_api_key(), render_feedback(), render_session(), report_error() (+4 more)

### Community 39 - "types.ts"
Cohesion: 0.13
Nodes (19): Coaching, CriticalFinding, Difficulty, EndReason, Evidence, Feedback, FeedbackStatus, Finding (+11 more)

### Community 41 - "Datenvertrag v0.3 (contract_v03.py)"
Cohesion: 0.29
Nodes (7): Branch person-a/backend-v03 (Commit 07040f5), CompletedSessionSnapshot (Abschluss-Snapshot), Datenvertrag v0.3 (contract_v03.py), EvaluationInput (snapshot, rubric, scenario_reference), SessionError (code/message/retryable), SessionView, Offen: Wiederholung nach unklarer Zustellung (act() erzeugt neue ID)

### Community 42 - "Kunden-Agent (customer_v03.py)"
Cohesion: 0.20
Nodes (11): Blablador (BLABLADOR_API_KEY, BLABLADOR_MODEL), Älterer FastAPI-Prototyp (app.py, index.html, training.py), Kunden-Agent (customer_v03.py), SQLite-Lernprofil (lernprofil.py, älter), Offen: Erkennung freier Paraphrasen und Live-Test, Hackathon-Plan 02.–04.12.2026 (Tag 1–3), SHOULD-Ausbau (Training/Testing, Coach, Lernprofil, individuelle Schwierigkeit), Gemeinsame Abnahme (5 Schritte) (+3 more)

### Community 43 - "Referenzvergleich für Petra und Nora"
Cohesion: 0.20
Nodes (8): Abweichungen mit Gesprächsbezug, Ergebnisse, Nächste Priorität, Referenzvergleich für Petra und Nora, Fehlversuche und Aussagegrenze, Petra und Nora – Live-Vergleich der Profile 0.2, Stufen und Begründungen, Nachtest vom 25. November 2026

### Community 45 - "Masterprompt ISE Use Case 3"
Cohesion: 0.22
Nodes (9): Figma-Prototyp (separate Abgabe), Kursunterlagen (Kick-off, Coding-Workshop, Techstack, Morphologische Box), ISE_Use_Case_3_Anforderungen.txt (25.11.2026), CAN-Ausbau (Gesamtfeedback, Dashboard, Echtzeit-Sprache), Masterprompt ISE Use Case 3, Soll-Ist-Abgleich, Übergabeprotokoll ISE Use Case 3 (30.11.2026), Kick-off-Vorgaben (Folien 19–21, 25, 31; TRL 3, Bewertung 75/15/10) (+1 more)

### Community 46 - "IntroDialog.tsx"
Cohesion: 0.22
Nodes (4): TranscribeTests, VoiceTestCase, _form_field(), transcribe()

### Community 47 - "Entwurf: Sprachmodus mit ausdrucksstarker Cloud-Stimme"
Cohesion: 0.18
Nodes (10): Absicht und Warum, Ansätze (betrachtet), Anti-Ziele (wäre ein Fehlschlag, auch wenn es technisch läuft), Entwurf: Sprachmodus mit ausdrucksstarker Cloud-Stimme, Nicht-Ziele, Offen für den Umsetzenden (Calls von Claude, korrigierbar), Rahmenbedingungen, Risiken (+2 more)

### Community 48 - "evaluate_turn"
Cohesion: 0.10
Nodes (8): Morphologische Box (v0.3), 02.12.2026 – Lucas (A): Szenarien Thomas Richter und Markus Engel, Conversation, evaluate_turn(), start_context(), visible_case(), DemoCasesTests, RichterEngelTests

### Community 49 - "Case-Vorschlag 3: Trainingssystem für herausfordernde Telefonate"
Cohesion: 0.29
Nodes (8): Allianz Leben (Praxispartner), Case-Vorschlag 1: Social-Media-Monitoring, Case-Vorschlag 2: KI-Chatbot für Allianz-MA im Kundenservice, Case-Vorschlag 4: Live-Support bei der Kundengesprächsführung, Anwendungsfälle per Dropdown (z. B. Mein Geld ist noch nicht da, BU-Leistungen), Zielgruppe: Allianz-Kundenservice, insb. neue MA in Einarbeitung, Optional: KI-Feedback nach dem Gespräch mit Verbesserungsvorschlägen, Case-Vorschlag 3: Trainingssystem für herausfordernde Telefonate

### Community 50 - "Ablauf der Lehrveranstaltung"
Cohesion: 0.29
Nodes (6): Ablauf der Lehrveranstaltung, Figma, Frontend-Prototyp (Figma, UX/Mehrwert), Hackathon 02.-04.12.2026, Workshop Coding (MAS-Programmierung) 20.11.2026, Workshop UI/UX Design (Figma) 13.11.2026

### Community 51 - "useTraining"
Cohesion: 0.19
Nodes (6): CoachUndEntwurfTest, kritische_regie(), NachgebildetesModell, regie_antwort(), RundenUndModellgrenzenTest, naechste_runde()

### Community 52 - "evaluation_v03.py (Bewertung Person B)"
Cohesion: 0.20
Nodes (9): Bewertungs-Agent (nur auf Abruf), Feedback (criteria, strengths, improvements, Belege), Kritische Befunde (z. B. unbelegte Leistungszusage), Vorläufige Rubrik (Empathie, Zuhören, Bedarfsermittlung, ... Skala 0–3), Stufenskala (Gezeigt, Teilweise, Übungsbedarf, Keine Gelegenheit), evaluation_v03.py (Bewertung Person B), Wissenskomponente wissen/synthetisch_v03.json (load_knowledge), Rubrik provisional-0.1 (Empathie, Anliegenklärung, nächster Schritt) (+1 more)

### Community 53 - "GenAI-basiertes Multiagentensystem (MAS)"
Cohesion: 0.29
Nodes (7): KI-Agent, KI-Taxonomie: ML, GenAI, LLMs, Agents, Bots, Chatbot, Gruppenarbeit: Case ausarbeiten + 2-min Elevator-Pitch, GenAI-basiertes Multiagentensystem (MAS), Ausführungsbeispiel MAS (Allmendinger et al. 2026), Trainingsbot spielt den Kunden

### Community 55 - "Case-Mitteilung bis 31.10.2026"
Cohesion: 0.67
Nodes (3): Case-Mitteilung bis 31.10.2026, Dominik Fetzer (Koordination), Workshop Innovationsmethoden 06.11.2026

### Community 56 - "naechste_runde"
Cohesion: 0.27
Nodes (12): Modell, _bestaetige_runde(), _coach(), _fragen(), Gespraech, hinweis_anfordern(), _json_antwort(), _kritischer_beleg() (+4 more)

### Community 57 - ".reply"
Cohesion: 0.17
Nodes (4): Difficulty, Message, _invalid_output(), Scenario

### Community 58 - "Entscheidungen"
Cohesion: 0.07
Nodes (27): 01.12.2026 – Entwurf: Lebensdauer der HTTP-Sitzungszuordnung, 01.12.2026 – Gemeinsame Hilfsmodule statt `training.py`, 01.12.2026 – HTTP-Schicht: ein Orchestrator je Fall, 01.12.2026 – Jede Person nutzt ihren eigenen Blablador-Key, 01.12.2026 – Vertragsstand v0.3, 01.12.2026 – Zusammenbau des Kerns nur in `core_factory.py`, 01.12.2026 – Zuständigkeit HTTP-Schicht und Web-Frontend, 02.12.2026 – Eigenen Modell-Key in Streamlit eingeben (+19 more)

### Community 59 - "test_lernprofil.py"
Cohesion: 0.12
Nodes (8): _Body, EndBody, FeedbackBody, ModelAccessBody, OverallFeedbackBody, RatedExercise, StartBody, TurnBody

### Community 60 - "SessionError"
Cohesion: 0.10
Nodes (3): PRACTICE_TIPS, MODUS_ICON, MODUS_TEXT

### Community 61 - "test_kritische_modellbefunde.py"
Cohesion: 0.15
Nodes (5): EvaluationPromptTests, ModelFindingValidationTests, raw_report(), RubricProfileTests, snapshot()

### Community 62 - "build_blablador_core"
Cohesion: 0.17
Nodes (6): 02.12.2026 – Lucas (A): Live-Test Blablador und Ausweichmodell, Task 2: Verwendung in `core_factory.py` und `CustomerAgent.from_environment`, Entwurf, build_blablador_core(), CoreFactoryTests, FromEnvironmentTests

### Community 63 - "validate_feedback"
Cohesion: 0.13
Nodes (6): validate_feedback(), fixture_model_output(), _observation(), _suggestion(), BelegeFilternTests, ids_by_role()

### Community 64 - ".start"
Cohesion: 0.06
Nodes (12): AdditionalPersonasTests, ApiTestCase, CookieJarTests, ErrorTests, FlowTests, LongConversationTests, OptionsTests, OverallFeedbackTests (+4 more)

### Community 66 - "PHASE_B_PERSON_A.md"
Cohesion: 0.22
Nodes (7): Übergabeprotokoll Chat A (29.11.2026), Sitzungsablauf 30 min (idle_seconds, cleanup_expired), Übergabeprotokoll Chat B (29.11.2026), ISE Telefontraining – Phase B, Person A, Umfang des ersten gemeinsamen Meilensteins, Umsetzung und Prüfschritte, Übergabe an Person B

### Community 67 - "test_training.py"
Cohesion: 0.19
Nodes (11): 3 · Coach und Entwurf, ansicht(), beispiele(), neu_formulieren(), weiter(), Ansicht und Aktionen, Geprüfte Zustandsbeispiele, Modell- und Audiovertrag (+3 more)

### Community 68 - "Abgleich Figma-Design ↔ Programm (Web-Frontend)"
Cohesion: 0.22
Nodes (9): 1. Figma-Übersicht (nur Struktur, keine ganze Datei abgerufen), 3. Abgleich, 4. Widersprüche – bitte entscheiden (nicht still entschieden), 5. Hinweise für das Figma-Team (fehlende Zustände), 6. Umsetzungsplan (Vorschlag, erst nach Entscheidung), Abgleich Figma-Design ↔ Programm (Web-Frontend), Gruppe A – in beiden vorhanden, Gruppe B – nur im Programm (muss im Web-Frontend erreichbar sein) (+1 more)

### Community 69 - "speech.ts"
Cohesion: 0.13
Nodes (11): FEMALE, MALE, MARKER_EFFECT, pickVoice(), RecognitionResultEvent, speak(), speechPlan(), SpeechSegment (+3 more)

### Community 70 - "App.test.tsx"
Cohesion: 0.15
Nodes (8): FEEDBACK, Handler, MockResponse, OPTIONS, PERSONAS, sessionView(), simulationWithVoice(), startConversation()

### Community 71 - "3. Stand Code und Git"
Cohesion: 0.15
Nodes (6): 3. Stand Code und Git, 7. Entscheidungen von Claude (bitte bei Gelegenheit prüfen), Task 1: Tonlage-Markierungen im Kunden-Agenten, clean_markers(), apply_recording(), MarkerTests

### Community 72 - "zusage_beleg"
Cohesion: 0.21
Nodes (5): 01.12.2026 – Lucas (A): Architekturreview und Aufräumen, Teil 1, auszahlungszusage(), zusage_beleg(), PruefregelTests, _signale()

### Community 73 - "Arbeitsstand"
Cohesion: 0.04
Nodes (54): 01.12.2026 – Person B: MUST-Abnahme mit Testadaptern, 01.12.2026 – PR #4: Zwei Klarstellungen zum API-Entwurf, 02.12.2026 abends – Gesamtstand und nächste Schritte (Lucas, A), 02.12.2026 abends – Lucas (A): HTTP-Schicht `api_v03.py` für das Web-Frontend, 02.12.2026 – Aktionen in Streamlit vereinfacht, 02.12.2026 – Anfragekennung für den Modellclient, 02.12.2026 – API-Key und Antwortfeld in Streamlit, 02.12.2026 – Fallgrundlage für Demo und MUST-Abnahme (+46 more)

### Community 74 - "HTTP-Schicht v0.3 (`api_v03.py`)"
Cohesion: 0.20
Nodes (10): Fehler, Geplant, noch nicht Teil von v0.3, Grundsätze, HTTP-Schicht v0.3 (`api_v03.py`), Konfiguration, Sitzungsverwaltung, Sprachmodus Stufe 2 (`GET …/messages/{message_id}/speech`), Tests (`test_api_v03.py`, FastAPI-`TestClient`, benötigt `httpx`) (+2 more)

### Community 75 - "InvalidEvaluation"
Cohesion: 0.13
Nodes (11): 03.12.2026 abends – Lucas (A): Live-Test mit Blablador-Key, Global Constraints, Review Focus, Szenarien Richter und Engel Implementation Plan, Task 1: Fallkarten, Dynamik und Demo-Beiträge, Task 2: Rubriken und Modell-geprüfte kritische Befunde, _entries(), InvalidEvaluation (+3 more)

### Community 76 - "MUST-Abnahme · Anonymer Textdialog v0.3"
Cohesion: 0.13
Nodes (15): Abnahme des Allianz-Gesprächstrainers, Ergebnisprotokoll, Fälle für die Abnahme, Groq-Live-Test unter Windows, Historische Abnahme der Streamlit-Ausweichdemo, Kontrollfälle für die Live-Bewertung, Kritische Modellbefunde bei Richter und Engel, Nachtest auf dem zusammengeführten Stand (+7 more)

### Community 77 - "orchestrator_v03.py"
Cohesion: 0.07
Nodes (5): _evaluate(), _akte(), choose_scenario_variant(), critical_rule(), scenario_template_id()

### Community 78 - "useTraining.ts"
Cohesion: 0.08
Nodes (28): API_BASE, ApiClient, ApiError, Fetch, speechUrl(), StartInput, TIMEOUT_MS, ErrorCode (+20 more)

### Community 79 - "FeedbackScreen.tsx"
Cohesion: 0.07
Nodes (21): 04.12.2026 – Medaille Gold, Silber oder Bronze je Gesprächsleistung, 04.12.2026 – Lucas (A): Medaille Gold, Silber, Bronze in der Auswertung, Level, personaImage(), Accordion(), CriterionRow(), CriticalSection(), EvidenceList() (+13 more)

### Community 80 - "Entscheidungsliste: Widersprüche Figma ↔ Programm"
Cohesion: 0.13
Nodes (15): Entscheidungsliste: Widersprüche Figma ↔ Programm, W10 – Modellzugang im Web-Frontend, W11 – Persönliche Anrede, W12 – Anzahl der Formulierungshilfen, W13 – Datenschutz-Hinweis in der Auswertung, W14 – Ergebniszeile in der Auswertung („Teilweise gelöst“, Dauer, Leitfaden 5 von 6, Checkliste), W1 – Gültige Figma-Seite, W2 – Bezeichnung der Schwierigkeit (+7 more)

### Community 82 - "SessionScreen.tsx"
Cohesion: 0.10
Nodes (24): Button(), Dialog(), formatDuration(), GuideDialog(), FeedbackLoading(), ModelAccessDialog(), ClosingCard(), Conversation() (+16 more)

### Community 83 - "App.tsx"
Cohesion: 0.08
Nodes (23): CriterionProgress, App(), Background(), ButtonProps, ButtonVariant, Chip(), NavRail(), Panel() (+15 more)

### Community 84 - "scripts"
Cohesion: 0.13
Nodes (13): 02.12.2026 – Lucas (A): Fallakten von Claudia und Heinrich vervollständigt, Ansätze für die kritischen Prüfregeln, Entwurf, Entwurf: Szenarien Thomas Richter und Markus Engel, Gemeinsame Erweiterung (`scenarios_v03.py`), Kritische Befunde durch den Bewertungs-Agenten (Ansatz B), Markus Engel – `suspected_fraud` (Kunde), Tests (ohne Netz) (+5 more)

### Community 86 - "compilerOptions"
Cohesion: 0.10
Nodes (19): compilerOptions, allowArbitraryExtensions, allowImportingTsExtensions, erasableSyntaxOnly, jsx, lib, module, moduleDetection (+11 more)

### Community 87 - "compilerOptions"
Cohesion: 0.12
Nodes (16): compilerOptions, allowImportingTsExtensions, erasableSyntaxOnly, lib, module, moduleDetection, noEmit, noFallthroughCasesInSwitch (+8 more)

### Community 88 - "Entwurf (kurz): Ausweichmodell für Blablador"
Cohesion: 0.33
Nodes (5): Ansätze, Entwurf (kurz): Ausweichmodell für Blablador, Rand, Warum, Ziel

### Community 89 - "Kurzentwurf: Sprachmodus Stufe 2 – ElevenLabs-Stimme in der Web-App"
Cohesion: 0.29
Nodes (6): Absicht, Ansätze, Entwurf, Kurzentwurf: Sprachmodus Stufe 2 – ElevenLabs-Stimme in der Web-App, Rahmen und Messwerte, Ziele, Nicht-Ziele, Anti-Ziele

### Community 90 - "test_coach_v03.py"
Cohesion: 0.06
Nodes (22): Überblick, 02.12.2026 – Lucas (A): Coach-Agent, Tests (ohne Netz), _bu_rejection_coaching(), coach(), evaluate_and_coach(), select_focus(), _strip_fence() (+14 more)

### Community 91 - "voice.py"
Cohesion: 0.14
Nodes (7): Task 2: Sprachschicht `voice.py`, SpeakTests, _key(), speak(), to_audio_tags(), voice_available(), voice_for()

### Community 92 - "Übergabe 03.12.2026 – Live-Test mit Modell-Key (Lucas, Person A)"
Cohesion: 0.29
Nodes (6): Auftrag in diesem Chat: Punkt 1 – echter Durchlauf mit Modell-Key, Danach (nicht in diesem Chat, außer Lucas will es), Regeln (Kurzfassung aus CLAUDE.md), Stand bei Übergabe (03.12., nachmittags), Wichtige Dateien, Übergabe 03.12.2026 – Live-Test mit Modell-Key (Lucas, Person A)

### Community 93 - "VisitModelAccess"
Cohesion: 0.08
Nodes (9): 03.12.2026 Nacht – Lucas (A): Kommentare im gesamten Code (Abgabekriterium „kommentiert“), 03.12.2026 spät – Lucas (A): Kommentare in Bereich B und gemeinsamen Dateien, build_provider_core(), provider_models(), Groq, OpenAIChat, environment_access(), ModelAccess (+1 more)

### Community 94 - "Modellfehler"
Cohesion: 0.08
Nodes (18): 02.12.2026 – Ausweichmodell `alias-fast` → `alias-qwen38-quick`, Ausweichmodell Implementation Plan, Global Constraints, Review Focus, Task 1: Ausweichmodell in `llm_client.py`, Tests (ohne Netz), Fall, Blablador (+10 more)

### Community 96 - "react"
Cohesion: 0.28
Nodes (7): vitest@^5.1.2, DESIGN_HEIGHT, DESIGN_WIDTH, installUiScale(), apply(), uiScaleFor(), vitest

### Community 97 - "SessionRouter"
Cohesion: 0.50
Nodes (4): Kostenlose Optionen, Modellanbieter für die Demo, Streamlit unter Windows starten, Textmodell wählen

### Community 99 - "api_v03.py"
Cohesion: 0.10
Nodes (15): _allowed_origins(), create_app(), get_options(), get_scenario_variant(), internal_error(), model_call(), overall_feedback(), request_feedback() (+7 more)

### Community 100 - "Entwurf"
Cohesion: 0.33
Nodes (5): Ansätze, Entwurf, Entwurf: Coach-Agent im Feedback-Ablauf, Grenzen, Warum

### Community 101 - "VisitModelAccess"
Cohesion: 0.18
Nodes (9): aktion(), Aktion, _ansicht(), neues_training(), optionen(), Sitzung, Startdaten, startseite() (+1 more)

### Community 102 - "start_body"
Cohesion: 0.16
Nodes (3): EnvironmentCoreTests, ModelAccessTests, start_body()

### Community 103 - ".oxlintrc.json"
Cohesion: 0.33
Nodes (5): plugins, rules, react/only-export-components, react/rules-of-hooks, $schema

### Community 104 - "fixture_audio"
Cohesion: 0.18
Nodes (7): Global Constraints, Review Focus, Sprachmodus Implementation Plan, Task 4: Audiodateien für Testgespräche, Abgabe-Doku, Entscheidungen, Task 5: Hörtest und Zeitmessung (manuell, mit echten Keys), FixtureAudioTests, fixture_audio()

### Community 109 - "Übergabeprotokoll – 02.12.2026, Hackathon Tag 1 (Lucas, Person A)"
Cohesion: 0.15
Nodes (5): demo(), StartUndFallkartenTest, beende(), starte(), Uebungsmodell

### Community 110 - "useLearningProfile.ts"
Cohesion: 0.38
Nodes (5): LEARNING_PROFILE_KEY, LEVELS, readProfile(), useLearningProfile(), enable()

### Community 111 - "api_v03.py"
Cohesion: 0.09
Nodes (9): 03.12.2026 spät – Lucas (A): Finale Code-Optimierung vor der Abgabe, build_web_core(), options(), CustomerReply, akte_fuer_oberflaeche(), gruppe(), RequestModel, scenario_options() (+1 more)

### Community 112 - "2. Funktionsliste des Programms"
Cohesion: 0.33
Nodes (6): scripts, build, dev, lint, preview, test

### Community 113 - "personas.ts"
Cohesion: 0.15
Nodes (4): anredeDativ(), kundeText(), Persona, PERSONAS

### Community 116 - "FakeRecognition"
Cohesion: 0.16
Nodes (4): model_from_environment(), selected_provider(), run(), ModellanbieterTests

### Community 117 - "summarize_feedback"
Cohesion: 0.50
Nodes (4): dependencies, react@^19.3.1, react-dom@^19.3.1, react-dom

### Community 118 - "Orchestrator"
Cohesion: 0.08
Nodes (11): Evaluator, CustomerAgent, demo(), stimmung(), Orchestrator, Harness, evaluate(), FallaktenTest (+3 more)

### Community 119 - "useVoice.ts"
Cohesion: 0.17
Nodes (11): 03.12.2026 abends – Lucas (A): Sprachmodus Stufe 2 (ElevenLabs) in der Web-App, Message, RecognitionCtor, recognitionCtor(), Rolle, speakCloud(), synthesisAvailable(), MicState (+3 more)

### Community 121 - "Abgleich überarbeitetes Figma (v6, Stand 03.12.) ↔ Web-App"
Cohesion: 0.22
Nodes (7): Abhängigkeiten (Importe), Ablauf der Feedback-Abfrage (`request_feedback`), Ablauf einer Dialogrunde (`submit_turn`), Architektur v0.3 – Trainingssystem für herausfordernde Telefonate, Bekannte Schwachstellen (Stand Architekturreview 01.12.2026), ISE_UseCase_3, So starten (Web-Frontend)

### Community 122 - "ExampleCustomerModel"
Cohesion: 0.22
Nodes (4): ExampleCustomerModel, HarnessModel, CoreIntegrationTests, answer()

### Community 123 - "Endpunkte"
Cohesion: 0.22
Nodes (10): Antwort `SessionView`, Endpunkte, Folgeaufrufe, `GET /model-access` und `POST /model-access`, `GET /options`, `GET /scenario-variants/{scenario_id}`, `POST /overall-feedback`, `POST /sessions` (+2 more)

### Community 124 - "FeedbackLifecycleTests"
Cohesion: 0.30
Nodes (4): example_evaluation(), FeedbackLifecycleTests, evaluator(), evaluator()

### Community 125 - "VoiceError"
Cohesion: 0.20
Nodes (9): 1. Markierungen im Kundentext (`customer_v03.py`, A), 2. Sprachschicht `voice.py` (neu, Rand der Architektur), 3. Kern-Zusammenbau, 4. Streamlit (`streamlit_app.py`, B), 5. Abgabe und Testbarkeit, 6. Tests (ohne Credits), Datenfluss einer Runde mit Sprache, Entwurf (+1 more)

### Community 126 - "purge_legacy_cache"
Cohesion: 0.33
Nodes (3): 03.12.2026 abends – Lucas (A): Befunde Pauline 1, 2, 3, 5b, lifespan(), purge_legacy_cache()

### Community 128 - "Übergabeprotokoll – 02.12.2026, Hackathon Tag 1 (Lucas, Person A)"
Cohesion: 0.25
Nodes (7): 1. Rahmen, 2. Entscheidungen heute (Details in `docs/DECISIONS.md` bzw. Entwurf), 4. Nächste Schritte (Priorität), 5. Offene Fragen, 6. Arbeitsweise im neuen Chat, 8. Start-Prompt für den neuen Chat, Übergabeprotokoll – 02.12.2026, Hackathon Tag 1 (Lucas, Person A)

### Community 130 - "_compose_variant"
Cohesion: 0.33
Nodes (3): _compose_variant(), _VariantFamily, _VariantPersona

### Community 131 - "2. Funktionsliste des Programms"
Cohesion: 0.40
Nodes (5): 2. Funktionsliste des Programms, Aktionen (Orchestrator-Aufrufe), Anzeigen (Streamlit), Automatische Abläufe im Orchestrator, Status und Fehler

### Community 133 - "Abgleich überarbeitetes Figma (v6, Stand 03.12.) ↔ Web-App"
Cohesion: 0.67
Nodes (3): Abgleich überarbeitetes Figma (v6, Stand 03.12.) ↔ Web-App, Abweichungen und Bewertung, Was sich im Figma grundlegend geändert hat

## Ambiguous Edges - Review These
- `A-Stand 73bd34e (origin/person-a/backend-v03)` → `Branch person-a/backend-v03 (Commit 07040f5)`  [AMBIGUOUS]
  docs/handover/UEBERGABEPROTOKOLL_CHAT_B.md · relation: conceptually_related_to

## Knowledge Gaps
- **158 isolated node(s):** `Bommasani et al. 2021 – Opportunities and risks of foundation models`, `Park et al. 2023 – Generative Agents`, `Arbeitsauftrag 06.11.2026 (Innovationsmethoden)`, `Strobel et al. 2024 – GenAI Taxonomy and Types (HICSS)`, `demo_v03.py / test_v03.py` (+153 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 969 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **22 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Arbeitsstand` connect `Arbeitsstand` to `eigene_stammdaten`, `purge_legacy_cache`, `render_session`, `PROGRESS.md`, `zusage_beleg`, `InvalidEvaluation`, `api_v03.py`, `evaluate_turn`, `FeedbackScreen.tsx`, `scripts`, `useVoice.ts`, `test_coach_v03.py`, `VisitModelAccess`, `build_blablador_core`?**
  _High betweenness centrality (0.195) - this node is a cross-community bridge._
- **Are the 19 inferred relationships involving `Orchestrator` (e.g. with `build_blablador_core()` and `build_provider_core()`) actually correct?**
  _`Orchestrator` has 19 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Bommasani et al. 2021 – Opportunities and risks of foundation models`, `Park et al. 2023 – Generative Agents`, `Arbeitsauftrag 06.11.2026 (Innovationsmethoden)` to the rest of the system?**
  _158 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `MAS-Coding & CrewAI` be split into smaller, more focused modules?**
  _Cohesion score 0.07226890756302522 - nodes in this community are weakly interconnected._
- **Why does `03.12.2026 abends – Lucas (A): Sprachmodus Stufe 2 (ElevenLabs) in der Web-App` connect `useVoice.ts` to `Arbeitsstand`, `SpeechTests`?**
  _High betweenness centrality (0.117) - this node is a cross-community bridge._
- **Are the 20 inferred relationships involving `Modellfehler` (e.g. with `01.12.2026 – Lucas (A): Architekturreview und Aufräumen, Teil 1` and `03.12.2026 Nacht – Lucas (A): Kommentare im gesamten Code (Abgabekriterium „kommentiert“)`) actually correct?**
  _`Modellfehler` has 20 INFERRED edges - model-reasoned connections that need verification._

### Low-confidence Hints
_AMBIGUOUS edges — the extractor was unsure. Verify before acting on these._

- **What is the exact relationship between `A-Stand 73bd34e (origin/person-a/backend-v03)` and `Branch person-a/backend-v03 (Commit 07040f5)`?**
  _Edge tagged AMBIGUOUS (relation: conceptually_related_to) - confidence is low._