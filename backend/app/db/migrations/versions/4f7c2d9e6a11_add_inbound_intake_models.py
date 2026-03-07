"""add inbound intake models

Revision ID: 4f7c2d9e6a11
Revises: 297fb5b0dc28
Create Date: 2026-03-07 16:30:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "4f7c2d9e6a11"
down_revision: Union[str, Sequence[str], None] = "297fb5b0dc28"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("messages", sa.Column("source_label", sa.String(), nullable=True))
    op.add_column("messages", sa.Column("correlation_key", sa.String(), nullable=True))
    op.add_column("messages", sa.Column("intake_status", sa.String(), nullable=True))
    op.add_column("messages", sa.Column("intake_reasons_json", sa.JSON(), nullable=True))
    op.add_column("messages", sa.Column("sender_hints_json", sa.JSON(), nullable=True))
    op.add_column("messages", sa.Column("caller_received_at_raw", sa.String(), nullable=True))
    op.add_column("messages", sa.Column("server_received_at", sa.DateTime(timezone=True), nullable=True))

    op.execute("UPDATE messages SET source_label = 'manual' WHERE source_label IS NULL")
    op.execute("UPDATE messages SET intake_status = 'received' WHERE intake_status IS NULL")
    op.execute("UPDATE messages SET intake_reasons_json = '[]'::json WHERE intake_reasons_json IS NULL")
    op.execute("UPDATE messages SET sender_hints_json = '{}'::json WHERE sender_hints_json IS NULL")
    op.execute("UPDATE messages SET server_received_at = created_at WHERE server_received_at IS NULL")

    op.alter_column("messages", "source_label", nullable=False)
    op.alter_column("messages", "intake_status", nullable=False)
    op.alter_column("messages", "server_received_at", nullable=False)

    op.create_index(op.f("ix_messages_correlation_key"), "messages", ["correlation_key"], unique=False)
    op.create_index(op.f("ix_messages_intake_status"), "messages", ["intake_status"], unique=False)

    op.create_table(
        "intake_events",
        sa.Column("status", sa.String(), nullable=False),
        sa.Column("source_label", sa.String(), nullable=False),
        sa.Column("reason_code", sa.String(), nullable=True),
        sa.Column("reason_detail", sa.String(), nullable=True),
        sa.Column("correlation_key", sa.String(), nullable=True),
        sa.Column("canonical_message_id", sa.Uuid(), nullable=True),
        sa.Column("duplicate_of_message_id", sa.Uuid(), nullable=True),
        sa.Column("raw_payload_json", sa.JSON(), nullable=False),
        sa.Column("normalized_payload_json", sa.JSON(), nullable=False),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["canonical_message_id"], ["messages.id"], name=op.f("fk_intake_events_canonical_message_id_messages")),
        sa.ForeignKeyConstraint(["duplicate_of_message_id"], ["messages.id"], name=op.f("fk_intake_events_duplicate_of_message_id_messages")),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_intake_events")),
    )
    op.create_index(op.f("ix_intake_events_status"), "intake_events", ["status"], unique=False)
    op.create_index(op.f("ix_intake_events_source_label"), "intake_events", ["source_label"], unique=False)
    op.create_index(op.f("ix_intake_events_correlation_key"), "intake_events", ["correlation_key"], unique=False)
    op.create_index(op.f("ix_intake_events_canonical_message_id"), "intake_events", ["canonical_message_id"], unique=False)
    op.create_index(op.f("ix_intake_events_duplicate_of_message_id"), "intake_events", ["duplicate_of_message_id"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_intake_events_duplicate_of_message_id"), table_name="intake_events")
    op.drop_index(op.f("ix_intake_events_canonical_message_id"), table_name="intake_events")
    op.drop_index(op.f("ix_intake_events_correlation_key"), table_name="intake_events")
    op.drop_index(op.f("ix_intake_events_source_label"), table_name="intake_events")
    op.drop_index(op.f("ix_intake_events_status"), table_name="intake_events")
    op.drop_table("intake_events")

    op.drop_index(op.f("ix_messages_intake_status"), table_name="messages")
    op.drop_index(op.f("ix_messages_correlation_key"), table_name="messages")

    op.drop_column("messages", "server_received_at")
    op.drop_column("messages", "caller_received_at_raw")
    op.drop_column("messages", "sender_hints_json")
    op.drop_column("messages", "intake_reasons_json")
    op.drop_column("messages", "intake_status")
    op.drop_column("messages", "correlation_key")
    op.drop_column("messages", "source_label")
