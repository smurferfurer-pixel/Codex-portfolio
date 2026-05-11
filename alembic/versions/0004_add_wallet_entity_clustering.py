"""add wallet entity clustering

Revision ID: 0004_add_wallet_entity_clustering
Revises: 0003_add_kpi_and_scoring_config
Create Date: 2026-05-05
"""
from alembic import op
import sqlalchemy as sa

revision = "0004_add_wallet_entity_clustering"
down_revision = "0003_add_kpi_and_scoring_config"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "entity_clusters",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(), nullable=True),
        sa.Column("suspicion_score", sa.Float(), nullable=False, server_default="0"),
        sa.Column("skill_score", sa.Float(), nullable=False, server_default="0"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    op.create_table(
        "wallet_profiles",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("wallet_address", sa.String(), nullable=False),
        sa.Column("entity_id", sa.Integer(), nullable=False),
        sa.Column("inherited_from", sa.String(), nullable=True),
        sa.Column("inherited_score", sa.Float(), nullable=False, server_default="0"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_wallet_profiles_wallet_address", "wallet_profiles", ["wallet_address"], unique=True)
    op.create_index("ix_wallet_profiles_entity_id", "wallet_profiles", ["entity_id"])

    op.create_table(
        "wallet_transfers",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("source_wallet", sa.String(), nullable=False),
        sa.Column("destination_wallet", sa.String(), nullable=False),
        sa.Column("token_mint", sa.String(), nullable=True),
        sa.Column("amount_ui", sa.Float(), nullable=False, server_default="0"),
        sa.Column("slot", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_wallet_transfers_source_wallet", "wallet_transfers", ["source_wallet"])
    op.create_index("ix_wallet_transfers_destination_wallet", "wallet_transfers", ["destination_wallet"])


def downgrade() -> None:
    op.drop_index("ix_wallet_transfers_destination_wallet", table_name="wallet_transfers")
    op.drop_index("ix_wallet_transfers_source_wallet", table_name="wallet_transfers")
    op.drop_table("wallet_transfers")

    op.drop_index("ix_wallet_profiles_entity_id", table_name="wallet_profiles")
    op.drop_index("ix_wallet_profiles_wallet_address", table_name="wallet_profiles")
    op.drop_table("wallet_profiles")

    op.drop_table("entity_clusters")
