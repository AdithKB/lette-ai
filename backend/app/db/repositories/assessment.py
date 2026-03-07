import uuid
from typing import Optional, List
from sqlalchemy.orm import Session

from backend.app.db.models.assessment import Assessment, AssessmentEvidence
from backend.app.db.models.recommended_action import RecommendedAction
from backend.app.db.models.thread import Thread
from backend.app.db.repositories.base import BaseRepository
from backend.app.schemas.workflow.triage import TriageOutputSchema

class AssessmentRepository(BaseRepository[Assessment]):
    def __init__(self, db: Session):
        super().__init__(Assessment, db)

    def save_assessment_result(
        self, 
        thread_id: uuid.UUID, 
        workflow_run_id: str, 
        result: TriageOutputSchema
    ) -> Assessment:
        """
        Persist a full triage output schema into Assessment, RecommendedActions, and Evidence.
        """
        # 1. Create Assessment
        assessment = Assessment(
            thread_id=thread_id,
            workflow_run_id=workflow_run_id,
            topic=result.topic,
            intent=result.intent,
            sender_classification_json=result.sender_classification,
            structured_extraction_json=result.extracted_entities,
            urgency_level=result.urgency,
            risk_tags_json=result.risk_tags,
            summary_text=result.summary,
            rationale_text=result.rationale,
            missing_information_json=result.missing_information,
            contradictions_json=result.contradictions,
            policy_flags_json=result.policy_flags,
            confidence_score=result.confidence_score,
            review_required=result.review_required,
        )
        self.db.add(assessment)
        self.db.flush() # Get assessment.id

        # 2. Add Recommended Actions
        for ra in result.recommended_actions:
            action = RecommendedAction(
                assessment_id=assessment.id,
                action_text=f"{ra.action_type}: {ra.description}",
                suggested_owner=ra.suggested_owner,
                target_response_window=ra.due_target,
            )
            self.db.add(action)

        # 3. Add Evidence
        for ev in result.evidence:
            evidence = AssessmentEvidence(
                assessment_id=assessment.id,
                message_id=ev.message_id,
                evidence_kind=ev.evidence_kind,
                snippet_text=ev.snippet_text
            )
            self.db.add(evidence)
            
        # 4. Update Thread summary/urgency
        thread = self.db.get(Thread, thread_id)
        if thread:
            thread.urgency_level = result.urgency
            thread.risk_tags_json = list(set((thread.risk_tags_json or []) + result.risk_tags))
            thread.summary_text = result.summary
            self.db.add(thread)

        self.db.commit()
        self.db.refresh(assessment)
        return assessment
