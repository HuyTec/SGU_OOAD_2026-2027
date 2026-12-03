"""Nghiệp vụ mẫu dùng chung cho API và UI."""

from decimal import Decimal

from ooad.domain.errors import DuplicateProductError, ProductNotFoundError
from ooad.domain.product import Product
from ooad.domain.product_repository import ProductRepository


class ProductService:
    """Điều phối sản phẩm qua repository được inject từ bên ngoài."""

    def __init__(self, repository: ProductRepository) -> None:
        self.repository = repository

    def create(self, *, code: str, name: str, price: Decimal) -> Product:
        """Kiểm tra dữ liệu và trùng mã trước khi lưu sản phẩm."""
        product = Product(code=code, name=name, price=price)
        if self.repository.get(product.code) is not None:
            raise DuplicateProductError("Mã sản phẩm đã tồn tại.")
        return self.repository.add(product)

    def get(self, code: str) -> Product:
        """Đọc sản phẩm hoặc báo lỗi không tìm thấy."""
        product = self.repository.get(code)
        if product is None:
            raise ProductNotFoundError("Không tìm thấy sản phẩm.")
        return product

    def list_visible(self, *, limit: int = 50, offset: int = 0) -> list[Product]:
        """Tra cứu một trang sản phẩm đang hiển thị."""
        return self.repository.list_visible(limit=limit, offset=offset)
