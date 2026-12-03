"""Ánh xạ ChiTietDonHang theo RDM trang 40."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    ForeignKey,
    ForeignKeyConstraint,
    Integer,
    String,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ooad.core.database import Base
from ooad.models.types import ExactMoney

if TYPE_CHECKING:
    from ooad.models.order_model import OrderModel


class OrderItemModel(Base):
    """ChiTietDonHang."""

    __tablename__ = "ChiTietDonHang"
    __table_args__ = (
        CheckConstraint("length(maSanPham) <= 30", name="ck_ChiTietDonHang_maSanPham_length"),
        CheckConstraint("length(kichCo) <= 50", name="ck_ChiTietDonHang_kichCo_length"),
        CheckConstraint(
            "typeof(soLuong) = 'integer' AND soLuong >= 1", name="ck_ChiTietDonHang_soLuong_int"
        ).ddl_if(dialect="sqlite"),
        CheckConstraint(
            "typeof(donGiaBan) = 'integer' AND donGiaBan BETWEEN 0 AND 999999999999999999",
            name="ck_ChiTietDonHang_donGiaBan_money",
        ).ddl_if(dialect="sqlite"),
        CheckConstraint(
            "typeof(thanhTien) = 'integer' AND thanhTien BETWEEN 0 AND 999999999999999999",
            name="ck_ChiTietDonHang_thanhTien_money",
        ).ddl_if(dialect="sqlite"),
        ForeignKeyConstraint(
            ["maSanPham", "kichCo"], ["SanPhamKichCo.maSanPham", "SanPhamKichCo.kichCo"]
        ),
    )
    order_id: Mapped[int] = mapped_column(
        "maDonHang", BigInteger(), ForeignKey("DonHang.maDonHang"), primary_key=True
    )
    product_code: Mapped[str] = mapped_column("maSanPham", String(30), primary_key=True)
    size: Mapped[str] = mapped_column("kichCo", String(50), primary_key=True)
    quantity: Mapped[int] = mapped_column("soLuong", Integer())
    unit_price: Mapped[Decimal] = mapped_column("donGiaBan", ExactMoney())
    line_total: Mapped[Decimal] = mapped_column("thanhTien", ExactMoney())

    order: Mapped[OrderModel] = relationship(back_populates="items")
