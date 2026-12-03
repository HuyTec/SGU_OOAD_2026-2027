"""Ánh xạ ChiTietPhieuNhap theo RDM trang 40."""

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
    from ooad.models.goods_receipt_model import GoodsReceiptModel


class ReceiptLineModel(Base):
    """ChiTietPhieuNhap."""

    __tablename__ = "ChiTietPhieuNhap"
    __table_args__ = (
        CheckConstraint(
            "typeof(soDong) = 'integer' AND soDong >= 1", name="ck_ChiTietPhieuNhap_soDong_int"
        ).ddl_if(dialect="sqlite"),
        CheckConstraint("length(maSanPham) <= 30", name="ck_ChiTietPhieuNhap_maSanPham_length"),
        CheckConstraint("length(kichCo) <= 50", name="ck_ChiTietPhieuNhap_kichCo_length"),
        CheckConstraint(
            "typeof(soLuong) = 'integer' AND soLuong >= 1", name="ck_ChiTietPhieuNhap_soLuong_int"
        ).ddl_if(dialect="sqlite"),
        CheckConstraint(
            "typeof(donGiaNhap) = 'integer' AND donGiaNhap BETWEEN 1 AND 999999999999999999",
            name="ck_ChiTietPhieuNhap_donGiaNhap_money",
        ).ddl_if(dialect="sqlite"),
        CheckConstraint(
            "typeof(thanhTien) = 'integer' AND thanhTien BETWEEN 0 AND 999999999999999999",
            name="ck_ChiTietPhieuNhap_thanhTien_money",
        ).ddl_if(dialect="sqlite"),
        ForeignKeyConstraint(
            ["maSanPham", "kichCo"], ["SanPhamKichCo.maSanPham", "SanPhamKichCo.kichCo"]
        ),
    )
    receipt_id: Mapped[int] = mapped_column(
        "maPhieuNhap", BigInteger(), ForeignKey("PhieuNhap.maPhieuNhap"), primary_key=True
    )
    line_number: Mapped[int] = mapped_column("soDong", Integer(), primary_key=True)
    product_code: Mapped[str] = mapped_column("maSanPham", String(30))
    size: Mapped[str] = mapped_column("kichCo", String(50))
    quantity: Mapped[int] = mapped_column("soLuong", Integer())
    unit_price: Mapped[Decimal] = mapped_column("donGiaNhap", ExactMoney())
    line_total: Mapped[Decimal] = mapped_column("thanhTien", ExactMoney())

    receipt: Mapped[GoodsReceiptModel] = relationship(back_populates="lines")
