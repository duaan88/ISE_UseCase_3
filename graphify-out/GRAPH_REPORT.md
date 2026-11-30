# Graph Report - docs  (2026-11-30)

## Corpus Check
- Corpus is ~8,085 words - fits in a single context window. You may not need a graph.

## Summary
- 420 nodes · 504 edges · 33 communities (32 shown, 1 thin omitted)
- Extraction: 88% EXTRACTED · 11% INFERRED · 0% AMBIGUOUS · INFERRED: 57 edges (avg confidence: 0.8)
- Token cost: 758,953 input · 7,000 output

## Community Hubs (Navigation)
- Backend v0.3 & Datenvertrag
- MAS-Coding & CrewAI
- Kursrahmen & Case-Scope
- Double Diamond & UX-Tests
- Allianz Praxis-Cases
- Szenario-Engine & Kunden-Agent
- Innovation & Hemmnisse
- Kursablauf & Workshops
- Generative Modellarchitekturen
- Techstack Backend
- GenAI Ebenenmodell
- Design Thinking & Personas
- GenAI Risiken & Alignment
- Bewertung & Deliverables
- GenAI Definitionen
- Halluzination & Prompting
- Rechte & Verantwortung
- UX/UI Workshop KXL
- BISE Forschungsagenda
- Morphologische Box Kern
- Soziotechnische GenAI-Sicht
- Agentenrolle & Architektur
- Ausführungsbeschränkungen
- Interaktionsstruktur
- Beteiligte Agenten
- Prozessspezifikation
- System Insights
- Tools-Dimension
- Memory-Dimension
- Scrum & Teamorganisation
- Common Ground
- Personas Lea & Thomas
- ILIAS Kurs-Guidelines

## God Nodes (most connected - your core abstractions)
1. `Ergaenzende Erklaerungen zur Morphologischen Box` - 15 edges
2. `Deterministischer Python-Orchestrator (orchestrator_v03.py)` - 14 edges
3. `Information Systems Engineering (Modul)` - 11 edges
4. `UX Research & Testing Methods` - 10 edges
5. `Glossar Schlüsselkonzepte (Table 1)` - 10 edges
6. `Backend-Techstack` - 10 edges
7. `Datenvertrag v0.3 (contract_v03.py)` - 9 edges
8. `Innovation (Definition)` - 9 edges
9. `Masterprompt ISE Use Case 3` - 8 edges
10. `Backend-Prototyp mit simplem Frontend` - 8 edges

## Surprising Connections (you probably didn't know these)
- `Model Layer (General Purpose vs. Customized)` --semantically_similar_to--> `Generative AI Model (Model-Level)`  [INFERRED] [semantically similar]
  lecture/EM_Catchword_GenAI.pdf → lecture/BISE_Catchword_GenAI.pdf
- `Coding-Workshop 30.10.2026 (MAS-Programmierung)` --conceptually_related_to--> `Morphologische Box: Orchestrierungsspektrum GenAI-basierter Multi-Agentensysteme`  [INFERRED]
  lecture/Arbeitsauftrag_06.11.2026.pdf → lecture/Morphologische Box (1).pdf
- `Referenztranskripte (gut/mittel/problematisch je Fall)` --semantically_similar_to--> `Fixtures beispiele/v03 (regular, emotional, unclear)`  [INFERRED] [semantically similar]
  handover/ISE_Use_Case_3_Prompt.md → handover/ISE_Uebergabe_Chat_A.md
- `A-Stand 73bd34e (origin/person-a/backend-v03)` --conceptually_related_to--> `Branch person-a/backend-v03 (Commit 07040f5)`  [AMBIGUOUS]
  handover/UEBERGABEPROTOKOLL_CHAT_B.md → handover/ISE_Uebergabe_Chat_A.md
- `Rubrik provisional-0.1 (Empathie, Anliegenklärung, nächster Schritt)` --shares_data_with--> `evaluation_v03.py (Bewertung Person B)`  [INFERRED]
  handover/UEBERGABEPROTOKOLL_CHAT_B.md → handover/ISE_Use_Case_3_Uebergabeprotokoll.md

