"""Lịch sử nhập, bán và điều chỉnh tồn; không tự cập nhật tồn bằng ORM event."""

from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, DateTime, Enum, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ooad.core.database import Base
from ooad.models.enums import MovementType

if TYPE_CHECKING:
    from ooad.models.employee_model import EmployeeModel
    from ooad.models.goods_receipt_model import GoodsReceiptModel
    from ooad.models.order_model import OrderModel
    from ooad.models.product_model import ProductModel


class StockMovementModel(Base):
    """LichSuTonKho: id là PK; tham chiếu sản phẩm, người thao tác và chứng từ."""

    __tablename__ = "stock_movements"
    __table_args__ = (
        CheckConstraint("quantity_before >= 0", name="ck_movements_before_nonnegative"),
        CheckConstraint("quantity_after >= 0", name="ck_movements_after_nonnegative"),
        CheckConstraint(
            "(movement_type = 'NHAP' AND receipt_id IS NOT NULL AND order_id IS NULL) OR "
            "(movement_type = 'BAN' AND order_id IS NOT NULL AND receipt_id IS NULL) OR "
            "(movement_type = 'DIEU_CHINH' AND receipt_id IS NULL AND order_id IS NULL "
            "AND reason IS NOT NULL AND length(trim(reason)) > 0)",
            name="ck_movements_source",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    product_code: Mapped[str] = mapped_column(ForeignKey("products.code"))
    size: Mapped[str] = mapped_column(String(50))
    movement_type: Mapped[MovementType] = mapped_column(
        Enum(
            MovementType,
            values_callable=lambda enum: [item.value for item in enum],
            native_enum=False,
            create_constraint=True,
            name="movement_type",
        )
    )
    quantity_before: Mapped[int] = mapped_column()
    quantity_after: Mapped[int] = mapped_column()
    reason: Mapped[str | None] = mapped_column(String(500))
    performed_by_id: Mapped[int] = mapped_column(ForeignKey("employees.id"))
    performed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    receipt_id: Mapped[int | None] = mapped_column(ForeignKey("goods_receipts.id"))
    order_id: Mapped[int | None] = mapped_column(ForeignKey("orders.id"))

    product: Mapped[ProductModel] = relationship()
    performed_by: Mapped[EmployeeModel] = relationship()
    receipt: Mapped[GoodsReceiptModel | None] = relationship()
    order: Mapped[OrderModel | None] = relationship()
