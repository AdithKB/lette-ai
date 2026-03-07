import re
import uuid
from typing import Dict, Iterable, Optional

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from backend.app.db.models.actor import Actor
from backend.app.db.models.lease import Lease
from backend.app.db.models.unit import Unit
from backend.app.db.repositories.actor import ActorRepository
from backend.app.db.repositories.actor_resolution import (
    ActorResolutionCandidateRepository,
    ActorResolutionCorrectionRepository,
    ActorResolutionDecisionRepository,
)
from backend.app.domain.enums import ActorResolutionSource, ActorResolutionStatus, ActorType
from backend.app.schemas.workflow.actor_resolution import (
    ActorResolutionResult,
    CandidateMatch,
    ResolutionEvidence,
    SenderHints,
)


class ActorResolutionService:
    def __init__(self, db: Session):
        self.db = db
        self.actor_repo = ActorRepository(db)
        self.decision_repo = ActorResolutionDecisionRepository(db)
        self.candidate_repo = ActorResolutionCandidateRepository(db)
        self.correction_repo = ActorResolutionCorrectionRepository(db)

    def resolve_and_persist(
        self,
        *,
        message_id: uuid.UUID,
        sender_data: dict,
        property_id: Optional[uuid.UUID],
        subject: Optional[str],
        body: str,
    ) -> ActorResolutionResult:
        hints = self._build_sender_hints(sender_data)
        result = self.resolve_sender(hints=hints, property_id=property_id, subject=subject, body=body)
        self._persist_decision(message_id=message_id, result=result)
        return result

    def resolve_sender(
        self,
        *,
        hints: SenderHints,
        property_id: Optional[uuid.UUID],
        subject: Optional[str],
        body: str,
    ) -> ActorResolutionResult:
        stable_sender_key = self._stable_sender_key(hints=hints, property_id=property_id)
        manual = self._resolve_from_manual_rule(stable_sender_key=stable_sender_key)
        if manual is not None:
            return manual

        unit_label = hints.unit or self._extract_unit_label(subject=subject, body=body)
        candidate_map: Dict[str, CandidateMatch] = {}

        if hints.email:
            for actor in self.actor_repo.list_by_email(hints.email):
                self._accumulate_actor_candidate(
                    candidate_map=candidate_map,
                    actor=actor,
                    base_score=0.82,
                    evidence=ResolutionEvidence(kind="email_exact", detail=f"Exact sender email matched {hints.email}", score_delta=0.82),
                    property_id=property_id,
                    unit_label=unit_label,
                    sender_name=hints.name,
                )

        if hints.name:
            for actor in self.actor_repo.list_by_display_name(hints.name, property_id=property_id):
                self._accumulate_actor_candidate(
                    candidate_map=candidate_map,
                    actor=actor,
                    base_score=0.58,
                    evidence=ResolutionEvidence(kind="name_exact", detail=f"Sender name matched {hints.name}", score_delta=0.58),
                    property_id=property_id,
                    unit_label=unit_label,
                    sender_name=hints.name,
                )

        if hints.company:
            stmt = select(Actor).where(func.lower(Actor.organization_name) == hints.company.lower())
            for actor in self.db.scalars(stmt):
                self._accumulate_actor_candidate(
                    candidate_map=candidate_map,
                    actor=actor,
                    base_score=0.5,
                    evidence=ResolutionEvidence(kind="organization_exact", detail=f"Organization matched {hints.company}", score_delta=0.5),
                    property_id=property_id,
                    unit_label=unit_label,
                    sender_name=hints.name,
                )

        if unit_label and property_id:
            unit = self._get_unit_by_label(property_id=property_id, unit_label=unit_label)
            if unit is not None:
                stmt = select(Actor).where(Actor.property_id == property_id, Actor.unit_id == unit.id)
                for actor in self.db.scalars(stmt):
                    self._accumulate_actor_candidate(
                        candidate_map=candidate_map,
                        actor=actor,
                        base_score=0.52,
                        evidence=ResolutionEvidence(kind="unit_context", detail=f"Unit context matched {unit_label}", score_delta=0.52),
                        property_id=property_id,
                        unit_label=unit_label,
                        sender_name=hints.name,
                    )

        if not candidate_map and (hints.email or hints.name):
            seeded = self._create_seed_actor(hints=hints, property_id=property_id, unit_label=unit_label)
            candidate_map[str(seeded.id)] = CandidateMatch(
                actor_id=seeded.id,
                actor_type=seeded.actor_type,
                property_id=seeded.property_id,
                unit_id=seeded.unit_id,
                lease_id=self._resolve_lease_id(property_id=seeded.property_id, unit_id=seeded.unit_id),
                display_name=seeded.display_name,
                organization_name=seeded.organization_name,
                confidence_score=0.88 if hints.email else 0.76,
                evidence=[
                    ResolutionEvidence(
                        kind="sender_metadata_seed_record",
                        detail="Created a canonical actor from sender metadata for continued resolution",
                        score_delta=0.76,
                    )
                ],
            )

        candidates = self._sorted_candidates(candidate_map.values())
        return self._finalize_result(stable_sender_key=stable_sender_key, candidates=candidates, property_id=property_id)

    def _persist_decision(self, *, message_id: uuid.UUID, result: ActorResolutionResult) -> None:
        self.decision_repo.remove_by_message_id(message_id)
        decision = self.decision_repo.create(
            obj_in={
                "message_id": message_id,
                "stable_sender_key": result.stable_sender_key,
                "status": result.status,
                "resolution_source": result.source,
                "resolved_actor_id": result.resolved_actor_id,
                "resolved_actor_type": result.resolved_actor_type,
                "resolved_property_id": result.resolved_property_id,
                "resolved_unit_id": result.resolved_unit_id,
                "resolved_lease_id": result.resolved_lease_id,
                "confidence_score": result.confidence_score,
                "ambiguity_flag": result.ambiguity_flag,
                "requires_review": result.requires_review,
                "evidence_json": [item.model_dump() for item in result.evidence],
            }
        )

        for rank, candidate in enumerate(result.candidates, start=1):
            self.candidate_repo.create(
                obj_in={
                    "decision_id": decision.id,
                    "rank": rank,
                    "actor_id": candidate.actor_id,
                    "actor_type": candidate.actor_type,
                    "property_id": candidate.property_id,
                    "unit_id": candidate.unit_id,
                    "lease_id": candidate.lease_id,
                    "display_name": candidate.display_name,
                    "organization_name": candidate.organization_name,
                    "confidence_score": candidate.confidence_score,
                    "selected": result.resolved_actor_id is not None and candidate.actor_id == result.resolved_actor_id,
                    "evidence_json": [item.model_dump() for item in candidate.evidence],
                }
            )

    def _resolve_from_manual_rule(self, *, stable_sender_key: Optional[str]) -> Optional[ActorResolutionResult]:
        if not stable_sender_key:
            return None
        rule = self.correction_repo.get_active_by_sender_key(stable_sender_key)
        if rule is None:
            return None

        return ActorResolutionResult(
            stable_sender_key=stable_sender_key,
            status=ActorResolutionStatus.RESOLVED if rule.actor_id else ActorResolutionStatus.UNKNOWN,
            source=ActorResolutionSource.MANUAL_CORRECTION,
            resolved_actor_id=rule.actor_id,
            resolved_actor_type=rule.actor_type,
            resolved_property_id=rule.property_id,
            resolved_unit_id=rule.unit_id,
            resolved_lease_id=rule.lease_id,
            confidence_score=1.0 if rule.actor_id else 0.0,
            ambiguity_flag=False,
            requires_review=False,
            evidence=[
                ResolutionEvidence(
                    kind="manual_correction_reuse",
                    detail="Applied previously reviewed sender correction",
                    score_delta=1.0,
                )
            ],
            candidates=[
                CandidateMatch(
                    actor_id=rule.actor_id,
                    actor_type=rule.actor_type,
                    property_id=rule.property_id,
                    unit_id=rule.unit_id,
                    lease_id=rule.lease_id,
                    display_name=None,
                    organization_name=None,
                    confidence_score=1.0 if rule.actor_id else 0.0,
                    evidence=[
                        ResolutionEvidence(
                            kind="manual_correction_reuse",
                            detail="Applied previously reviewed sender correction",
                            score_delta=1.0,
                        )
                    ],
                )
            ],
        )

    def _accumulate_actor_candidate(
        self,
        *,
        candidate_map: Dict[str, CandidateMatch],
        actor: Actor,
        base_score: float,
        evidence: ResolutionEvidence,
        property_id: Optional[uuid.UUID],
        unit_label: Optional[str],
        sender_name: Optional[str],
    ) -> None:
        key = str(actor.id)
        current = candidate_map.get(key)
        if current is None:
            current = CandidateMatch(
                actor_id=actor.id,
                actor_type=actor.actor_type,
                property_id=actor.property_id,
                unit_id=actor.unit_id,
                lease_id=self._resolve_lease_id(property_id=actor.property_id, unit_id=actor.unit_id),
                display_name=actor.display_name,
                organization_name=actor.organization_name,
                confidence_score=0.0,
                evidence=[],
            )
            candidate_map[key] = current

        current.confidence_score = max(current.confidence_score, base_score)
        current.evidence.append(evidence)

        if property_id and actor.property_id == property_id:
            current.confidence_score += 0.12
            current.evidence.append(
                ResolutionEvidence(kind="property_context", detail="Actor belongs to inferred property context", score_delta=0.12)
            )

        if sender_name and actor.display_name and actor.display_name.lower() == sender_name.lower():
            current.confidence_score += 0.04
            current.evidence.append(
                ResolutionEvidence(kind="name_consistency", detail="Sender name reinforces candidate match", score_delta=0.04)
            )

        if unit_label and actor.unit is not None and actor.unit.unit_label.lower() == unit_label.lower():
            current.confidence_score += 0.08
            current.evidence.append(
                ResolutionEvidence(kind="unit_consistency", detail="Unit mention aligns with candidate", score_delta=0.08)
            )

        current.confidence_score = min(current.confidence_score, 0.99)

    def _finalize_result(
        self,
        *,
        stable_sender_key: Optional[str],
        candidates: list[CandidateMatch],
        property_id: Optional[uuid.UUID],
    ) -> ActorResolutionResult:
        if not candidates:
            return ActorResolutionResult(
                stable_sender_key=stable_sender_key,
                status=ActorResolutionStatus.UNKNOWN,
                source=ActorResolutionSource.AUTOMATED,
                resolved_property_id=property_id,
                confidence_score=0.0,
                ambiguity_flag=False,
                requires_review=True,
                evidence=[
                    ResolutionEvidence(
                        kind="insufficient_sender_evidence",
                        detail="Sender hints were insufficient for a confident match",
                        score_delta=0.0,
                    )
                ],
                candidates=[],
            )

        top = candidates[0]
        second = candidates[1] if len(candidates) > 1 else None

        if top.confidence_score < 0.75:
            return ActorResolutionResult(
                stable_sender_key=stable_sender_key,
                status=ActorResolutionStatus.UNKNOWN,
                source=ActorResolutionSource.AUTOMATED,
                resolved_property_id=property_id,
                confidence_score=top.confidence_score,
                ambiguity_flag=False,
                requires_review=True,
                evidence=[
                    ResolutionEvidence(
                        kind="below_threshold",
                        detail="No candidate cleared confidence threshold",
                        score_delta=top.confidence_score,
                    )
                ],
                candidates=candidates,
            )

        if second is not None and top.confidence_score - second.confidence_score <= 0.10 and second.confidence_score >= 0.65:
            return ActorResolutionResult(
                stable_sender_key=stable_sender_key,
                status=ActorResolutionStatus.AMBIGUOUS,
                source=ActorResolutionSource.AUTOMATED,
                resolved_property_id=property_id,
                confidence_score=top.confidence_score,
                ambiguity_flag=True,
                requires_review=True,
                evidence=[
                    ResolutionEvidence(
                        kind="multiple_plausible_candidates",
                        detail="Top candidates are too close in confidence to auto-resolve",
                        score_delta=top.confidence_score - second.confidence_score,
                    )
                ],
                candidates=candidates,
            )

        return ActorResolutionResult(
            stable_sender_key=stable_sender_key,
            status=ActorResolutionStatus.RESOLVED,
            source=ActorResolutionSource.AUTOMATED,
            resolved_actor_id=top.actor_id,
            resolved_actor_type=top.actor_type,
            resolved_property_id=top.property_id or property_id,
            resolved_unit_id=top.unit_id,
            resolved_lease_id=top.lease_id,
            confidence_score=top.confidence_score,
            ambiguity_flag=False,
            requires_review=False,
            evidence=top.evidence,
            candidates=candidates,
        )

    def _create_seed_actor(self, *, hints: SenderHints, property_id: Optional[uuid.UUID], unit_label: Optional[str]) -> Actor:
        unit_id = None
        if property_id and unit_label:
            unit = self._get_unit_by_label(property_id=property_id, unit_label=unit_label)
            if unit is None:
                unit = Unit(property_id=property_id, unit_label=unit_label)
                self.db.add(unit)
                self.db.commit()
                self.db.refresh(unit)
            unit_id = unit.id

        return self.actor_repo.create(
            obj_in={
                "display_name": hints.name,
                "email": hints.email,
                "actor_type": hints.actor_type,
                "organization_name": hints.company,
                "role_title": hints.role,
                "property_id": property_id,
                "unit_id": unit_id,
                "metadata_json": hints.raw,
            }
        )

    def _stable_sender_key(self, *, hints: SenderHints, property_id: Optional[uuid.UUID]) -> Optional[str]:
        if hints.email:
            return f"email:{hints.email.lower()}"
        if hints.name and property_id:
            return f"name:{hints.name.lower()}|property:{property_id}"
        if hints.name:
            return f"name:{hints.name.lower()}"
        return None

    def _build_sender_hints(self, sender_data: dict) -> SenderHints:
        raw_type = str(sender_data.get("type", "unknown")).lower()
        try:
            actor_type = ActorType(raw_type)
        except ValueError:
            actor_type = ActorType.UNKNOWN

        return SenderHints(
            email=self._normalize_email(sender_data.get("email")),
            name=self._normalize_text(sender_data.get("name")),
            company=self._normalize_text(sender_data.get("company")),
            role=self._normalize_text(sender_data.get("role")),
            unit=self._normalize_text(sender_data.get("unit")),
            actor_type=actor_type,
            raw=sender_data,
        )

    @staticmethod
    def _normalize_email(value: Optional[str]) -> Optional[str]:
        if value is None:
            return None
        stripped = value.strip().lower()
        return stripped or None

    @staticmethod
    def _normalize_text(value: Optional[str]) -> Optional[str]:
        if value is None:
            return None
        stripped = value.strip()
        return stripped or None

    @staticmethod
    def _extract_unit_label(*, subject: Optional[str], body: str) -> Optional[str]:
        haystack = f"{subject or ''} {body}"
        match = re.search(r"\b(?:unit|apt|apartment)\s*([A-Za-z0-9-]+)\b", haystack, re.IGNORECASE)
        if match is None:
            return None
        return match.group(1).strip()

    def _get_unit_by_label(self, *, property_id: uuid.UUID, unit_label: str) -> Optional[Unit]:
        stmt = select(Unit).where(Unit.property_id == property_id, func.lower(Unit.unit_label) == unit_label.lower())
        return self.db.scalars(stmt).first()

    def _resolve_lease_id(self, *, property_id: Optional[uuid.UUID], unit_id: Optional[uuid.UUID]) -> Optional[uuid.UUID]:
        if property_id is None or unit_id is None:
            return None
        stmt = (
            select(Lease)
            .where(Lease.property_id == property_id, Lease.unit_id == unit_id)
            .order_by(Lease.created_at.desc())
        )
        lease = self.db.scalars(stmt).first()
        if lease is None:
            return None
        return lease.id

    @staticmethod
    def _sorted_candidates(candidates: Iterable[CandidateMatch]) -> list[CandidateMatch]:
        return sorted(
            candidates,
            key=lambda candidate: (
                -candidate.confidence_score,
                str(candidate.actor_id or ""),
                candidate.display_name or "",
            ),
        )
