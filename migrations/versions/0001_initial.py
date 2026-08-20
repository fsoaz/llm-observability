"""Create the initial empty database revision.

Revision ID: 0001_initial
Revises:
Create Date: 2026-08-20
"""

revision: str = "0001_initial"
down_revision: None = None
branch_labels: None = None
depends_on: None = None


def upgrade() -> None:
    """Apply the empty initial revision."""


def downgrade() -> None:
    """Revert the empty initial revision."""
