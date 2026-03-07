import uuid
from collections.abc import Iterable
from typing import Optional

from sqlalchemy import Select, and_, false, or_, select
from sqlalchemy.orm import Session, joinedload

from backend.app.db.models.actor import Actor
from backend.app.db.models.actor_resolution import ActorResolutionCorrectionRule, ActorResolutionDecision
from backend.app.db.models.case import Case
from backend.app.db.models.document import Document
from backend.app.db.models.lease import Lease
from backend.app.db.models.message import Message
from backend.app.db.models.property import Property
from backend.app.db.models.unit import Unit
from backend.app.domain.enums import CaseStatus
from backend.app.schemas.api.entities import (
    EntityCaseRecord,
    EntityCommunicationRecord,
    EntityCorrectionRecord,
    EntityDocumentRecord,
    EntityKeyFact,
    EntityRelationshipRecord,
    EntitySnapshot,
    EntityUncertaintyRecord,
    EntityWorkspaceDetail,
    EntityWorkspaceType,
)


class EntityWorkspaceRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_workspace(
        self, entity_type: EntityWorkspaceType, entity_id: uuid.UUID, *, message_limit: int = 25
    ) -> Optional[EntityWorkspaceDetail]:
        if entity_type in {EntityWorkspaceType.TENANT, EntityWorkspaceType.LANDLORD, EntityWorkspaceType.CONTRACTOR}:
            return self._build_actor_workspace(entity_type, entity_id, message_limit=message_limit)
        if entity_type == EntityWorkspaceType.PROPERTY:
            return self._build_property_workspace(entity_id, message_limit=message_limit)
        if entity_type == EntityWorkspaceType.UNIT:
            return self._build_unit_workspace(entity_id, message_limit=message_limit)
        if entity_type == EntityWorkspaceType.LEASE:
            return self._build_lease_workspace(entity_id, message_limit=message_limit)
        return None

    def _build_actor_workspace(
        self, entity_type: EntityWorkspaceType, actor_id: uuid.UUID, *, message_limit: int
    ) -> Optional[EntityWorkspaceDetail]:
        actor = self.db.get(Actor, actor_id)
        if actor is None:
            return None
        if entity_type.value != actor.actor_type.value:
            return None

        messages = self._list_messages(
            select(Message).where(Message.sender_actor_id == actor.id).order_by(Message.sent_at.desc()),
            limit=message_limit,
        )
        message_ids = {m.id for m in messages}
        thread_ids = {m.thread_id for m in messages}
        cases = self._list_cases_for_actor(actor.id, thread_ids=thread_ids)
        documents = self._list_documents_for_entity(
            entity_type="actor",
            entity_id=actor.id,
            message_ids=message_ids,
        )
        leases = self._list_leases_for_actor(actor)

        related_entities: list[EntityRelationshipRecord] = []
        key_facts: list[EntityKeyFact] = []
        display_name = actor.display_name or actor.email or "Unknown"
        subtitle = actor.organization_name or actor.role_title

        if actor.property is not None:
            related_entities.append(
                EntityRelationshipRecord(
                    entity_type=EntityWorkspaceType.PROPERTY,
                    entity_id=actor.property.id,
                    display_name=actor.property.name,
                    relationship="associated_property",
                )
            )
            key_facts.append(
                EntityKeyFact(
                    label="Property",
                    value=actor.property.name,
                    source="actor.profile",
                )
            )
        if actor.unit is not None:
            related_entities.append(
                EntityRelationshipRecord(
                    entity_type=EntityWorkspaceType.UNIT,
                    entity_id=actor.unit.id,
                    display_name=actor.unit.unit_label,
                    relationship="associated_unit",
                )
            )
            key_facts.append(
                EntityKeyFact(
                    label="Unit",
                    value=actor.unit.unit_label,
                    source="actor.profile",
                )
            )
        for lease in leases:
            related_entities.append(
                EntityRelationshipRecord(
                    entity_type=EntityWorkspaceType.LEASE,
                    entity_id=lease.id,
                    display_name=f"{lease.status} lease",
                    relationship="linked_lease",
                )
            )
            key_facts.append(
                EntityKeyFact(
                    label="Lease",
                    value=f"{lease.status} ({lease.start_date} -> {lease.end_date})",
                    source="lease.record",
                    uncertain=lease.status != "active",
                )
            )

        uncertainties = self._list_uncertainties(
            select(ActorResolutionDecision)
            .where(
                ActorResolutionDecision.resolved_actor_id == actor.id,
                or_(
                    ActorResolutionDecision.requires_review.is_(True),
                    ActorResolutionDecision.ambiguity_flag.is_(True),
                ),
            )
            .order_by(ActorResolutionDecision.updated_at.desc())
        )
        corrections = self._list_corrections(
            select(ActorResolutionCorrectionRule)
            .where(ActorResolutionCorrectionRule.actor_id == actor.id)
            .order_by(ActorResolutionCorrectionRule.updated_at.desc())
        )
        if actor.ambiguity_flag:
            uncertainties.append(
                EntityUncertaintyRecord(
                    kind="actor_profile_ambiguity",
                    detail="Actor profile is marked ambiguous and should be reviewed.",
                    source="actor.profile",
                    created_at=actor.updated_at,
                )
            )
        if not related_entities:
            uncertainties.append(
                EntityUncertaintyRecord(
                    kind="missing_relationships",
                    detail="No linked property/unit/lease relationships were found.",
                    source="entity.workspace",
                    created_at=actor.updated_at,
                )
            )

        return EntityWorkspaceDetail(
            entity_type=entity_type,
            entity_id=actor.id,
            display_name=display_name,
            subtitle=subtitle,
            snapshot=self._build_snapshot(cases, messages, documents, uncertainties),
            key_facts=key_facts,
            related_entities=related_entities,
            linked_cases=[self._to_case_record(row) for row in cases],
            recent_communication=[self._to_message_record(row) for row in messages],
            linked_documents=[self._to_document_record(row) for row in documents],
            uncertainties=uncertainties,
            corrections=corrections,
        )

    def _build_property_workspace(
        self, property_id: uuid.UUID, *, message_limit: int
    ) -> Optional[EntityWorkspaceDetail]:
        property_entity = self.db.get(Property, property_id)
        if property_entity is None:
            return None
        units = list(
            self.db.scalars(
                select(Unit).where(Unit.property_id == property_entity.id).order_by(Unit.unit_label.asc())
            ).all()
        )
        actors = list(
            self.db.scalars(
                select(Actor).where(Actor.property_id == property_entity.id).order_by(Actor.display_name.asc())
            ).all()
        )
        messages = self._list_messages(
            select(Message).where(Message.property_id == property_entity.id).order_by(Message.sent_at.desc()),
            limit=message_limit,
        )
        message_ids = {m.id for m in messages}
        thread_ids = {m.thread_id for m in messages}
        cases = self._list_cases_for_property(property_entity.id, extra_thread_ids=thread_ids)
        documents = self._list_documents_for_entity(
            entity_type="property",
            entity_id=property_entity.id,
            message_ids=message_ids,
        )
        uncertainties = self._list_uncertainties(
            select(ActorResolutionDecision)
            .where(
                ActorResolutionDecision.resolved_property_id == property_entity.id,
                or_(
                    ActorResolutionDecision.requires_review.is_(True),
                    ActorResolutionDecision.ambiguity_flag.is_(True),
                ),
            )
            .order_by(ActorResolutionDecision.updated_at.desc())
        )
        corrections = self._list_corrections(
            select(ActorResolutionCorrectionRule)
            .where(ActorResolutionCorrectionRule.property_id == property_entity.id)
            .order_by(ActorResolutionCorrectionRule.updated_at.desc())
        )

        related_entities = [
            EntityRelationshipRecord(
                entity_type=EntityWorkspaceType.UNIT,
                entity_id=unit.id,
                display_name=unit.unit_label,
                relationship="contains_unit",
            )
            for unit in units
        ] + [
            EntityRelationshipRecord(
                entity_type=EntityWorkspaceType(actor.actor_type.value)
                if actor.actor_type.value in {x.value for x in EntityWorkspaceType}
                else EntityWorkspaceType.TENANT,
                entity_id=actor.id,
                display_name=actor.display_name or actor.email or "Unknown",
                relationship="linked_actor",
            )
            for actor in actors
            if actor.actor_type.value in {"tenant", "landlord", "contractor"}
        ]
        key_facts = [
            EntityKeyFact(label="External ID", value=property_entity.external_id or "n/a", source="property.record"),
            EntityKeyFact(label="Units", value=str(len(units)), source="property.record"),
        ]

        return EntityWorkspaceDetail(
            entity_type=EntityWorkspaceType.PROPERTY,
            entity_id=property_entity.id,
            display_name=property_entity.name,
            subtitle=property_entity.manager_name,
            snapshot=self._build_snapshot(cases, messages, documents, uncertainties),
            key_facts=key_facts,
            related_entities=related_entities,
            linked_cases=[self._to_case_record(row) for row in cases],
            recent_communication=[self._to_message_record(row) for row in messages],
            linked_documents=[self._to_document_record(row) for row in documents],
            uncertainties=uncertainties,
            corrections=corrections,
        )

    def _build_unit_workspace(self, unit_id: uuid.UUID, *, message_limit: int) -> Optional[EntityWorkspaceDetail]:
        unit = self.db.get(Unit, unit_id)
        if unit is None:
            return None

        actors = list(
            self.db.scalars(select(Actor).where(Actor.unit_id == unit.id).order_by(Actor.display_name.asc())).all()
        )
        leases = list(self.db.scalars(select(Lease).where(Lease.unit_id == unit.id).order_by(Lease.start_date.desc())).all())
        actor_ids = {a.id for a in actors}
        messages = self._list_messages(
            select(Message).where(Message.sender_actor_id.in_(actor_ids)).order_by(Message.sent_at.desc())
            if actor_ids
            else select(Message).where(false()),
            limit=message_limit,
        )
        message_ids = {m.id for m in messages}
        thread_ids = {m.thread_id for m in messages}
        cases = self._list_cases_for_unit(unit.id, unit.property_id, actor_ids=actor_ids, extra_thread_ids=thread_ids)
        documents = self._list_documents_for_entity(entity_type="unit", entity_id=unit.id, message_ids=message_ids)
        uncertainties = self._list_uncertainties(
            select(ActorResolutionDecision)
            .where(
                ActorResolutionDecision.resolved_unit_id == unit.id,
                or_(
                    ActorResolutionDecision.requires_review.is_(True),
                    ActorResolutionDecision.ambiguity_flag.is_(True),
                ),
            )
            .order_by(ActorResolutionDecision.updated_at.desc())
        )
        corrections = self._list_corrections(
            select(ActorResolutionCorrectionRule)
            .where(ActorResolutionCorrectionRule.unit_id == unit.id)
            .order_by(ActorResolutionCorrectionRule.updated_at.desc())
        )

        related_entities = [
            EntityRelationshipRecord(
                entity_type=EntityWorkspaceType.PROPERTY,
                entity_id=unit.property_id,
                display_name=unit.property.name if unit.property else "Unknown property",
                relationship="belongs_to_property",
            )
        ]
        related_entities.extend(
            EntityRelationshipRecord(
                entity_type=EntityWorkspaceType(actor.actor_type.value),
                entity_id=actor.id,
                display_name=actor.display_name or actor.email or "Unknown",
                relationship="occupant_or_contact",
            )
            for actor in actors
            if actor.actor_type.value in {"tenant", "landlord", "contractor"}
        )
        related_entities.extend(
            EntityRelationshipRecord(
                entity_type=EntityWorkspaceType.LEASE,
                entity_id=lease.id,
                display_name=f"{lease.status} lease",
                relationship="linked_lease",
            )
            for lease in leases
        )
        key_facts = [
            EntityKeyFact(label="Unit", value=unit.unit_label, source="unit.record"),
            EntityKeyFact(label="Lease Count", value=str(len(leases)), source="lease.record"),
        ]

        return EntityWorkspaceDetail(
            entity_type=EntityWorkspaceType.UNIT,
            entity_id=unit.id,
            display_name=unit.unit_label,
            subtitle=unit.property.name if unit.property else None,
            snapshot=self._build_snapshot(cases, messages, documents, uncertainties),
            key_facts=key_facts,
            related_entities=related_entities,
            linked_cases=[self._to_case_record(row) for row in cases],
            recent_communication=[self._to_message_record(row) for row in messages],
            linked_documents=[self._to_document_record(row) for row in documents],
            uncertainties=uncertainties,
            corrections=corrections,
        )

    def _build_lease_workspace(self, lease_id: uuid.UUID, *, message_limit: int) -> Optional[EntityWorkspaceDetail]:
        lease = self.db.get(Lease, lease_id)
        if lease is None:
            return None

        actors = list(
            self.db.scalars(
                select(Actor)
                .where(
                    Actor.property_id == lease.property_id,
                    Actor.unit_id == lease.unit_id,
                )
                .order_by(Actor.display_name.asc())
            ).all()
        )
        actor_ids = {a.id for a in actors}
        messages = self._list_messages(
            select(Message).where(Message.sender_actor_id.in_(actor_ids)).order_by(Message.sent_at.desc())
            if actor_ids
            else select(Message).where(false()),
            limit=message_limit,
        )
        message_ids = {m.id for m in messages}
        thread_ids = {m.thread_id for m in messages}
        cases = self._list_cases_for_unit(lease.unit_id, lease.property_id, actor_ids=actor_ids, extra_thread_ids=thread_ids)
        documents = self._list_documents_for_entity(entity_type="lease", entity_id=lease.id, message_ids=message_ids)
        uncertainties = self._list_uncertainties(
            select(ActorResolutionDecision)
            .where(
                ActorResolutionDecision.resolved_lease_id == lease.id,
                or_(
                    ActorResolutionDecision.requires_review.is_(True),
                    ActorResolutionDecision.ambiguity_flag.is_(True),
                ),
            )
            .order_by(ActorResolutionDecision.updated_at.desc())
        )
        corrections = self._list_corrections(
            select(ActorResolutionCorrectionRule)
            .where(ActorResolutionCorrectionRule.lease_id == lease.id)
            .order_by(ActorResolutionCorrectionRule.updated_at.desc())
        )

        related_entities = [
            EntityRelationshipRecord(
                entity_type=EntityWorkspaceType.PROPERTY,
                entity_id=lease.property_id,
                display_name=lease.property.name if lease.property else "Unknown property",
                relationship="lease_property",
            ),
            EntityRelationshipRecord(
                entity_type=EntityWorkspaceType.UNIT,
                entity_id=lease.unit_id,
                display_name=lease.unit.unit_label if lease.unit else "Unknown unit",
                relationship="lease_unit",
            ),
        ]
        related_entities.extend(
            EntityRelationshipRecord(
                entity_type=EntityWorkspaceType(actor.actor_type.value),
                entity_id=actor.id,
                display_name=actor.display_name or actor.email or "Unknown",
                relationship="lease_participant",
            )
            for actor in actors
            if actor.actor_type.value in {"tenant", "landlord", "contractor"}
        )
        key_facts = [
            EntityKeyFact(label="Status", value=lease.status, source="lease.record", uncertain=lease.status != "active"),
            EntityKeyFact(
                label="Term",
                value=f"{lease.start_date} -> {lease.end_date}",
                source="lease.record",
            ),
        ]

        return EntityWorkspaceDetail(
            entity_type=EntityWorkspaceType.LEASE,
            entity_id=lease.id,
            display_name=f"Lease {lease.id}",
            subtitle=lease.status,
            snapshot=self._build_snapshot(cases, messages, documents, uncertainties),
            key_facts=key_facts,
            related_entities=related_entities,
            linked_cases=[self._to_case_record(row) for row in cases],
            recent_communication=[self._to_message_record(row) for row in messages],
            linked_documents=[self._to_document_record(row) for row in documents],
            uncertainties=uncertainties,
            corrections=corrections,
        )

    def _list_cases_for_actor(self, actor_id: uuid.UUID, *, thread_ids: set[uuid.UUID]) -> list[Case]:
        stmt = (
            select(Case)
            .options(joinedload(Case.primary_thread))
            .where(or_(Case.owner_actor_id == actor_id, Case.primary_thread_id.in_(thread_ids)))
            .order_by(Case.opened_at.desc())
        )
        return list(self.db.scalars(stmt).unique().all())

    def _list_cases_for_property(self, property_id: uuid.UUID, *, extra_thread_ids: set[uuid.UUID]) -> list[Case]:
        if extra_thread_ids:
            stmt = (
                select(Case)
                .options(joinedload(Case.primary_thread))
                .where(or_(Case.property_id == property_id, Case.primary_thread_id.in_(extra_thread_ids)))
                .order_by(Case.opened_at.desc())
            )
        else:
            stmt = (
                select(Case)
                .options(joinedload(Case.primary_thread))
                .where(Case.property_id == property_id)
                .order_by(Case.opened_at.desc())
            )
        return list(self.db.scalars(stmt).unique().all())

    def _list_cases_for_unit(
        self,
        _unit_id: uuid.UUID,
        property_id: uuid.UUID,
        *,
        actor_ids: set[uuid.UUID],
        extra_thread_ids: set[uuid.UUID],
    ) -> list[Case]:
        relation_filters = []
        if actor_ids:
            relation_filters.append(Case.owner_actor_id.in_(actor_ids))
        if extra_thread_ids:
            relation_filters.append(Case.primary_thread_id.in_(extra_thread_ids))
        stmt = select(Case).options(joinedload(Case.primary_thread)).where(Case.property_id == property_id)
        if relation_filters:
            stmt = stmt.where(or_(*relation_filters))
        else:
            stmt = stmt.where(false())
        stmt = stmt.order_by(Case.opened_at.desc())
        return list(self.db.scalars(stmt).unique().all())

    def _list_messages(self, stmt: Select[tuple[Message]], *, limit: int) -> list[Message]:
        return list(self.db.scalars(stmt.limit(limit)).all())

    def _list_documents_for_entity(
        self, *, entity_type: str, entity_id: uuid.UUID, message_ids: set[uuid.UUID]
    ) -> list[Document]:
        entity_match = and_(Document.entity_type == entity_type, Document.entity_id == entity_id)
        if message_ids:
            stmt = select(Document).where(or_(entity_match, Document.source_message_id.in_(message_ids)))
        else:
            stmt = select(Document).where(entity_match)
        stmt = stmt.order_by(Document.created_at.desc())
        return list(self.db.scalars(stmt).all())

    def _list_uncertainties(self, stmt: Select[tuple[ActorResolutionDecision]]) -> list[EntityUncertaintyRecord]:
        decisions = list(self.db.scalars(stmt.limit(20)).all())
        rows = [
            EntityUncertaintyRecord(
                kind="resolution_requires_review" if decision.requires_review else "resolution_ambiguous",
                detail=f"Resolution status={decision.status.value}, confidence={decision.confidence_score:.2f}",
                source="actor_resolution_decision",
                created_at=decision.updated_at,
            )
            for decision in decisions
            if decision.requires_review or decision.ambiguity_flag
        ]
        return rows

    def _list_corrections(self, stmt: Select[tuple[ActorResolutionCorrectionRule]]) -> list[EntityCorrectionRecord]:
        corrections = list(self.db.scalars(stmt.limit(20)).all())
        return [
            EntityCorrectionRecord(
                correction_id=row.id,
                stable_sender_key=row.stable_sender_key,
                reason=row.reason,
                created_by=row.created_by,
                created_at=row.created_at,
                updated_at=row.updated_at,
            )
            for row in corrections
        ]

    @staticmethod
    def _list_leases_for_actor(actor: Actor) -> list[Lease]:
        # Populated by caller through SQLAlchemy session when needed.
        if actor.unit_id is None:
            return []
        return list(
            actor.unit.leases
        ) if actor.unit is not None else []

    @staticmethod
    def _build_snapshot(
        cases: Iterable[Case],
        messages: Iterable[Message],
        documents: Iterable[Document],
        uncertainties: Iterable[EntityUncertaintyRecord],
    ) -> EntitySnapshot:
        case_list = list(cases)
        message_list = list(messages)
        document_list = list(documents)
        uncertainty_list = list(uncertainties)
        open_case_count = len([row for row in case_list if row.status != CaseStatus.RESOLVED])
        thread_ids = {row.thread_id for row in message_list}
        return EntitySnapshot(
            open_case_count=open_case_count,
            linked_case_count=len(case_list),
            linked_thread_count=len(thread_ids),
            recent_message_count=len(message_list),
            linked_document_count=len(document_list),
            unresolved_uncertainty_count=len(uncertainty_list),
        )

    @staticmethod
    def _to_case_record(case: Case) -> EntityCaseRecord:
        return EntityCaseRecord(
            case_id=case.id,
            status=case.status.value,
            priority=case.priority.value,
            summary=case.summary_text,
            thread_id=case.primary_thread_id,
            opened_at=case.opened_at,
            closed_at=case.closed_at,
        )

    @staticmethod
    def _to_message_record(message: Message) -> EntityCommunicationRecord:
        preview = message.body[:200]
        return EntityCommunicationRecord(
            message_id=message.id,
            thread_id=message.thread_id,
            sent_at=message.sent_at,
            sender_actor_id=message.sender_actor_id,
            sender_display=str(message.sender_actor_id or "unknown"),
            subject=message.subject,
            body_preview=preview,
        )

    @staticmethod
    def _to_document_record(document: Document) -> EntityDocumentRecord:
        return EntityDocumentRecord(
            document_id=document.id,
            file_name=document.file_name,
            entity_type=document.entity_type,
            entity_id=document.entity_id,
            source_message_id=document.source_message_id,
            ingestion_status=document.ingestion_status.value,
        )
