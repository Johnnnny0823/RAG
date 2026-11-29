"""Store private product research snapshots separately from patent runs."""

import sqlalchemy as sa
from alembic import op

revision = "0024_product_research"
down_revision = "0023_patent_priorities"
branch_labels = None
depends_on = None


def upgrade():
    op.execute("""
        CREATE TABLE product_research_runs (
            id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
            user_id uuid NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            created_at timestamptz NOT NULL DEFAULT now(),
            snapshot jsonb NOT NULL CHECK (jsonb_typeof(snapshot) = 'object')
        )
    """)
    op.create_index(
        "ix_product_research_owner_time",
        "product_research_runs",
        ["user_id", "created_at", "id"],
    )


def downgrade():
    if (
        op.get_bind()
        .execute(sa.text("SELECT EXISTS (SELECT 1 FROM product_research_runs)"))
        .scalar_one()
    ):
        raise RuntimeError("Downgrade would discard private product research")
    op.drop_table("product_research_runs")
