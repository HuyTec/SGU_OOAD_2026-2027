"""Ánh xạ LichSuTonKho theo RDM trang 40."""

from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    Integer,
    String,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ooad.core.database import Base
from ooad.models.enums import (
    MovementType,
)
from ooad.models.types import Identifier, enum_column

if TYPE_CHECKING:
    from ooad.models.employee_model import EmployeeModel


class StockMovementModel(Base):
    """LichSuTonKho."""

    __tablename__ = "LichSuTonKho"
    __table_args__ = (
        CheckConstraint("length(maSanPham) <= 30", name="ck_LichSuTonKho_maSanPham_length"),
        CheckConstraint("length(kichCo) <= 50", name="ck_LichSuTonKho_kichCo_length"),
        CheckConstraint(
            "typeof(soLuongTruoc) = 'integer' AND soLuongTruoc >= 0",
            name="ck_LichSuTonKho_soLuongTruoc_int",
        ).ddl_if(dialect="sqlite"),
        CheckConstraint(
            "typeof(soLuongSau) = 'integer' AND soLuongSau >= 0",
            name="ck_LichSuTonKho_soLuongSau_int",
        ).ddl_if(dialect="sqlite"),
        CheckConstraint("length(lyDo) <= 500", name="ck_LichSuTonKho_lyDo_length"),
        ForeignKeyConstraint(
            ["maSanPham", "kichCo"], ["SanPhamKichCo.maSanPham", "SanPhamKichCo.kichCo"]
        ),
        CheckConstraint(
            "(loaiBienDong='NHAP' AND maPhieuNhap IS NOT NULL AND maDonHang IS NULL) "
            "OR (loaiBienDong='BAN' AND maDonHang IS NOT NULL AND maPhieuNhap IS NULL) "
            "OR (loaiBienDong='DIEU_CHINH' AND maPhieuNhap IS NULL AND maDonHang IS NULL"
            " AND lyDo IS NOT NULL AND length(trim(lyDo))>0)",
            name="ck_movement_source",
        ),
    )
    id: Mapped[int] = mapped_column("maBienDong", Identifier, primary_key=True)
    product_code: Mapped[str] = mapped_column("maSanPham", String(30))
    size: Mapped[str] = mapped_column("kichCo", String(50))
    movement_type: Mapped[MovementType] = mapped_column("loaiBienDong", enum_column(MovementType))
    quantity_before: Mapped[int] = mapped_column("soLuongTruoc", Integer())
    quantity_after: Mapped[int] = mapped_column("soLuongSau", Integer())
    reason: Mapped[str | None] = mapped_column("lyDo", String(500))
    performed_by_id: Mapped[int] = mapped_column(
        "maNguoiThucHien", BigInteger(), ForeignKey("NhanVien.maNhanVien")
    )
    performed_at: Mapped[datetime] = mapped_column("thoiDiem", DateTime())
    receipt_id: Mapped[int | None] = mapped_column(
        "maPhieuNhap", BigInteger(), ForeignKey("PhieuNhap.maPhieuNhap")
    )
    order_id: Mapped[int | None] = mapped_column(
        "maDonHang", BigInteger(), ForeignKey("DonHang.maDonHang")
    )

    performed_by: Mapped[EmployeeModel] = relationship()
