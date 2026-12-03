"""Hợp đồng dữ liệu để Service không phụ thuộc SQLAlchemy."""

from typing import Protocol

from ooad.domain.product import Product


class ProductRepository(Protocol):
    """Cổng lưu và đọc sản phẩm; có thể thay bằng fake trong unit test."""

    def get(self, code: str) -> Product | None:
        """Tìm một sản phẩm theo mã."""
        ...

    def list_visible(self, *, limit: int, offset: int) -> list[Product]:
        """Lấy một trang sản phẩm đang hiển thị, sắp theo mã."""
        ...

    def add(self, product: Product) -> Product:
        """Lưu sản phẩm; báo DuplicateProductError nếu trùng mã."""
        ...
