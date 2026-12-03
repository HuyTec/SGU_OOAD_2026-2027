"""Ánh xạ SanPhamKichCo theo RDM trang 40."""

from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import (
    CheckConstraint,
    ForeignKey,
    Integer,
    String,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ooad.core.database import Base

if TYPE_CHECKING:
    from ooad.models.product_model import ProductModel


class ProductSizeModel(Base):
    """SanPhamKichCo."""

    __tablename__ = "SanPhamKichCo"
    __table_args__ = (
        CheckConstraint("length(maSanPham) <= 30", name="ck_SanPhamKichCo_maSanPham_length"),
        CheckConstraint("length(kichCo) <= 50", name="ck_SanPhamKichCo_kichCo_length"),
        CheckConstraint(
            "typeof(soLuongTon) = 'integer' AND soLuongTon >= 0",
            name="ck_SanPhamKichCo_soLuongTon_int",
        ).ddl_if(dialect="sqlite"),
    )
    product_code: Mapped[str] = mapped_column(
        "maSanPham", String(30), ForeignKey("SanPham.maSanPham"), primary_key=True
    )
    size: Mapped[str] = mapped_column("kichCo", String(50), primary_key=True)
    quantity: Mapped[int] = mapped_column("soLuongTon", Integer())

    product: Mapped[ProductModel] = relationship(back_populates="sizes")
