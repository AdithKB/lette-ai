"""actor resolution entities

Revision ID: 8f3a9b2e4d10
Revises: 297fb5b0dc28
Create Date: 2026-03-07 16:40:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "8f3a9b2e4d10"
down_revision: Union[str, Sequence[str], None] = "297fb5b0dc28"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


ACTOR_RESOLUTION_STATUS = sa.Enum(
    "RESOLVED",
    "AMBIGUOUS",
    "UNKNOWN",
    name="actorresolutionstatus",
)
ACTOR_RESOLUTION_SOURCE = sa.Enum(
    "AUTOMATED",
    "MANUAL_CORRECTION",
    name="actorresolutionsource",
)


def upgrade() -> None:
    ACTOR_RESOLUTION_STATUS.create(op.get_bind(), checkfirst=True)
    ACTOR_RESOLUTION_SOURCE.create(op.get_bind(), checkfirst=True)

    op.create_table(
        "actor_resolution_correction_rules",
        sa.Column("stable_sender_key", sa.String(), nullable=False),
        sa.Column("actor_id", sa.Uuid(), nullable=True),
        sa.Column(
            "actor_type",
            sa.Enum(
                "TENANT",
                "LANDLORD",
                "CONTRACTOR",
                "PROSPECT",
                "INTERNAL",
                "LEGAL",
                "SYSTEM",
                "EXTERNAL",
                "UNKNOWN",
                name="actortype",
                create_type=False,
            ),
            nullable=False,
        ),
        sa.Column("property_id", sa.Uuid(), nullable=True),
        sa.Column("unit_id", sa.Uuid(), nullable=True),
        sa.Column("lease_id", sa.Uuid(), nullable=True),
        sa.Column("reason", sa.String(), nullable=True),
        sa.Column("created_by", sa.String(), nullable=False),
        sa.Column("active", sa.Boolean(), nullable=False),
        sa.Column("evidence_json", sa.JSON(), nullable=False),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["actor_id"], ["actors.id"], name=op.f("fk_actor_resolution_correction_rules_actor_id_actors")),
        sa.ForeignKeyConstraint(["lease_id"], ["leases.id"], name=op.f("fk_actor_resolution_correction_rules_lease_id_leases")),
        sa.ForeignKeyConstraint(["property_id"], ["properties.id"], name=op.f("fk_actor_resolution_correction_rules_property_id_properties")),
        sa.ForeignKeyConstraint(["unit_id"], ["units.id"], name=op.f("fk_actor_resolution_correction_rules_unit_id_units")),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_actor_resolution_correction_rules")),
    )
    op.create_index(op.f("ix_actor_resolution_correction_rules_actor_id"), "actor_resolution_correction_rules", ["actor_id"], unique=False)
    op.create_index(op.f("ix_actor_resolution_correction_rules_lease_id"), "actor_resolution_correction_rules", ["lease_id"], unique=False)
    op.create_index(op.f("ix_actor_resolution_correction_rules_property_id"), "actor_resolution_correction_rules", ["property_id"], unique=False)
    op.create_index(op.f("ix_actor_resolution_correction_rules_stable_sender_key"), "actor_resolution_correction_rules", ["stable_sender_key"], unique=True)
    op.create_index(op.f("ix_actor_resolution_correction_rules_unit_id"), "actor_resolution_correction_rules", ["unit_id"], unique=False)

    op.create_table(
        "actor_resolution_decisions",
        sa.Column("message_id", sa.Uuid(), nullable=False),
        sa.Column("stable_sender_key", sa.String(), nullable=True),
        sa.Column("status", ACTOR_RESOLUTION_STATUS, nullable=False),
        sa.Column("resolution_source", ACTOR_RESOLUTION_SOURCE, nullable=False),
        sa.Column("resolved_actor_id", sa.Uuid(), nullable=True),
        sa.Column(
            "resolved_actor_type",
            sa.Enum(
                "TENANT",
                "LANDLORD",
                "CONTRACTOR",
                "PROSPECT",
                "INTERNAL",
                "LEGAL",
                "SYSTEM",
                "EXTERNAL",
                "UNKNOWN",
                name="actortype",
                create_type=False,
            ),
            nullable=False,
        ),
        sa.Column("resolved_property_id", sa.Uuid(), nullable=True),
        sa.Column("resolved_unit_id", sa.Uuid(), nullable=True),
        sa.Column("resolved_lease_id", sa.Uuid(), nullable=True),
        sa.Column("confidence_score", sa.Float(), nullable=False),
        sa.Column("ambiguity_flag", sa.Boolean(), nullable=False),
        sa.Column("requires_review", sa.Boolean(), nullable=False),
        sa.Column("evidence_json", sa.JSON(), nullable=False),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["message_id"], ["messages.id"], name=op.f("fk_actor_resolution_decisions_message_id_messages")),
        sa.ForeignKeyConstraint(["resolved_actor_id"], ["actors.id"], name=op.f("fk_actor_resolution_decisions_resolved_actor_id_actors")),
        sa.ForeignKeyConstraint(["resolved_lease_id"], ["leases.id"], name=op.f("fk_actor_resolution_decisions_resolved_lease_id_leases")),
        sa.ForeignKeyConstraint(["resolved_property_id"], ["properties.id"], name=op.f("fk_actor_resolution_decisions_resolved_property_id_properties")),
        sa.ForeignKeyConstraint(["resolved_unit_id"], ["units.id"], name=op.f("fk_actor_resolution_decisions_resolved_unit_id_units")),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_actor_resolution_decisions")),
        sa.UniqueConstraint("message_id", name=op.f("uq_actor_resolution_decisions_message_id")),
    )
    op.create_index(op.f("ix_actor_resolution_decisions_message_id"), "actor_resolution_decisions", ["message_id"], unique=True)
    op.create_index(op.f("ix_actor_resolution_decisions_resolved_actor_id"), "actor_resolution_decisions", ["resolved_actor_id"], unique=False)
    op.create_index(op.f("ix_actor_resolution_decisions_resolved_lease_id"), "actor_resolution_decisions", ["resolved_lease_id"], unique=False)
    op.create_index(op.f("ix_actor_resolution_decisions_resolved_property_id"), "actor_resolution_decisions", ["resolved_property_id"], unique=False)
    op.create_index(op.f("ix_actor_resolution_decisions_resolved_unit_id"), "actor_resolution_decisions", ["resolved_unit_id"], unique=False)
    op.create_index(op.f("ix_actor_resolution_decisions_stable_sender_key"), "actor_resolution_decisions", ["stable_sender_key"], unique=False)

    op.create_table(
        "actor_resolution_candidates",
        sa.Column("decision_id", sa.Uuid(), nullable=False),
        sa.Column("rank", sa.Integer(), nullable=False),
        sa.Column("actor_id", sa.Uuid(), nullable=True),
        sa.Column(
            "actor_type",
            sa.Enum(
                "TENANT",
                "LANDLORD",
                "CONTRACTOR",
                "PROSPECT",
                "INTERNAL",
                "LEGAL",
                "SYSTEM",
                "EXTERNAL",
                "UNKNOWN",
                name="actortype",
                create_type=False,
            ),
            nullable=False,
        ),
        sa.Column("property_id", sa.Uuid(), nullable=True),
        sa.Column("unit_id", sa.Uuid(), nullable=True),
        sa.Column("lease_id", sa.Uuid(), nullable=True),
        sa.Column("display_name", sa.String(), nullable=True),
        sa.Column("organization_name", sa.String(), nullable=True),
        sa.Column("confidence_score", sa.Float(), nullable=False),
        sa.Column("selected", sa.Boolean(), nullable=False),
        sa.Column("evidence_json", sa.JSON(), nullable=False),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["actor_id"], ["actors.id"], name=op.f("fk_actor_resolution_candidates_actor_id_actors")),
        sa.ForeignKeyConstraint(["decision_id"], ["actor_resolution_decisions.id"], name=op.f("fk_actor_resolution_candidates_decision_id_actor_resolution_decisions")),
        sa.ForeignKeyConstraint(["lease_id"], ["leases.id"], name=op.f("fk_actor_resolution_candidates_lease_id_leases")),
        sa.ForeignKeyConstraint(["property_id"], ["properties.id"], name=op.f("fk_actor_resolution_candidates_property_id_properties")),
        sa.ForeignKeyConstraint(["unit_id"], ["units.id"], name=op.f("fk_actor_resolution_candidates_unit_id_units")),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_actor_resolution_candidates")),
    )
    op.create_index(op.f("ix_actor_resolution_candidates_actor_id"), "actor_resolution_candidates", ["actor_id"], unique=False)
    op.create_index(op.f("ix_actor_resolution_candidates_decision_id"), "actor_resolution_candidates", ["decision_id"], unique=False)
    op.create_index(op.f("ix_actor_resolution_candidates_lease_id"), "actor_resolution_candidates", ["lease_id"], unique=False)
    op.create_index(op.f("ix_actor_resolution_candidates_property_id"), "actor_resolution_candidates", ["property_id"], unique=False)
    op.create_index(op.f("ix_actor_resolution_candidates_unit_id"), "actor_resolution_candidates", ["unit_id"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_actor_resolution_candidates_unit_id"), table_name="actor_resolution_candidates")
    op.drop_index(op.f("ix_actor_resolution_candidates_property_id"), table_name="actor_resolution_candidates")
    op.drop_index(op.f("ix_actor_resolution_candidates_lease_id"), table_name="actor_resolution_candidates")
    op.drop_index(op.f("ix_actor_resolution_candidates_decision_id"), table_name="actor_resolution_candidates")
    op.drop_index(op.f("ix_actor_resolution_candidates_actor_id"), table_name="actor_resolution_candidates")
    op.drop_table("actor_resolution_candidates")

    op.drop_index(op.f("ix_actor_resolution_decisions_stable_sender_key"), table_name="actor_resolution_decisions")
    op.drop_index(op.f("ix_actor_resolution_decisions_resolved_unit_id"), table_name="actor_resolution_decisions")
    op.drop_index(op.f("ix_actor_resolution_decisions_resolved_property_id"), table_name="actor_resolution_decisions")
    op.drop_index(op.f("ix_actor_resolution_decisions_resolved_lease_id"), table_name="actor_resolution_decisions")
    op.drop_index(op.f("ix_actor_resolution_decisions_resolved_actor_id"), table_name="actor_resolution_decisions")
    op.drop_index(op.f("ix_actor_resolution_decisions_message_id"), table_name="actor_resolution_decisions")
    op.drop_table("actor_resolution_decisions")

    op.drop_index(op.f("ix_actor_resolution_correction_rules_unit_id"), table_name="actor_resolution_correction_rules")
    op.drop_index(op.f("ix_actor_resolution_correction_rules_stable_sender_key"), table_name="actor_resolution_correction_rules")
    op.drop_index(op.f("ix_actor_resolution_correction_rules_property_id"), table_name="actor_resolution_correction_rules")
    op.drop_index(op.f("ix_actor_resolution_correction_rules_lease_id"), table_name="actor_resolution_correction_rules")
    op.drop_index(op.f("ix_actor_resolution_correction_rules_actor_id"), table_name="actor_resolution_correction_rules")
    op.drop_table("actor_resolution_correction_rules")

    ACTOR_RESOLUTION_SOURCE.drop(op.get_bind(), checkfirst=True)
    ACTOR_RESOLUTION_STATUS.drop(op.get_bind(), checkfirst=True)
