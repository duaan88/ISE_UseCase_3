// Typen der HTTP-Schicht v0.3 – Spiegel von ISE_Telefontraining_B/contract_v03.py und docs/API.md.
// Das Frontend liest diese Daten nur und entscheidet keine Fachlogik (Zustände kommen vom Orchestrator).

export type EndReason = 'agreement' | 'user_finished' | 'turn_limit' | 'escalation' | 'user_aborted'
export type TrainingMode = 'training' | 'testing'
export type ModelProvider = 'blablador' | 'groq'
export interface ModelAccessStatus {
  provider: ModelProvider
  status: 'missing' | 'configured' | 'verified'
}

export type FeedbackStatus = 'not_requested' | 'running' | 'ready' | 'failed'
export type SessionStatus = 'active' | 'completed' | 'aborted'

export interface Message {
  id: string
  role: 'customer' | 'trainee'
  turn: number
  text: string
  assisted: boolean
}

export interface Evidence {
  message_id: string
  quote: string
  assisted: boolean
}

export type Level = 'Gezeigt' | 'Teilweise gezeigt' | 'Übungsbedarf' | 'Keine Gelegenheit'

export interface Observation {
  criterion_id: string
  level: Level
  rationale: string
  evidence: Evidence[]
}

export interface Finding {
  criterion_id: string
  text: string
  evidence: Evidence[]
}

export interface CriticalFinding {
  rule_id: string
  reason: string
  evidence: Evidence[]
}

export interface Coaching {
  criterion_id: string
  tip: string
  example: string
}

export interface Feedback {
  rubric_version: string
  snapshot_version: number
  criteria: Observation[]
  strengths: Finding[]
  improvements: Finding[]
  critical_findings: CriticalFinding[]
  next_practice: string | null
  coaching: Coaching | null
}

export interface RatedExercise {
  training_mode: TrainingMode
  criteria: Record<string, Level>
}

export interface OverallFeedback {
  total: number
  by_mode: Record<TrainingMode, number>
  criteria: Record<string, Record<Exclude<Level, 'Keine Gelegenheit'>, number>>
  strengths: string[]
  focus: string | null
  progress: Record<TrainingMode, Record<string, CriterionProgress>>
  practice: string[]
}

export interface CriterionProgress {
  sample_size: number
  earlier: number
  recent: number
}

export interface Difficulty {
  preset: string
  emotional_intensity: number
  technical_complexity: number
  ambiguity: number
  conversational_dynamics: number
  information_load: number
}

export interface SessionView {
  contract_version: string
  session_id: string
  version: number
  usage_mode: 'anonymous'
  training_mode: TrainingMode
  scenario_id: string
  scenario_version: string
  knowledge_version: string
  difficulty: Difficulty
  coach_enabled: boolean
  profile_id: null
  consent_to_store: boolean
  status: SessionStatus
  end_reason: EndReason | null
  snapshot_version: number | null
  messages: Message[]
  feedback_status: FeedbackStatus
  feedback: Feedback | null
  /** Stimmungswort nach der letzten Runde (additiv 03.12.; fehlt bei älterem Backend). */
  customer_mood?: string | null
  /** Stimmung je bestätigter Runde (Figma 19 „Stimmung der Kundin“). */
  mood_history?: { turn: number; mood: string }[]
}

export interface ScenarioOption {
  scenario_id: string
  title: string
  critical_rule: string | null
  /** Höchstzahl der Gesprächsrunden des Falls (fehlt bei älterem Backend). */
  turn_limit?: number
  supports_variants?: boolean
  /** Szenario-Karte, zu der diese Persona-Variante gehört (Figma 06 „+N Personas“). */
  group?: string
  /** Trainingsfokus der Szenario-Karte (Figma 08). */
  focus?: string | null
  /** Geschätzte Dauer in Minuten (Figma 06/08). */
  minutes?: number | null
  /** Karte startet immer mit ihrem Hauptfall statt einer zufälligen Persona. */
  starts_with_main?: boolean
  /** Kurzform des Fokus für den Chip „Fokus: …“ im Briefing (Figma 08). */
  focus_short?: string | null
  /** Fiktive Personenakte (Figma 13/13d); reine Anzeige. */
  case_file?: CaseFile | null
  /** Passendes meineAllianz-Angebot der Karte (Leitfaden-Schritt 5, Figma „Szenario-Daten“). */
  meine_allianz_offer?: MeineAllianzOffer | null
}

/** meineAllianz-Angebot: Bereich für den Knopf in der Akte und Nutzen für die Kundin bzw. den Kunden. */
export interface MeineAllianzOffer {
  label: string
  benefit: string
}

/** Personenakte aus fallakten_v03 (Backend). `null` bei E-Mail/Anschrift = nicht hinterlegt. */
export interface CaseFile {
  kontakt: { name: string; geburtsdatum: string; mobil: string; email: string | null; anschrift: string | null; rolle: string }
  vertrag: { nummer: string; produkt: string; summe: string; versicherte_person: string }
  vorgang: { titel: string; status: string; seit: string }
  meine_allianz: boolean
}

export interface ScenarioVariant {
  scenario_id: string
  template_id: string
  criterion_id: string
}

export interface Options {
  contract_version: string
  scenarios: ScenarioOption[]
  difficulty_presets: Record<string, string>
  training_modes: Record<TrainingMode, string>
  dimensions: Record<string, string>
  criteria: Record<string, string>
  /** Kuratierte Übungsfälle je Kriterium. */
  practice_cases?: Record<string, { scenario_id: string; reason: string }>
  critical_rules: Record<string, { label: string; none_found: string }>
  /** Sprachmodus Stufe 2: ElevenLabs-Stimme im Backend eingerichtet (fehlt bei älterem Backend). */
  cloud_voice?: boolean
}

/** Fehlercodes des Kerns plus INTERNAL_ERROR der API und NETWORK (keine Antwort erhalten). */
export type ErrorCode =
  | 'VALIDATION_ERROR'
  | 'SESSION_NOT_FOUND'
  | 'VERSION_CONFLICT'
  | 'INVALID_STATE'
  | 'MODEL_UNAVAILABLE'
  | 'MODEL_OUTPUT_INVALID'
  | 'INTERNAL_ERROR'
  | 'NETWORK'
