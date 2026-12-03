"""UC2, thông tin danh mục không phát sinh số lượng tồn."""

from dataclasses import replace
from decimal import Decimal

from ooad.domain.errors import DuplicateProductError, InvalidProductError, ProductNotFoundError
from ooad.domain.product import Product
from ooad.domain.product_repository import ProductRepository


def size_list(sizes: list[str]) -> list[str]:
    cleaned = [s.strip() for s in sizes]
    if any(not s or len(s) > 50 for s in cleaned) or len(set(cleaned)) != len(cleaned):
        raise InvalidProductError("Kích cỡ trống, trùng hoặc quá dài.")
    return cleaned


class ProductService:
    def __init__(self, repository: ProductRepository) -> None:
        self.repository = repository

    def create(
        self,
        *,
        code: str,
        name: str,
        price: Decimal,
        category: str = "",
        unit: str = "",
        description: str = "",
        image_url: str = "",
        low_stock_threshold: int = 5,
        sizes: list[str] | None = None,
    ) -> Product:
        product = Product(
            code,
            name,
            price,
            True,
            category,
            unit,
            description,
            image_url,
            low_stock_threshold,
            dict.fromkeys(size_list(sizes or []), 0),
        )
        if self.repository.code_exists(product.code):
            raise DuplicateProductError("Mã sản phẩm đã tồn tại.")
        return self.repository.add(product)

    def get(self, code: str) -> Product:
        product = self.repository.get(code)
        if product is None:
            raise ProductNotFoundError("Không tìm thấy sản phẩm.")
        return product

    def list_visible(self, *, limit: int = 50, offset: int = 0) -> list[Product]:
        return self.repository.list_visible(limit=limit, offset=offset)

    def search(
        self,
        code: str = "",
        name: str = "",
        category: str = "",
        visible: bool | None = None,
        limit: int | None = None,
        offset: int = 0,
    ) -> list[Product]:
        return self.repository.search(code, name, category, visible, limit, offset)

    def edit(
        self,
        code: str,
        *,
        name: str | None = None,
        price: Decimal | None = None,
        category: str | None = None,
        unit: str | None = None,
        description: str | None = None,
        image_url: str | None = None,
        low_stock_threshold: int | None = None,
        sizes: list[str] | None = None,
    ) -> Product:
        old = self.get(code)
        updated = replace(
            old,
            name=old.name if name is None else name,
            price=old.price if price is None else price,
            category=old.category if category is None else category,
            unit=old.unit if unit is None else unit,
            description=old.description if description is None else description,
            image_url=old.image_url if image_url is None else image_url,
            low_stock_threshold=old.low_stock_threshold
            if low_stock_threshold is None
            else low_stock_threshold,
        )
        return self.repository.save(updated, size_list(sizes) if sizes is not None else None)

    def visibility(self, code: str, visible: bool) -> Product:
        if not self.repository.set_visibility(code, visible):
            raise ProductNotFoundError("Không tìm thấy sản phẩm.")
        return self.get(code)