## Hyperedges (group relationships)
- **v0.3-Ablauf: Orchestrator steuert Kunden- und Bewertungs-Agent über Vertrag** — handover_ise_uebergabe_chat_a_orchestrator, handover_ise_uebergabe_chat_a_kunden_agent, handover_ise_uebergabe_chat_a_bewertungs_agent, handover_ise_uebergabe_chat_a_contract_v03, handover_ise_uebergabe_chat_a_completed_snapshot [EXTRACTED 1.00]
- **Belegtes Feedback: Bewertung, Rubrik, Wissen, Belegvalidierung** — handover_ise_use_case_3_uebergabeprotokoll_evaluation_v03, handover_uebergabeprotokoll_chat_b_rubric_provisional_0_1, handover_ise_use_case_3_uebergabeprotokoll_wissen_synthetisch, handover_ise_use_case_3_prompt_belegvalidierung, handover_ise_uebergabe_chat_a_feedback [INFERRED 0.85]
- **Integration und Abnahme bis Hackathon** — handover_uebergabeprotokoll_chat_b_commit_a45003a, handover_ise_use_case_3_uebergabeprotokoll_gemeinsame_abnahme, handover_ise_use_case_3_uebergabeprotokoll_live_abnahme, handover_ise_use_case_3_prompt_hackathon_plan [INFERRED 0.75]
- **Kursablauf Kick-off bis Hackathon** — lecture_00_kickoff_16_10_2026_kickoff, lecture_00_kickoff_16_10_2026_ws_innovation, lecture_00_kickoff_16_10_2026_ws_uiux, lecture_00_kickoff_16_10_2026_ws_coding, lecture_00_kickoff_16_10_2026_hackathon [EXTRACTED 1.00]
- **Bewertungsschema (75/15/10)** — lecture_00_kickoff_16_10_2026_deliverables, lecture_00_kickoff_16_10_2026_grading_prototypes_75, lecture_00_kickoff_16_10_2026_grading_pitch_15, lecture_00_kickoff_16_10_2026_grading_report_10 [EXTRACTED 1.00]
- **Lösungsidee Use Case 3** — lecture_00_kickoff_16_10_2026_use_case_3, lecture_00_kickoff_16_10_2026_training_bot, lecture_00_kickoff_16_10_2026_case_dropdown, lecture_00_kickoff_16_10_2026_optional_ai_feedback [EXTRACTED 1.00]
- **Innovation = Neuheit + Umsetzung + Nutzen** — lecture_2026_11_06_innovationsmethoden_innovation, lecture_2026_11_06_innovationsmethoden_neuheit, lecture_2026_11_06_innovationsmethoden_umsetzung, lecture_2026_11_06_innovationsmethoden_nutzen [EXTRACTED 1.00]
- **Innovationsmethoden des Workshops** — lecture_2026_11_06_innovationsmethoden_design_thinking, lecture_2026_11_06_innovationsmethoden_double_diamond, lecture_2026_11_06_innovationsmethoden_persona, lecture_2026_11_06_innovationsmethoden_value_proposition_canvas [EXTRACTED 1.00]
- **Value Proposition Canvas: Value Map trifft Customer Profile** — lecture_2026_11_06_innovationsmethoden_value_proposition_canvas, lecture_2026_11_06_innovationsmethoden_value_map, lecture_2026_11_06_innovationsmethoden_customer_profile, lecture_2026_11_06_innovationsmethoden_mensa_app_example [EXTRACTED 1.00]
- **Drei Hauptkategorien der Morphologischen Box** — lecture_30_10_2026_workshop_coding_morphological_box, lecture_30_10_2026_workshop_coding_task_representation, lecture_30_10_2026_workshop_coding_agent_architectures, lecture_30_10_2026_workshop_coding_delegation_mechanisms [EXTRACTED 1.00]
- **CrewAI-Bausteine: Agent, Task, Tools, Crew mit Interaktionsstruktur** — lecture_30_10_2026_workshop_coding_crewai_core_concepts, lecture_30_10_2026_workshop_coding_agent_task_instantiation, lecture_30_10_2026_workshop_coding_crewai_tools, lecture_30_10_2026_workshop_coding_interaction_structures [EXTRACTED 1.00]
- **Uebungsablauf: Crew mit PDF-Tool, dann Streamlit-Frontend** — lecture_30_10_2026_workshop_coding_task1_pdf_crew, lecture_30_10_2026_workshop_coding_task2_streamlit, lecture_30_10_2026_workshop_coding_streamlit, lecture_30_10_2026_workshop_coding_crewai [EXTRACTED 1.00]
- **Discover-Define-Develop-Deliver Prozess** — lecture_kxl___uni_hohenheim_nov__2026_discover, lecture_kxl___uni_hohenheim_nov__2026_define, lecture_kxl___uni_hohenheim_nov__2026_develop, lecture_kxl___uni_hohenheim_nov__2026_deliver, lecture_kxl___uni_hohenheim_nov__2026_entwickeln_live_gehen [EXTRACTED 1.00]
- **Journey Map -> User Flow -> Wireframe -> Screendesign** — lecture_kxl___uni_hohenheim_nov__2026_user_journey_mapping, lecture_kxl___uni_hohenheim_nov__2026_user_flow, lecture_kxl___uni_hohenheim_nov__2026_wireframe, lecture_kxl___uni_hohenheim_nov__2026_screendesign [INFERRED 0.75]
- **Schichtensicht auf GenAI-Systeme (Model/System/Application bzw. Model/Connection/Application)** — lecture_bise_catchword_genai_model_level, lecture_bise_catchword_genai_system_level, lecture_bise_catchword_genai_application_level, lecture_em_catchword_genai_model_layer, lecture_em_catchword_genai_connection_layer, lecture_em_catchword_genai_application_layer [INFERRED 0.85]
- **Kern-Architekturen generativer Modelle (GAN, VAE, Transformer/LLM, Diffusion)** — lecture_em_catchword_genai_gan, lecture_em_catchword_genai_vae, lecture_em_catchword_genai_transformer_llm, lecture_em_catchword_genai_ldm, lecture_em_catchword_genai_dgm [EXTRACTED 1.00]
- **Limitationen/Herausforderungen von GenAI über beide Papers** — lecture_bise_catchword_genai_incorrect_outputs, lecture_bise_catchword_genai_bias_fairness, lecture_bise_catchword_genai_copyright, lecture_bise_catchword_genai_environmental, lecture_em_catchword_genai_hallucinations, lecture_em_catchword_genai_bias, lecture_em_catchword_genai_transparency, lecture_em_catchword_genai_misuse, lecture_em_catchword_genai_societal_impact [INFERRED 0.85]
- **Task representation dimensions** — lecture_morphologische_box__1__task_representation, lecture_morphologische_box__1__process_specification, lecture_morphologische_box__1__execution_constraints, lecture_morphologische_box__1__participating_agents [EXTRACTED 1.00]
- **Agent architecture dimensions** — lecture_morphologische_box__1__agent_architectures, lecture_morphologische_box__1__role, lecture_morphologische_box__1__tools, lecture_morphologische_box__1__additional_knowledge_base, lecture_morphologische_box__1__memory, lecture_morphologische_box__1__system_insights [EXTRACTED 1.00]
- **Delegation mechanism dimensions** — lecture_morphologische_box__1__delegation_mechanisms, lecture_morphologische_box__1__responsibility_distribution, lecture_morphologische_box__1__rights_distribution, lecture_morphologische_box__1__interaction_structure [EXTRACTED 1.00]

