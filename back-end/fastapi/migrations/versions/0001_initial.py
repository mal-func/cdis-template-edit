"""Initial CDIS schema from SQLAlchemy metadata (Prisma-equivalent columns)."""
from alembic import op
from app.database import Base
from app import models  # noqa: F401
revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None
def upgrade():
    # Keep the original migration immutable in effect: newer models belong to newer revisions.\n    tables = [table for table in Base.metadata.sorted_tables if table.name != "machine_api_keys"]\n    Base.metadata.create_all(bind=op.get_bind(), tables=tables)
def downgrade():
    Base.metadata.drop_all(bind=op.get_bind())
