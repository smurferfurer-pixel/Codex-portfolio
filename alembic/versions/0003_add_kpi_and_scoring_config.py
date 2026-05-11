"""add kpi and scoring config

Revision ID: 0003_add_kpi_and_scoring_config
Revises: 0002_add_online_scoring_tables
Create Date: 2026-05-05
"""
from alembic import op
import sqlalchemy as sa

revision = "0003_add_kpi_and_scoring_config"
down_revision = "0002_add_online_scoring_tables"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("signal_observations", sa.Column("roi_1h", sa.Float(), nullable=True))
    op.add_column("signal_observations", sa.Column("roi_6h", sa.Float(), nullable=True))
    op.add_column("signal_observations", sa.Column("roi_24h", sa.Float(), nullable=True))

    op.create_table(
        "weekly_kpis",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("week_start", sa.DateTime(timezone=True), nullable=False),
        sa.Column("alert_precision", sa.Float(), nullable=False),
        sa.Column("median_roi_1h", sa.Float(), nullable=False),
        sa.Column("median_roi_6h", sa.Float(), nullable=False),
        sa.Column("median_roi_24h", sa.Float(), nullable=False),
        sa.Column("false_positive_rate", sa.Float(), nullable=False),
        sa.Column("missed_opportunity_rate", sa.Float(), nullable=False),
        sa.Column("profit_factor", sa.Float(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_weekly_kpis_week_start", "weekly_kpis", ["week_start"])

    op.create_table(
        "scoring_config",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("score_threshold", sa.Float(), nullable=False, server_default="0.6"),
        sa.Column("learning_rate", sa.Float(), nullable=False, server_default="0.05"),
        sa.Column("target_precision", sa.Float(), nullable=False, server_default="0.6"),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )


def downgrade() -> None:
    op.drop_table("scoring_config")
    op.drop_index("ix_weekly_kpis_week_start", table_name="weekly_kpis")
    op.drop_table("weekly_kpis")
    op.drop_column("signal_observations", "roi_24h")
    op.drop_column("signal_observations", "roi_6h")
    op.drop_column("signal_observations", "roi_1h")
