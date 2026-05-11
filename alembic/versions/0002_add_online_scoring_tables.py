"""add online scoring tables

Revision ID: 0002_add_online_scoring_tables
Revises: 0001_create_tracker_tables
Create Date: 2026-05-05
"""
from alembic import op
import sqlalchemy as sa


revision = "0002_add_online_scoring_tables"
down_revision = "0001_create_tracker_tables"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "signal_observations",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("token_mint", sa.String(), nullable=False),
        sa.Column("features", sa.JSON(), nullable=False),
        sa.Column("predicted_score", sa.Float(), nullable=False),
        sa.Column("outcome", sa.Integer(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_signal_observations_token_mint", "signal_observations", ["token_mint"])

    op.create_table(
        "model_weights",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("feature_name", sa.String(), nullable=False),
        sa.Column("weight", sa.Float(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_model_weights_feature_name", "model_weights", ["feature_name"], unique=True)


def downgrade() -> None:
    op.drop_index("ix_model_weights_feature_name", table_name="model_weights")
    op.drop_table("model_weights")
    op.drop_index("ix_signal_observations_token_mint", table_name="signal_observations")
    op.drop_table("signal_observations")
