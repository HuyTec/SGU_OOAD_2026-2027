"""Unit test Service không cần HTTP hoặc SQLAlchemy."""

from decimal import Decimal

import pytest

from ooad.domain.errors import DuplicateProductError, InvalidProductError, ProductNotFoundError
from ooad.domain.product import Product
from ooad.services.product_service import ProductService


class FakeProductRepository:
    def __init__(self) -> None:
        self.products: dict[str, Product] = {}

    def code_exists(self, code: str) -> bool:
        return code in self.products

    def get(self, code: str) -> Product | None:
        return self.products.get(code)

    def list_visible(self, *, limit: int, offset: int) -> list[Product]:
        visible = sorted(
            (product for product in self.products.values() if product.is_visible),
            key=lambda product: product.code,
        )
        return visible[offset : offset + limit]

    def add(self, product: Product) -> Product:
        self.products[product.code] = product
        return product


def test_create_normalizes_input_and_preserves_decimal() -> None:
    service = ProductService(FakeProductRepository())
    product = service.create(code=" SP001 ", name=" Trầu bà ", price=Decimal("150000.25"))
    assert product.code == "SP001"
    assert product.name == "Trầu bà"
    assert service.get("SP001").price == Decimal("150000.25")


def test_duplicate_code_does_not_replace_existing_product() -> None:
    service = ProductService(FakeProductRepository())
    service.create(code="SP001", name="Trầu bà", price=Decimal("100"))
    with pytest.raises(DuplicateProductError):
        service.create(code="SP001", name="Tên khác", price=Decimal("200"))
    assert service.get("SP001").name == "Trầu bà"


@pytest.mark.parametrize("price", ["-1", "NaN", "Infinity", "1.001", "10000000000000000"])
def test_domain_rejects_invalid_price_without_http(price: str) -> None:
    with pytest.raises(InvalidProductError):
        ProductService(FakeProductRepository()).create(
            code="SP001", name="Cây", price=Decimal(price)
        )


def test_unknown_code_raises_not_found() -> None:
    with pytest.raises(ProductNotFoundError):
        ProductService(FakeProductRepository()).get("UNKNOWN")
