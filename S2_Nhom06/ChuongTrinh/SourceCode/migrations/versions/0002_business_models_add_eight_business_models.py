"""Bổ sung bảy bảng và hoàn thiện sản phẩm theo tám lớp nghiệp vụ."""

import sqlalchemy as sa
from alembic import op

revision = "0002_business_models"
down_revision = "0001_products"
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Mở rộng schema, giữ dữ liệu sản phẩm đã có từ skeleton."""
    op.create_table(
        "customers",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("full_name", sa.String(length=200), nullable=False),
        sa.Column("phone", sa.String(length=20), nullable=False),
        sa.Column("address", sa.String(length=500), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_table(
        "employees",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("full_name", sa.String(length=200), nullable=False),
        sa.Column("phone", sa.String(length=20), nullable=False),
        sa.Column("email", sa.String(length=254), nullable=False),
        sa.Column("position", sa.String(length=100), nullable=False),
        sa.Column("hired_on", sa.Date(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_table(
        "accounts",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("employee_id", sa.Integer(), nullable=False),
        sa.Column("username", sa.String(length=64), nullable=False),
        sa.Column("password_hash", sa.String(length=255), nullable=False),
        sa.Column(
            "role",
            sa.Enum(
                "QuanLy", "NhanVien", name="account_role", native_enum=False, create_constraint=True
            ),
            nullable=False,
        ),
        sa.Column(
            "status",
            sa.Enum(
                "DangHoatDong",
                "VoHieuHoa",
                name="account_status",
                native_enum=False,
                create_constraint=True,
            ),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["employee_id"],
            ["employees.id"],
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("employee_id"),
        sa.UniqueConstraint("username"),
    )
    op.create_table(
        "goods_receipts",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("creator_id", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column(
            "status",
            sa.Enum(
                "ChoXacNhan",
                "DaXacNhan",
                "DaHuy",
                name="receipt_status",
                native_enum=False,
                create_constraint=True,
            ),
            nullable=False,
        ),
        sa.Column("total_amount", sa.Numeric(precision=14, scale=2), nullable=False),
        sa.Column("confirmed_by_id", sa.Integer(), nullable=True),
        sa.Column("confirmed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("lines", sa.JSON(), nullable=False),
        sa.CheckConstraint("total_amount >= 0", name="ck_receipts_total_nonnegative"),
        sa.ForeignKeyConstraint(
            ["confirmed_by_id"],
            ["employees.id"],
        ),
        sa.ForeignKeyConstraint(
            ["creator_id"],
            ["employees.id"],
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_table(
        "orders",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("customer_id", sa.Integer(), nullable=False),
        sa.Column("creator_id", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column(
            "status",
            sa.Enum(
                "ChoThanhToan",
                "DaThanhToan",
                "DaHuy",
                name="order_status",
                native_enum=False,
                create_constraint=True,
            ),
            nullable=False,
        ),
        sa.Column("total_amount", sa.Numeric(precision=14, scale=2), nullable=False),
        sa.Column(
            "payment_method",
            sa.Enum(
                "TienMat",
                "ChuyenKhoan",
                name="payment_method",
                native_enum=False,
                create_constraint=True,
            ),
            nullable=True,
        ),
        sa.Column("amount_received", sa.Numeric(precision=14, scale=2), nullable=True),
        sa.Column("paid_by_id", sa.Integer(), nullable=True),
        sa.Column("paid_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("cancelled_by_id", sa.Integer(), nullable=True),
        sa.Column("cancelled_at", sa.DateTime(timezone=True), nullable=True),
        sa.CheckConstraint("amount_received >= 0", name="ck_orders_received_nonnegative"),
        sa.CheckConstraint("total_amount >= 0", name="ck_orders_total_nonnegative"),
        sa.ForeignKeyConstraint(
            ["cancelled_by_id"],
            ["employees.id"],
        ),
        sa.ForeignKeyConstraint(
            ["creator_id"],
            ["employees.id"],
        ),
        sa.ForeignKeyConstraint(
            ["customer_id"],
            ["customers.id"],
        ),
        sa.ForeignKeyConstraint(
            ["paid_by_id"],
            ["employees.id"],
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_table(
        "order_items",
        sa.Column("order_id", sa.Integer(), nullable=False),
        sa.Column("product_code", sa.String(length=64), nullable=False),
        sa.Column("size", sa.String(length=50), nullable=False),
        sa.Column("quantity", sa.Integer(), nullable=False),
        sa.Column("unit_price", sa.Numeric(precision=14, scale=2), nullable=False),
        sa.Column("line_total", sa.Numeric(precision=14, scale=2), nullable=False),
        sa.CheckConstraint("line_total >= 0", name="ck_order_items_total_nonnegative"),
        sa.CheckConstraint("quantity > 0", name="ck_order_items_quantity_positive"),
        sa.CheckConstraint("unit_price >= 0", name="ck_order_items_price_nonnegative"),
        sa.ForeignKeyConstraint(
            ["order_id"],
            ["orders.id"],
        ),
        sa.ForeignKeyConstraint(
            ["product_code"],
            ["products.code"],
        ),
        sa.PrimaryKeyConstraint("order_id", "product_code", "size"),
    )
    op.create_table(
        "stock_movements",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("product_code", sa.String(length=64), nullable=False),
        sa.Column("size", sa.String(length=50), nullable=False),
        sa.Column(
            "movement_type",
            sa.Enum(
                "NHAP",
                "BAN",
                "DIEU_CHINH",
                name="movement_type",
                native_enum=False,
                create_constraint=True,
            ),
            nullable=False,
        ),
        sa.Column("quantity_before", sa.Integer(), nullable=False),
        sa.Column("quantity_after", sa.Integer(), nullable=False),
        sa.Column("reason", sa.String(length=500), nullable=True),
        sa.Column("performed_by_id", sa.Integer(), nullable=False),
        sa.Column("performed_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("receipt_id", sa.Integer(), nullable=True),
        sa.Column("order_id", sa.Integer(), nullable=True),
        sa.CheckConstraint(
            "(movement_type = 'NHAP' AND receipt_id IS NOT NULL AND order_id IS NULL) OR "
            "(movement_type = 'BAN' AND order_id IS NOT NULL AND receipt_id IS NULL) OR "
            "(movement_type = 'DIEU_CHINH' AND receipt_id IS NULL AND order_id IS NULL "
            "AND reason IS NOT NULL AND length(trim(reason)) > 0)",
            name="ck_movements_source",
        ),
        sa.CheckConstraint("quantity_after >= 0", name="ck_movements_after_nonnegative"),
        sa.CheckConstraint("quantity_before >= 0", name="ck_movements_before_nonnegative"),
        sa.ForeignKeyConstraint(
            ["order_id"],
            ["orders.id"],
        ),
        sa.ForeignKeyConstraint(
            ["performed_by_id"],
            ["employees.id"],
        ),
        sa.ForeignKeyConstraint(
            ["product_code"],
            ["products.code"],
        ),
        sa.ForeignKeyConstraint(
            ["receipt_id"],
            ["goods_receipts.id"],
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    with op.batch_alter_table("products", schema=None) as batch_op:
        batch_op.add_column(
            sa.Column("category", sa.String(length=100), server_default="", nullable=False)
        )
        batch_op.add_column(
            sa.Column("unit", sa.String(length=50), server_default="", nullable=False)
        )
        batch_op.add_column(sa.Column("description", sa.Text(), server_default="", nullable=False))
        batch_op.add_column(
            sa.Column("image_url", sa.String(length=1000), server_default="", nullable=False)
        )
        batch_op.add_column(
            sa.Column("low_stock_threshold", sa.Integer(), server_default="5", nullable=False)
        )
        batch_op.add_column(
            sa.Column("stock_by_size", sa.JSON(), server_default="{}", nullable=False)
        )
        batch_op.create_check_constraint(
            "ck_products_threshold_nonnegative", "low_stock_threshold >= 0"
        )


def downgrade() -> None:
    """Gỡ bảng phụ thuộc trước khi thu gọn bảng sản phẩm."""
    op.drop_table("stock_movements")
    op.drop_table("order_items")
    op.drop_table("orders")
    op.drop_table("goods_receipts")
    op.drop_table("accounts")
    op.drop_table("employees")
    op.drop_table("customers")
    with op.batch_alter_table("products", schema=None) as batch_op:
        batch_op.drop_constraint("ck_products_threshold_nonnegative", type_="check")
        batch_op.drop_column("stock_by_size")
        batch_op.drop_column("low_stock_threshold")
        batch_op.drop_column("image_url")
        batch_op.drop_column("description")
        batch_op.drop_column("unit")
        batch_op.drop_column("category")