## Communities (33 total, 1 thin omitted)

### Community 0 - "Backend v0.3 & Datenvertrag"
Cohesion: 0.06
Nodes (38): Bewertungs-Agent (nur auf Abruf), Branch person-a/backend-v03 (Commit 07040f5), CompletedSessionSnapshot (Abschluss-Snapshot), Datenvertrag v0.3 (contract_v03.py), demo_v03.py / test_v03.py, Übergabeprotokoll Chat A (29.11.2026), EvaluationInput (snapshot, rubric, scenario_reference), Feedback (criteria, strengths, improvements, Belege) (+30 more)

### Community 1 - "MAS-Coding & CrewAI"
Cohesion: 0.07
Nodes (31): Agent Architectures pro Agent (Role, Tools, Knowledge Base, Memory, System Insights), Instanziierung von Agent und Task (CrewAI), KI-Coding-Tools (Claude Code, Cursor, Codex, Google Antigravity, GitHub Copilot), KI-basierter Software-Agent, Multi-Agent AI verschiebt Automatisierungsgrenze von Wissensarbeit, LLM-Kontextfenster / Context Engineering, Ablauf ISE (Kick-off, Coding, Innovationsmethoden, UI/UX, Hackathon 02.-04.12.2026), CrewAI (+23 more)

