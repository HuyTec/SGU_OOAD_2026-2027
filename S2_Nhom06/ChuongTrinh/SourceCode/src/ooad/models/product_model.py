"""Ánh xạ dữ liệu sản phẩm sang bảng SQL."""

from decimal import Decimal

from sqlalchemy import JSON, Boolean, CheckConstraint, Numeric, String, Text
from sqlalchemy.ext.mutable import MutableDict
from sqlalchemy.orm import Mapped, mapped_column

from ooad.core.database import Base


class ProductModel(Base):
    """SanPham: code là PK; stock_by_size lưu kích cỡ và số lượng tồn."""

    __tablename__ = "products"
    __table_args__ = (
        CheckConstraint("price >= 0", name="ck_products_price_nonnegative"),
        CheckConstraint("low_stock_threshold >= 0", name="ck_products_threshold_nonnegative"),
    )

    code: Mapped[str] = mapped_column(String(64), primary_key=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    price: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    is_visible: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    category: Mapped[str] = mapped_column(String(100), default="", server_default="")
    unit: Mapped[str] = mapped_column(String(50), default="", server_default="")
    description: Mapped[str] = mapped_column(Text, default="", server_default="")
    image_url: Mapped[str] = mapped_column(String(1000), default="", server_default="")
    low_stock_threshold: Mapped[int] = mapped_column(default=5, server_default="5")
    stock_by_size: Mapped[dict[str, int]] = mapped_column(
        MutableDict.as_mutable(JSON), default=dict, server_default="{}"
    )
