"""First tables: analyses, feedback, admin_users, admin_sessions

Revision ID: 0001
Revises:
"""

import sqlalchemy as sa

from alembic import op

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "analyses",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("input_type", sa.String(20), nullable=False),
        sa.Column("language", sa.String(20), nullable=False),
        sa.Column("risk_level", sa.String(20), nullable=False),
        sa.Column("scam_type", sa.String(30), nullable=True),
        sa.Column("rule_ids", sa.JSON(), nullable=False),
        sa.Column("engine_version", sa.String(20), nullable=False),
        sa.Column("model_version", sa.String(40), nullable=True),
        sa.Column("processing_ms", sa.Integer(), nullable=False),
        sa.CheckConstraint(
            "risk_level IN ('high','suspicious','no_strong_signs','not_enough_info')", name="ck_risk_level"
        ),
        sa.CheckConstraint("processing_ms >= 0", name="ck_processing_ms"),
    )
    op.create_index("ix_analyses_created_at", "analyses", ["created_at"])

    op.create_table(
        "feedback",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column(
            "analysis_id",
            sa.Uuid(),
            sa.ForeignKey("analyses.id", ondelete="CASCADE"),
            nullable=False,
            unique=True,
        ),
        sa.Column("verdict", sa.String(10), nullable=False),
        sa.Column("redacted_text", sa.Text(), nullable=True),
        sa.Column("consent_given_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("status", sa.String(10), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("verdict IN ('correct','incorrect')", name="ck_verdict"),
        sa.CheckConstraint("status IN ('new','reviewed','dismissed')", name="ck_status"),
        sa.CheckConstraint(
            "redacted_text IS NULL OR consent_given_at IS NOT NULL", name="ck_text_needs_consent"
        ),
    )
    op.create_index("ix_feedback_status_created", "feedback", ["status", "created_at"])

    op.create_table(
        "admin_users",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("username", sa.String(50), nullable=False, unique=True),
        sa.Column("password_hash", sa.String(200), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_table(
        "admin_sessions",
        sa.Column("token_hash", sa.String(64), primary_key=True),
        sa.Column("admin_id", sa.Uuid(), sa.ForeignKey("admin_users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("csrf_token", sa.String(64), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
    )


def downgrade() -> None:
    for table in ("admin_sessions", "admin_users", "feedback", "analyses"):
        op.drop_table(table)
