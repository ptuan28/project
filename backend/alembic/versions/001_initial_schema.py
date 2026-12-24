"""Initial schema migration for MatchHub (21 core tables).

Revision ID: 001_initial_schema
Revises:
"""

from __future__ import annotations

from alembic import op

from app.core.database import Base
from app.models import models  # noqa: F401

revision = "001_initial_schema"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    Base.metadata.create_all(bind=bind)


def downgrade() -> None:
    bind = op.get_bind()
    Base.metadata.drop_all(bind=bind)