### Community 2 - "Kursrahmen & Case-Scope"
Cohesion: 0.08
Nodes (26): KI-Agent, KI-Taxonomie: ML, GenAI, LLMs, Agents, Bots, Backend-Prototyp mit simplem Frontend, Blablador (GenAI-Modelle per API, Empfehlung ALIAS-FAST), Case-Mitteilung bis 31.10.2026, Chatbot, Ablauf der Lehrveranstaltung, CrewAI (+18 more)

### Community 3 - "Double Diamond & UX-Tests"
Cohesion: 0.08
Nodes (27): A/B Testing, Allianz, Focus Groups & Co-Creation Workshops, Concept Testing, Define, Deliver, Develop, Discover (+19 more)

### Community 4 - "Allianz Praxis-Cases"
Cohesion: 0.09
Nodes (19): Allianz Leben (Praxispartner), Case-Vorschlag 1: Social-Media-Monitoring, Case-Vorschlag 2: KI-Chatbot für Allianz-MA im Kundenservice, Case-Vorschlag 4: Live-Support bei der Kundengesprächsführung, Anwendungsfälle per Dropdown (z. B. Mein Geld ist noch nicht da, BU-Leistungen), FIM Forschungsinstitut für Informationsmanagement, Fraunhofer FIT, Institutsteil Wirtschaftsinformatik, Prof. Dr. Henner Gimpel (+11 more)

### Community 5 - "Szenario-Engine & Kunden-Agent"
Cohesion: 0.10
Nodes (21): Blablador (BLABLADOR_API_KEY, BLABLADOR_MODEL), Älterer FastAPI-Prototyp (app.py, index.html, training.py), Fixtures beispiele/v03 (regular, emotional, unclear), Kunden-Agent (customer_v03.py), SQLite-Lernprofil (lernprofil.py, älter), Fall missing_followup (Samir, fehlende Rückmeldung), Offen: Erkennung freier Paraphrasen und Live-Test, Fall payout_missing (Petra, verzögerte Auszahlung) (+13 more)

### Community 6 - "Innovation & Hemmnisse"
Cohesion: 0.10
Nodes (21): Workshop-Agenda (Allianz, Cases, Innovation, Methoden, Hands on), Agiles Arbeiten, Innovationsbeispiele Allianz (AI-Ausweiserkennung, AI-Tools wie Claude Code, Scanner-App), Allianz Lebensversicherungs-AG, Purpose: We secure your future, Hemmnis: Kannibalisierung alter Produkte, Hemmnis: Kundenfeedback (Henry Ford, schnellere Pferde), Hemmnis: Zurückliegende Erfahrungen (Nokia) (+13 more)

### Community 7 - "Kursablauf & Workshops"
Cohesion: 0.12
Nodes (17): Ablauf der Lehrveranstaltung ISE, Coding-Workshop 30.10.2026 (MAS-Programmierung), Arbeitsauftrag 06.11.2026 (Innovationsmethoden), Aufgabe: Figma-Studierendenaccount anlegen und 1-2 App-Screens nachbauen, Hackathon 02.-04.12.2026 (Prototyp Frontend & Backend, Pitch), Innovationsmethoden 06.11.2026, Kaiser X Labs, Kick-off 16.10.2026 (+9 more)

