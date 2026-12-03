"""Ánh xạ PhieuNhap theo RDM trang 40."""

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
    ReceiptStatus,
)
from ooad.models.types import ExactMoney, Identifier, enum_column

if TYPE_CHECKING:
    from ooad.models.employee_model import EmployeeModel
    from ooad.models.receipt_line_model import ReceiptLineModel


class GoodsReceiptModel(Base):
    """PhieuNhap."""

    __tablename__ = "PhieuNhap"
    __table_args__ = (
        CheckConstraint(
            "typeof(tongGiaTri) = 'integer' AND tongGiaTri BETWEEN 0 AND 999999999999999999",
            name="ck_PhieuNhap_tongGiaTri_money",
        ).ddl_if(dialect="sqlite"),
    )
    id: Mapped[int] = mapped_column("maPhieuNhap", Identifier, primary_key=True)
    creator_id: Mapped[int] = mapped_column(
        "maNguoiLap", BigInteger(), ForeignKey("NhanVien.maNhanVien")
    )
    created_at: Mapped[datetime] = mapped_column("ngayLap", DateTime())
    status: Mapped[ReceiptStatus] = mapped_column(
        "trangThai", enum_column(ReceiptStatus), default=ReceiptStatus.PENDING
    )
    total_amount: Mapped[Decimal] = mapped_column("tongGiaTri", ExactMoney())
    confirmed_by_id: Mapped[int | None] = mapped_column(
        "maNguoiXacNhan", BigInteger(), ForeignKey("NhanVien.maNhanVien")
    )
    confirmed_at: Mapped[datetime | None] = mapped_column("thoiDiemXacNhan", DateTime())

    lines: Mapped[list[ReceiptLineModel]] = relationship(
        back_populates="receipt", order_by="ReceiptLineModel.line_number", lazy="selectin"
    )
    creator: Mapped[EmployeeModel] = relationship(foreign_keys=[creator_id])
    confirmed_by: Mapped[EmployeeModel | None] = relationship(foreign_keys=[confirmed_by_id])
