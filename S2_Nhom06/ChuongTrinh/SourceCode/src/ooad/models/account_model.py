"""Tài khoản đăng nhập liên kết duy nhất với một hồ sơ nhân viên."""

from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import Enum, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ooad.core.database import Base
from ooad.models.enums import AccountRole, AccountStatus

if TYPE_CHECKING:
    from ooad.models.employee_model import EmployeeModel


class AccountModel(Base):
    """TaiKhoan: id là PK, employee_id là FK UNIQUE, username là UNIQUE."""

    __tablename__ = "accounts"

    id: Mapped[int] = mapped_column(primary_key=True)
    employee_id: Mapped[int] = mapped_column(ForeignKey("employees.id"), unique=True)
    username: Mapped[str] = mapped_column(String(64), unique=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    role: Mapped[AccountRole] = mapped_column(
        Enum(
            AccountRole,
            values_callable=lambda enum: [item.value for item in enum],
            native_enum=False,
            create_constraint=True,
            name="account_role",
        ),
        default=AccountRole.EMPLOYEE,
    )
    status: Mapped[AccountStatus] = mapped_column(
        Enum(
            AccountStatus,
            values_callable=lambda enum: [item.value for item in enum],
            native_enum=False,
            create_constraint=True,
            name="account_status",
        ),
        default=AccountStatus.ACTIVE,
    )

    employee: Mapped[EmployeeModel] = relationship(back_populates="account")