### Community 8 - "Generative Modellarchitekturen"
Cohesion: 0.19
Nodes (15): Diffusion Probabilistic Models, Generative Adversarial Network (GAN), Glossar Schlüsselkonzepte (Table 1), (Large) Language Model, Sequence-to-Sequence (seq2seq), Transformer (Self-Attention), Variational Autoencoder (VAE), Vaswani et al. 2017 – Attention is all you need (+7 more)

### Community 9 - "Techstack Backend"
Cohesion: 0.14
Nodes (14): Backend-Techstack, Blablador (GenAI-Modelle, AI@JSC), Git, GitHub Copilot, LangChain, Pinecone (Vektordatenbank), PyCharm oder Visual Studio Code, Python (+6 more)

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

### Community 14 - "GenAI Definitionen"
Cohesion: 0.25
Nodes (9): Definition Generative AI (neuer Content aus Trainingsdaten), Generative vs. diskriminative Modellierung, Generative AI (BISE Catchword, Feuerriegel et al. 2024), Teubner et al. 2023 – Welcome to the era of ChatGPT, Prozedurale Unterschiede generative vs. diskriminative AI (Fig. 2), Output-Modalitäten: Text, Bild, Video, Code, Audio, Sonstige (Table 2), Generative artificial intelligence (Electronic Markets Fundamentals, Banh & Strobel 2023), Strobel et al. 2024 – GenAI Taxonomy and Types (HICSS) (+1 more)

### Community 15 - "Halluzination & Prompting"
Cohesion: 0.28
Nodes (7): Domänenspezifische Anpassung & Zuverlässigkeit (Decision Analytics), Incorrect Outputs / Hallucination, Ji et al. 2023 – Survey of hallucination in NLG, Prompt Learning, Kerneigenschaften Generativity und Variance, Hallucinations, Prompting & Prompt Engineering

### Community 16 - "Rechte & Verantwortung"
Cohesion: 0.22
Nodes (7): Responsibility distribution (Exclusive), Responsibility distribution: Emergent, Responsibility distribution: Preassigned, Rights distribution (Exclusive), Rights distribution: Centralized, Rights distribution: Emergent, Rights distribution: Preassigned

### Community 17 - "UX/UI Workshop KXL"
Cohesion: 0.25
Nodes (8): KXL @ Uni Hohenheim Workshop (Nov. 2026), Good or Bad UX? Exercise, IBM Design Icons (CC BY 4.0), The Intuitive Game / User Inyerface, Eure Praxis-Cases (2 min pro Gruppe), User Interface (UI), User Experience (UX), Technology-Business-Human UX Triad

### Community 18 - "BISE Forschungsagenda"
Cohesion: 0.25
Nodes (8): Design Principles für GenAI-Systeme (ISE & Technology), HCI: personalisierte interaktive Trainingsmaterialien & User Assistance, Neue Generation von Process Guidance Systems (BPM), BISE-Forschungsagenda nach Departments (Table 2), Shadow IT & API-Management (Enterprise Engineering), GenAI statt Wizard-of-Oz-Experimente für virtuelle Assistenten, Unterstützung von Kundenservice-Mitarbeitenden (Brynjolfsson et al. 2023), Weisz et al. 2023 – Design principles for GenAI applications

### Community 19 - "Morphologische Box Kern"
Cohesion: 0.32
Nodes (6): Ergaenzende Erklaerungen zur Morphologischen Box, CrewAI, Delegation mechanisms (per agent group), Morphologische Box: Orchestrierungsspektrum GenAI-basierter Multi-Agentensysteme, Spektrum Human control bis System autonomy, Task representation (per sub-process)

### Community 20 - "Soziotechnische GenAI-Sicht"
Cohesion: 0.33
Nodes (6): Agentic IT Artifacts (Baird & Maruping 2021), Co-Creation statt Delegation, Hybrid Intelligence (Dellermann et al. 2019), Park et al. 2023 – Generative Agents, Socio-Technical View on Generative AI, Theory of Mind / Theory of the Artificial Mind

