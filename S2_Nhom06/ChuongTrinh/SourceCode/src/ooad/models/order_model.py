"""Đơn bán hàng và thông tin xác nhận thanh toán hoặc hủy."""

from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, DateTime, Enum, ForeignKey, Numeric
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ooad.core.database import Base
from ooad.models.enums import OrderStatus, PaymentMethod

if TYPE_CHECKING:
    from ooad.models.customer_model import CustomerModel
    from ooad.models.employee_model import EmployeeModel
    from ooad.models.order_item_model import OrderItemModel


class OrderModel(Base):
    """DonHang: id là PK; các mã khách/người thao tác là FK."""

    __tablename__ = "orders"
    __table_args__ = (
        CheckConstraint("total_amount >= 0", name="ck_orders_total_nonnegative"),
        CheckConstraint("amount_received >= 0", name="ck_orders_received_nonnegative"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    customer_id: Mapped[int] = mapped_column(ForeignKey("customers.id"))
    creator_id: Mapped[int] = mapped_column(ForeignKey("employees.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    status: Mapped[OrderStatus] = mapped_column(
        Enum(
            OrderStatus,
            values_callable=lambda enum: [item.value for item in enum],
            native_enum=False,
            create_constraint=True,
            name="order_status",
        ),
        default=OrderStatus.PENDING,
    )
    total_amount: Mapped[Decimal] = mapped_column(Numeric(14, 2))
    payment_method: Mapped[PaymentMethod | None] = mapped_column(
        Enum(
            PaymentMethod,
            values_callable=lambda enum: [item.value for item in enum],
            native_enum=False,
            create_constraint=True,
            name="payment_method",
        )
    )
    amount_received: Mapped[Decimal | None] = mapped_column(Numeric(14, 2))
    paid_by_id: Mapped[int | None] = mapped_column(ForeignKey("employees.id"))
    paid_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    cancelled_by_id: Mapped[int | None] = mapped_column(ForeignKey("employees.id"))
    cancelled_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    customer: Mapped[CustomerModel] = relationship()
    creator: Mapped[EmployeeModel] = relationship(foreign_keys=[creator_id])
    paid_by: Mapped[EmployeeModel | None] = relationship(foreign_keys=[paid_by_id])
    cancelled_by: Mapped[EmployeeModel | None] = relationship(foreign_keys=[cancelled_by_id])
    items: Mapped[list[OrderItemModel]] = relationship(back_populates="order")
