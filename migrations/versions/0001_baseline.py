"""Baseline revision: establishes the migration chain without domain tables.

Revision ID: 0001
Revises:
Create Date: 2026-11-19

"""

from __future__ import annotations

from collections.abc import Sequence

# revision identifiers, used by Alembic.
revision: str = "0001"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Baseline migration; domain tables are added by later features."""


def downgrade() -> None:
    """Baseline migration has no schema to roll back."""
