# salex_backend/migrations/versions/xxxx_initial.py
"""
Initial Alembic revision skeleton.

TODO:
    - Create all tables according to README schema:
      users, accounts, packages, user_packages,
      products, product_images, product_platform_listings,
      daily_usage, ai_logs, telegram_share_logs, user_settings.
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = "xxxx_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    """
    Apply initial schema.

    TODO:
        - Define all tables and constraints here using op.create_table().
    """
    # TODO: create tables
    pass


def downgrade() -> None:
    """
    Drop initial schema.

    TODO:
        - Drop tables in reverse dependency order using op.drop_table().
    """
    # TODO: drop tables
    pass