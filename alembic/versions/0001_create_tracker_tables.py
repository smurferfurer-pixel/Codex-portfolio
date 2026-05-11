"""create tracker tables

Revision ID: 0001_create_tracker_tables
Revises:
Create Date: 2026-05-05
"""
from alembic import op
import sqlalchemy as sa


revision = "0001_create_tracker_tables"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "token_tracks",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("mint", sa.String(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_token_tracks_id", "token_tracks", ["id"])
    op.create_index("ix_token_tracks_mint", "token_tracks", ["mint"], unique=True)

    op.create_table(
        "tx_events",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("signature", sa.String(), nullable=False),
        sa.Column("slot", sa.Integer(), nullable=False),
        sa.Column("token_mint", sa.String(), nullable=False),
        sa.Column("wallet_address", sa.String(), nullable=False),
        sa.Column("event_type", sa.String(), nullable=False),
        sa.Column("amount_ui", sa.Float(), nullable=False),
        sa.Column("priority_fee_lamports", sa.Integer(), server_default="0"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_tx_events_signature", "tx_events", ["signature"])
    op.create_index("ix_tx_events_slot", "tx_events", ["slot"])
    op.create_index("ix_tx_events_token_mint", "tx_events", ["token_mint"])
    op.create_index("ix_tx_events_wallet_address", "tx_events", ["wallet_address"])

    op.create_table(
        "alerts",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("token_mint", sa.String(), nullable=False),
        sa.Column("alert_type", sa.String(), nullable=False),
        sa.Column("severity", sa.String(), nullable=False),
        sa.Column("score", sa.Float(), nullable=False),
        sa.Column("reason_codes", sa.JSON(), nullable=False),
        sa.Column("payload", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_alerts_token_mint", "alerts", ["token_mint"])


def downgrade() -> None:
    op.drop_index("ix_alerts_token_mint", table_name="alerts")
    op.drop_table("alerts")

    op.drop_index("ix_tx_events_wallet_address", table_name="tx_events")
    op.drop_index("ix_tx_events_token_mint", table_name="tx_events")
    op.drop_index("ix_tx_events_slot", table_name="tx_events")
    op.drop_index("ix_tx_events_signature", table_name="tx_events")
    op.drop_table("tx_events")

    op.drop_index("ix_token_tracks_mint", table_name="token_tracks")
    op.drop_index("ix_token_tracks_id", table_name="token_tracks")
    op.drop_table("token_tracks")
