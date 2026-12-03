"""Ánh xạ NhanVien theo RDM trang 40."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from sqlalchemy import (
    CheckConstraint,
    Date,
    String,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ooad.core.database import Base
from ooad.models.types import Identifier

if TYPE_CHECKING:
    from ooad.models.account_model import AccountModel


class EmployeeModel(Base):
    """NhanVien."""

    __tablename__ = "NhanVien"
    __table_args__ = (
        CheckConstraint("length(hoTen) <= 150", name="ck_NhanVien_hoTen_length"),
        CheckConstraint("length(soDienThoai) <= 20", name="ck_NhanVien_soDienThoai_length"),
        CheckConstraint("length(email) <= 254", name="ck_NhanVien_email_length"),
        CheckConstraint("length(chucVu) <= 100", name="ck_NhanVien_chucVu_length"),
    )
    id: Mapped[int] = mapped_column("maNhanVien", Identifier, primary_key=True)
    full_name: Mapped[str] = mapped_column("hoTen", String(150))
    phone: Mapped[str] = mapped_column("soDienThoai", String(20))
    email: Mapped[str] = mapped_column("email", String(254))
    position: Mapped[str] = mapped_column("chucVu", String(100))
    hired_on: Mapped[date] = mapped_column("ngayVaoLam", Date())

    account: Mapped[AccountModel | None] = relationship(back_populates="employee")
