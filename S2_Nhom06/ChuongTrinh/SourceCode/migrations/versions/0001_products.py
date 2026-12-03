"""Tạo bảng sản phẩm mẫu."""

import sqlalchemy as sa
from alembic import op

revision = "0001_products"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Thêm schema tối thiểu của luồng sản phẩm mẫu."""
    op.create_table(
        "products",
        sa.Column("code", sa.String(64), primary_key=True),
        sa.Column("name", sa.String(200), nullable=False),
        sa.Column("price", sa.Numeric(14, 2), nullable=False),
        sa.Column("is_visible", sa.Boolean(), nullable=False),
        sa.CheckConstraint("price >= 0", name="ck_products_price_nonnegative"),
    )


def downgrade() -> None:
    """Gỡ bảng sản phẩm khi chủ động rollback migration."""
    op.drop_table("products")
