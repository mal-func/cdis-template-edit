"""Add hashed machine API key storage."""
from alembic import op
import sqlalchemy as sa

revision = "0002_machine_api_keys"
down_revision = "0001_initial"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "machine_api_keys",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column("name", sa.String(length=100), nullable=False),
        sa.Column("keyPrefix", sa.String(length=24), nullable=False, unique=True),
        sa.Column("secretHash", sa.String(length=64), nullable=False),
        sa.Column("scopes", sa.JSON(), nullable=False),
        sa.Column("expiresAt", sa.DateTime(), nullable=True),
        sa.Column("revokedAt", sa.DateTime(), nullable=True),
        sa.Column("lastUsedAt", sa.DateTime(), nullable=True),
        sa.Column("createdAt", sa.DateTime(), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_machine_api_keys_keyPrefix", "machine_api_keys", ["keyPrefix"], unique=True)
    op.create_index("ix_machine_api_keys_revokedAt", "machine_api_keys", ["revokedAt"])


def downgrade():
    op.drop_index("ix_machine_api_keys_revokedAt", table_name="machine_api_keys")
    op.drop_index("ix_machine_api_keys_keyPrefix", table_name="machine_api_keys")
    op.drop_table("machine_api_keys")
