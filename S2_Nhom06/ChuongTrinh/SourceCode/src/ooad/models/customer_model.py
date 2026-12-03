"""Thông tin khách hàng phục vụ bán hàng và tra cứu."""

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from ooad.core.database import Base


class CustomerModel(Base):
    """KhachHang: id là PK; không tự tạo tài khoản đăng nhập cho khách."""

    __tablename__ = "customers"

    id: Mapped[int] = mapped_column(primary_key=True)
    full_name: Mapped[str] = mapped_column(String(200))
    phone: Mapped[str] = mapped_column(String(20))
    address: Mapped[str] = mapped_column(String(500))
