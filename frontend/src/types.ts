export const SenderRole = {
  TENANT: 'tenant',
  LANDLORD: 'landlord',
  CONTRACTOR: 'contractor',
  PROSPECT: 'prospect',
  INTERNAL_STAFF: 'internal_staff',
  LEGAL_REGULATOR: 'legal_regulator',
  UNKNOWN: 'unknown',
} as const
export type SenderRole = (typeof SenderRole)[keyof typeof SenderRole]

export const UrgencyLevel = {
  CRITICAL: 'critical',
  HIGH: 'high',
  MEDIUM: 'medium',
  LOW: 'low',
} as const
export type UrgencyLevel = (typeof UrgencyLevel)[keyof typeof UrgencyLevel]

export const MessageIntent = {
  MAINTENANCE_REQUEST: 'maintenance_request',
  RENT_PAYMENT_ISSUE: 'rent_payment_issue',
  LEGAL_COMPLIANCE: 'legal_compliance',
  LEASE_QUESTION: 'lease_question',
  MUNDANE_QUESTION: 'mundane_question',
  COMPLAINT: 'complaint',
  SCHEDULING: 'scheduling',
  PROSPECT_INQUIRY: 'prospect_inquiry',
  CONTRACTOR_UPDATE: 'contractor_update',
  ESCALATION: 'escalation',
  GENERAL_INQUIRY: 'general_inquiry',
} as const
export type MessageIntent = (typeof MessageIntent)[keyof typeof MessageIntent]

export const RiskTag = {
  HABITABILITY: 'habitability',
  SAFETY: 'safety',
  LEGAL: 'legal',
  FINANCIAL: 'financial',
  REPUTATIONAL: 'reputational',
} as const
export type RiskTag = (typeof RiskTag)[keyof typeof RiskTag]

export interface RecommendedAction {
  action: string
  owner: string
  due_urgency: string
}

export interface TriageResult {
  id: string
  thread_id?: string | null
  sender_name: string
  sender_role: SenderRole
  sender_confidence: number
  property_name: string | null
  unit_identifier: string | null
  intent: MessageIntent
  topic_summary: string
  extracted_dates: string[]
  extracted_amounts: string[]
  extracted_entities: string[]
  urgency: UrgencyLevel
  risk_tags: RiskTag[]
  urgency_rationale: string
  overall_confidence: number
  recommended_actions: RecommendedAction[]
  is_mundane_question: boolean
  auto_response_draft: string | null
  knowledge_base_citations: string[]
  reasoning: string
  evidence_snippets: string[]
  memory_references: string[]
  contradictions_detected: string[]
  missing_information: string[]
  original_subject: string
  timestamp: string
  priority_reasons?: string[]
}

export interface OutreachRequest {
  auto_send: boolean
  max_recipients?: number
  user_request?: string | null
  selected_recipients?: string[]
}

export interface OutreachDraft {
  target_type: string
  recipient: string
  subject: string
  body: string
  channel: string
  send_now: boolean
}

export interface DispatchRecord {
  recipient: string
  channel: string
  status: string
  sent_at: string
  message_id?: string | null
  subject?: string | null
}

export interface OutreachResponse {
  workflow_run_id: string
  status: string
  urgency: string | null
  sift_summary: string | null
  drafts: OutreachDraft[]
  sent_messages: DispatchRecord[]
  errors: string[]
}

export interface AuditLogEntry {
  id: string
  thread_id: string
  timestamp_utc: string
  message_summary: string
  sender_role: string
  intent: string
  urgency_level: string
  risk_tags: string[]
  confidence_score: number
  autonomy_threshold_at_decision: number
  routing_decision: 'AUTO_TRIAGED' | 'HUMAN_REVIEW_REQUIRED'
  recommended_action: string
  human_override: string | null
  final_action_taken: string | null
  manager_id: string | null
}

export interface KnowledgeBaseEntry {
  id: string
  property_id: string
  category: string
  question: string
  answer: string
}

export interface ThreadMessageRecord {
  id: string
  property_id?: string | null
  sent_at: string
  sender_display: string
  subject?: string | null
  body: string
  source_label?: string | null
  direction: 'inbound' | 'outbound' | string
  to_recipients: string[]
  cc_recipients: string[]
}

export interface ThreadDetail {
  id: string
  property_id?: string | null
  status: string
  summary?: string | null
  urgency: UrgencyLevel
  messages: ThreadMessageRecord[]
  assessments: Array<{
    id: string
    urgency: UrgencyLevel
    summary: string
    rationale: string
  }>
}

export interface AnswerSource {
  type: string
  summary: string
}

export interface AnswerResult {
  id: string
  mode: 'question'
  answer: string
  sources: AnswerSource[]
  suggested_followups: string[]
  property_name: string
  timestamp: string
}

export interface ProcessMessageResponse {
  mode: 'triage' | 'question'
  triage: TriageResult | null
  answer: AnswerResult | null
}
