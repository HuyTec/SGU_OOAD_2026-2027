"""Phiếu nhập giữ các dòng hàng trong cùng chứng từ như class diagram."""

from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING, TypedDict

from sqlalchemy import JSON, CheckConstraint, DateTime, Enum, ForeignKey, Numeric
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ooad.core.database import Base
from ooad.models.enums import ReceiptStatus

if TYPE_CHECKING:
    from ooad.models.employee_model import EmployeeModel


class ReceiptLine(TypedDict):
    """Cấu trúc JSON của dòng nhập; tiền là chuỗi Decimal, không dùng float."""

    product_code: str
    size: str
    quantity: int
    unit_price: str
    line_total: str


class GoodsReceiptModel(Base):
    """PhieuNhap: id là PK; creator_id và confirmed_by_id tham chiếu employees."""

    __tablename__ = "goods_receipts"
    __table_args__ = (CheckConstraint("total_amount >= 0", name="ck_receipts_total_nonnegative"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    creator_id: Mapped[int] = mapped_column(ForeignKey("employees.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    status: Mapped[ReceiptStatus] = mapped_column(
        Enum(
            ReceiptStatus,
            values_callable=lambda enum: [item.value for item in enum],
            native_enum=False,
            create_constraint=True,
            name="receipt_status",
        ),
        default=ReceiptStatus.PENDING,
    )
    total_amount: Mapped[Decimal] = mapped_column(Numeric(14, 2))
    confirmed_by_id: Mapped[int | None] = mapped_column(ForeignKey("employees.id"))
    confirmed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    lines: Mapped[list[ReceiptLine]] = mapped_column(JSON, default=list)

    creator: Mapped[EmployeeModel] = relationship(foreign_keys=[creator_id])
    confirmed_by: Mapped[EmployeeModel | None] = relationship(foreign_keys=[confirmed_by_id])
