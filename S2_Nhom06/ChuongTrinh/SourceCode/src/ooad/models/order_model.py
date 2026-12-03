"""Ánh xạ DonHang theo RDM trang 40."""

from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    ForeignKey,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ooad.core.database import Base
from ooad.models.enums import (
    OrderStatus,
    PaymentMethod,
)
from ooad.models.types import ExactMoney, Identifier, enum_column

if TYPE_CHECKING:
    from ooad.models.customer_model import CustomerModel
    from ooad.models.employee_model import EmployeeModel
    from ooad.models.order_item_model import OrderItemModel


class OrderModel(Base):
    """DonHang."""

    __tablename__ = "DonHang"
    __table_args__ = (
        CheckConstraint(
            "typeof(tongTien) = 'integer' AND tongTien BETWEEN 0 AND 999999999999999999",
            name="ck_DonHang_tongTien_money",
        ).ddl_if(dialect="sqlite"),
        CheckConstraint(
            "typeof(soTienNhan) = 'integer' AND soTienNhan BETWEEN 0 AND 999999999999999999"
            + " OR soTienNhan IS NULL",
            name="ck_DonHang_soTienNhan_money",
        ).ddl_if(dialect="sqlite"),
    )
    id: Mapped[int] = mapped_column("maDonHang", Identifier, primary_key=True)
    customer_id: Mapped[int] = mapped_column(
        "maKhachHang", BigInteger(), ForeignKey("KhachHang.maKhachHang")
    )
    creator_id: Mapped[int] = mapped_column(
        "maNguoiLap", BigInteger(), ForeignKey("NhanVien.maNhanVien")
    )
    created_at: Mapped[datetime] = mapped_column("thoiDiemLap", DateTime())
    status: Mapped[OrderStatus] = mapped_column(
        "trangThai", enum_column(OrderStatus), default=OrderStatus.PENDING
    )
    total_amount: Mapped[Decimal] = mapped_column("tongTien", ExactMoney())
    payment_method: Mapped[PaymentMethod | None] = mapped_column(
        "phuongThucThanhToan", enum_column(PaymentMethod)
    )
    amount_received: Mapped[Decimal | None] = mapped_column("soTienNhan", ExactMoney())
    paid_by_id: Mapped[int | None] = mapped_column(
        "maNguoiThanhToan", BigInteger(), ForeignKey("NhanVien.maNhanVien")
    )
    paid_at: Mapped[datetime | None] = mapped_column("thoiDiemThanhToan", DateTime())
    cancelled_by_id: Mapped[int | None] = mapped_column(
        "maNguoiHuy", BigInteger(), ForeignKey("NhanVien.maNhanVien")
    )
    cancelled_at: Mapped[datetime | None] = mapped_column("thoiDiemHuy", DateTime())

    items: Mapped[list[OrderItemModel]] = relationship(
        back_populates="order",
        order_by="(OrderItemModel.product_code, OrderItemModel.size)",
        lazy="selectin",
    )
    customer: Mapped[CustomerModel] = relationship()
    creator: Mapped[EmployeeModel] = relationship(foreign_keys=[creator_id])
    paid_by: Mapped[EmployeeModel | None] = relationship(foreign_keys=[paid_by_id])
    cancelled_by: Mapped[EmployeeModel | None] = relationship(foreign_keys=[cancelled_by_id])
