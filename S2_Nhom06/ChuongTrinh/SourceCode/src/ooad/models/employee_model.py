"""Hồ sơ nhân viên, không chứa thông tin xác thực."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from sqlalchemy import Date, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ooad.core.database import Base

if TYPE_CHECKING:
    from ooad.models.account_model import AccountModel


class EmployeeModel(Base):
    """NhanVien: hồ sơ của cả Quản lý và Nhân viên; id là PK."""

    __tablename__ = "employees"

    id: Mapped[int] = mapped_column(primary_key=True)
    full_name: Mapped[str] = mapped_column(String(200))
    phone: Mapped[str] = mapped_column(String(20))
    email: Mapped[str] = mapped_column(String(254))
    position: Mapped[str] = mapped_column(String(100))
    hired_on: Mapped[date] = mapped_column(Date)

    account: Mapped[AccountModel | None] = relationship(back_populates="employee")
