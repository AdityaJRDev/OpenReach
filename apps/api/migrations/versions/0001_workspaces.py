"""Create the workspace root only. Retention policy remains undecided."""
import sqlalchemy as sa
from alembic import op

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "workspaces",
        sa.Column("id", sa.Text, primary_key=True),
        sa.Column("name", sa.Text, nullable=False),
        sa.Column("profile", sa.Text, nullable=False, server_default="lite"),
        sa.Column("retention_days", sa.Integer),
        sa.Column("created_at", sa.Text, nullable=False),
        sa.Column("updated_at", sa.Text, nullable=False),
        sa.CheckConstraint("length(id) = 36", name="workspace_id_length"),
        sa.CheckConstraint("length(trim(name)) BETWEEN 1 AND 120", name="workspace_name"),
        sa.CheckConstraint("profile = 'lite'", name="workspace_profile"),
        sa.CheckConstraint("retention_days IS NULL OR retention_days > 0", name="positive_retention"),
    )


def downgrade():
    op.drop_table("workspaces")
