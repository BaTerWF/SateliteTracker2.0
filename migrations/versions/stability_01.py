"""Restrict legacy keys to read access and index TLE history."""
from alembic import op
import sqlalchemy as sa

revision = "stability_01"
down_revision = "add_api_keys_table"


def upgrade():
    op.create_index("uq_tle_satellite_epoch", "tle_data", ["satellite_id", "epoch"], unique=True)
    op.add_column("api_keys", sa.Column("role", sa.String(16), nullable=False, server_default="viewer"))


def downgrade():
    op.drop_column("api_keys", "role")
    op.drop_index("uq_tle_satellite_epoch", table_name="tle_data")
