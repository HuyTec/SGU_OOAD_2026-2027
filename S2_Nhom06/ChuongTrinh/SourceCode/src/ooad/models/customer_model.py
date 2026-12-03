"""Ánh xạ KhachHang theo RDM trang 40."""

from __future__ import annotations

from sqlalchemy import (
    CheckConstraint,
    String,
)
from sqlalchemy.orm import Mapped, mapped_column

from ooad.core.database import Base
from ooad.models.types import Identifier


class CustomerModel(Base):
    """KhachHang."""

    __tablename__ = "KhachHang"
    __table_args__ = (
        CheckConstraint("length(hoTen) <= 150", name="ck_KhachHang_hoTen_length"),
        CheckConstraint("length(soDienThoai) <= 20", name="ck_KhachHang_soDienThoai_length"),
        CheckConstraint("length(diaChi) <= 255", name="ck_KhachHang_diaChi_length"),
    )
    id: Mapped[int] = mapped_column("maKhachHang", Identifier, primary_key=True)
    full_name: Mapped[str] = mapped_column("hoTen", String(150))
    phone: Mapped[str] = mapped_column("soDienThoai", String(20))
    address: Mapped[str] = mapped_column("diaChi", String(255))
