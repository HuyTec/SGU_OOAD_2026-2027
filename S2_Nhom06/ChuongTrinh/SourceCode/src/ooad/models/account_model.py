"""Ánh xạ TaiKhoan theo RDM trang 40."""

from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    ForeignKey,
    String,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ooad.core.database import Base
from ooad.models.enums import (
    AccountRole,
    AccountStatus,
)
from ooad.models.types import Identifier, enum_column

if TYPE_CHECKING:
    from ooad.models.employee_model import EmployeeModel


class AccountModel(Base):
    """TaiKhoan."""

    __tablename__ = "TaiKhoan"
    __table_args__ = (
        CheckConstraint("length(tenDangNhap) <= 100", name="ck_TaiKhoan_tenDangNhap_length"),
        CheckConstraint("length(matKhau) <= 255", name="ck_TaiKhoan_matKhau_length"),
    )
    id: Mapped[int] = mapped_column("maTaiKhoan", Identifier, primary_key=True)
    employee_id: Mapped[int] = mapped_column(
        "maNhanVien", BigInteger(), ForeignKey("NhanVien.maNhanVien"), unique=True
    )
    username: Mapped[str] = mapped_column("tenDangNhap", String(100), unique=True)
    password_hash: Mapped[str] = mapped_column("matKhau", String(255))
    role: Mapped[AccountRole] = mapped_column(
        "vaiTro", enum_column(AccountRole), default=AccountRole.EMPLOYEE
    )
    status: Mapped[AccountStatus] = mapped_column(
        "trangThai", enum_column(AccountStatus), default=AccountStatus.ACTIVE
    )

    employee: Mapped[EmployeeModel] = relationship(back_populates="account")
