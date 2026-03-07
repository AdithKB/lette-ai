from enum import Enum


class ActorType(str, Enum):
    TENANT = "tenant"
    LANDLORD = "landlord"
    CONTRACTOR = "contractor"
    PROSPECT = "prospect"
    INTERNAL = "internal"
    LEGAL = "legal"
    SYSTEM = "system"
    EXTERNAL = "external"
    UNKNOWN = "unknown"

class ActorResolutionStatus(str, Enum):
    RESOLVED = "resolved"
    AMBIGUOUS = "ambiguous"
    UNKNOWN = "unknown"


class ActorResolutionSource(str, Enum):
    AUTOMATED = "automated"
    MANUAL_CORRECTION = "manual_correction"


class UrgencyLevel(str, Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class CaseStatus(str, Enum):
    NEW = "new"
    IN_PROGRESS = "in_progress"
    WAITING = "waiting"
    RESOLVED = "resolved"


class ActionStatus(str, Enum):
    PROPOSED = "proposed"
    APPROVED = "approved"
    REJECTED = "rejected"
    COMPLETED = "completed"


class PropertyType(str, Enum):
    RESIDENTIAL = "residential"
    COMMERCIAL = "commercial"
    INDUSTRIAL = "industrial"
    MIXED = "mixed"


class LeaseStatus(str, Enum):
    ACTIVE = "active"
    EXPIRED = "expired"
    TERMINATED = "terminated"
    PENDING = "pending"


class CaseType(str, Enum):
    MAINTENANCE = "maintenance"
    PAYMENT = "payment"
    LEGAL = "legal"
    INQUIRY = "inquiry"
    COMPLAINT = "complaint"
    OTHER = "other"


class IngestionStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class MessageSourceLabel(str, Enum):
    EMAIL = "email"
    SMS = "sms"
    PORTAL = "portal"
    CALL_TRANSCRIPT = "call_transcript"
    MANUAL = "manual"


class IntakeStatus(str, Enum):
    RECEIVED = "received"
    PARTIAL_INTAKE = "partial_intake"
    REJECTED = "rejected"
    DUPLICATE = "duplicate"
    QUARANTINED = "quarantined"


class EvidenceKind(str, Enum):
    TEXT_SNIPPET = "text_snippet"
    DOCUMENT_REFERENCE = "document_reference"
    HISTORICAL_FACT = "historical_fact"
    DATE_REFERENCE = "date_reference"
    MONETARY_AMOUNT = "monetary_amount"
    ENTITY_NAME = "entity_name"


class RiskTag(str, Enum):
    """Risk categories attached to a triage assessment."""
    HABITABILITY = "habitability"
    SAFETY = "safety"
    LEGAL = "legal"
    FINANCIAL = "financial"
    REPUTATIONAL = "reputational"


class MessageIntent(str, Enum):
    """Primary intent extracted from a message thread."""
    MAINTENANCE_REQUEST = "maintenance_request"
    RENT_PAYMENT_ISSUE = "rent_payment_issue"
    LEGAL_COMPLIANCE = "legal_compliance"
    LEASE_QUESTION = "lease_question"
    MUNDANE_QUESTION = "mundane_question"
    COMPLAINT = "complaint"
    SCHEDULING = "scheduling"
    PROSPECT_INQUIRY = "prospect_inquiry"
    CONTRACTOR_UPDATE = "contractor_update"
    ESCALATION = "escalation"
    GENERAL_INQUIRY = "general_inquiry"


class OverrideTargetType(str, Enum):
    ASSESSMENT = "assessment"
    RECOMMENDED_ACTION = "recommended_action"
    CASE = "case"


class AggregateType(str, Enum):
    PROPERTY = "property"
    UNIT = "unit"
    ACTOR = "actor"
    LEASE = "lease"
    MESSAGE = "message"
    THREAD = "thread"
    CASE = "case"
    DOCUMENT = "document"
    ASSESSMENT = "assessment"
    RECOMMENDED_ACTION = "recommended_action"
    OVERRIDE = "override"


class EventType(str, Enum):
    CREATED = "created"
    UPDATED = "updated"
    DELETED = "deleted"
    STATUS_CHANGED = "status_changed"
    ASSIGNED = "assigned"
    OVERRIDDEN = "overridden"
    ACTION_TAKEN = "action_taken"


# --- Frontend-facing enums (mirrors frontend/src/types.ts) ---


class SenderRole(str, Enum):
    TENANT = "tenant"
    LANDLORD = "landlord"
    CONTRACTOR = "contractor"
    PROSPECT = "prospect"
    INTERNAL_STAFF = "internal_staff"
    LEGAL_REGULATOR = "legal_regulator"
    UNKNOWN = "unknown"


class MessageIntent(str, Enum):
    MAINTENANCE_REQUEST = "maintenance_request"
    RENT_PAYMENT_ISSUE = "rent_payment_issue"
    LEGAL_COMPLIANCE = "legal_compliance"
    LEASE_QUESTION = "lease_question"
    MUNDANE_QUESTION = "mundane_question"
    COMPLAINT = "complaint"
    SCHEDULING = "scheduling"
    PROSPECT_INQUIRY = "prospect_inquiry"
    CONTRACTOR_UPDATE = "contractor_update"
    ESCALATION = "escalation"
    GENERAL_INQUIRY = "general_inquiry"


class RiskTag(str, Enum):
    HABITABILITY = "habitability"
    SAFETY = "safety"
    LEGAL = "legal"
    FINANCIAL = "financial"
    REPUTATIONAL = "reputational"