### Community 21 - "Agentenrolle & Architektur"
Cohesion: 0.33
Nodes (4): Agent architectures (per agent), Role (Exclusive), Role: Generalist, Role: Specialist

### Community 22 - "Ausführungsbeschränkungen"
Cohesion: 0.33
Nodes (5): Execution constraints (Exclusive), Execution constraints: None, Execution constraints: Soft, Execution constraints: Strict, Execution constraints: Strict & Soft

### Community 23 - "Interaktionsstruktur"
Cohesion: 0.33
Nodes (5): Interaction structure (Exclusive), Interaction structure: Centralized, Interaction structure: Deterministic, Interaction structure: Emergent, Responsibility distribution: Centralized

### Community 24 - "Beteiligte Agenten"
Cohesion: 0.33
Nodes (5): Participating agents (Partly exclusive), Participating agents: Agent generation at runtime, Participating agents: Agent marketplace integration, Participating agents: Dedicated, Participating agents: Defined pool

### Community 25 - "Prozessspezifikation"
Cohesion: 0.33
Nodes (5): Process specification (Exclusive), Process specification: Declarative process modelling, Process specification: Imperative process modelling, Process specification: None, Process specification: Reference process provision

### Community 26 - "System Insights"
Cohesion: 0.33
Nodes (5): System insights (Partly exclusive), System insights: Global observations, System insights: Selected observations, System insights: Self-knowledge, System insights: Specified transparency

### Community 27 - "Tools-Dimension"
Cohesion: 0.33
Nodes (5): Tools (Partly exclusive), Tools: Dedicated, Tools: Defined pool, Tools: Tool generation at runtime, Tools: Tool marketplace integration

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

## Ambiguous Edges - Review These
- `Branch person-a/backend-v03 (Commit 07040f5)` → `A-Stand 73bd34e (origin/person-a/backend-v03)`  [AMBIGUOUS]
  handover/UEBERGABEPROTOKOLL_CHAT_B.md · relation: conceptually_related_to

## Knowledge Gaps
- **158 isolated node(s):** `SessionView`, `Umsetzungskonzept.docx (CrewAI, vier Agenten)`, `demo_v03.py / test_v03.py`, `ISE_Use_Case_3_Anforderungen.txt (25.11.2026)`, `Persona Lea Schneider (Berufseinsteigerin)` (+153 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 177 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **1 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Morphologische Box: Orchestrierungsspektrum GenAI-basierter Multi-Agentensysteme` connect `Morphologische Box Kern` to `Agentenrolle & Architektur`, `Kursablauf & Workshops`?**
  _High betweenness centrality (0.026) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `Information Systems Engineering (Modul)` (e.g. with `KI verändert Arbeitswelt (Automatisierungspotenzial)` and `Hybride Intelligenz`) actually correct?**
  _`Information Systems Engineering (Modul)` has 2 INFERRED edges - model-reasoned connections that need verification._
- **What connects `SessionView`, `Umsetzungskonzept.docx (CrewAI, vier Agenten)`, `demo_v03.py / test_v03.py` to the rest of the system?**
  _158 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Backend v0.3 & Datenvertrag` be split into smaller, more focused modules?**
  _Cohesion score 0.058279370952821465 - nodes in this community are weakly interconnected._
- **Why does `Deterministischer Python-Orchestrator (orchestrator_v03.py)` connect `Backend v0.3 & Datenvertrag` to `Szenario-Engine & Kunden-Agent`?**
  _High betweenness centrality (0.016) - this node is a cross-community bridge._
- **Should `MAS-Coding & CrewAI` be split into smaller, more focused modules?**
  _Cohesion score 0.07226890756302522 - nodes in this community are weakly interconnected._

### Low-confidence Hints
_AMBIGUOUS edges — the extractor was unsure. Verify before acting on these._

- **What is the exact relationship between `Branch person-a/backend-v03 (Commit 07040f5)` and `A-Stand 73bd34e (origin/person-a/backend-v03)`?**
  _Edge tagged AMBIGUOUS (relation: conceptually_related_to) - confidence is low._