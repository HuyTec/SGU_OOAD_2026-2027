"""Ánh xạ SanPham theo RDM trang 40."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Integer,
    String,
    Text,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ooad.core.database import Base
from ooad.models.types import ExactMoney

if TYPE_CHECKING:
    from ooad.models.product_size_model import ProductSizeModel


class ProductModel(Base):
    """SanPham."""

    __tablename__ = "SanPham"
    __table_args__ = (
        CheckConstraint("length(maSanPham) <= 30", name="ck_SanPham_maSanPham_length"),
        CheckConstraint("length(tenSanPham) <= 150", name="ck_SanPham_tenSanPham_length"),
        CheckConstraint("length(loaiSanPham) <= 100", name="ck_SanPham_loaiSanPham_length"),
        CheckConstraint("length(donViTinh) <= 30", name="ck_SanPham_donViTinh_length"),
        CheckConstraint(
            "typeof(giaBan) = 'integer' AND giaBan BETWEEN 0 AND 999999999999999999",
            name="ck_SanPham_giaBan_money",
        ).ddl_if(dialect="sqlite"),
        CheckConstraint("length(hinhAnh) <= 500", name="ck_SanPham_hinhAnh_length"),
        CheckConstraint(
            "typeof(nguongCanhBao) = 'integer' AND nguongCanhBao >= 0",
            name="ck_SanPham_nguongCanhBao_int",
        ).ddl_if(dialect="sqlite"),
    )
    code: Mapped[str] = mapped_column("maSanPham", String(30), primary_key=True)
    name: Mapped[str] = mapped_column("tenSanPham", String(150))
    category: Mapped[str] = mapped_column("loaiSanPham", String(100), default="")
    unit: Mapped[str] = mapped_column("donViTinh", String(30), default="")
    price: Mapped[Decimal] = mapped_column("giaBan", ExactMoney())
    description: Mapped[str] = mapped_column("moTa", Text(), default="")
    image_url: Mapped[str] = mapped_column("hinhAnh", String(500), default="")
    is_visible: Mapped[bool] = mapped_column(
        "hienThi", Boolean(create_constraint=True, name="visible_flag"), default=True
    )
    low_stock_threshold: Mapped[int] = mapped_column(
        "nguongCanhBao", Integer(), default=5, server_default=text("5")
    )

    sizes: Mapped[list[ProductSizeModel]] = relationship(
        back_populates="product",
        cascade="all, delete-orphan",
        order_by="ProductSizeModel.size",
        lazy="selectin",
    )
