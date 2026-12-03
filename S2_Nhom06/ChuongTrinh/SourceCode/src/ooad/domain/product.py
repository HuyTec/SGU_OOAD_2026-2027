"""Thông tin sản phẩm và tồn đọc theo kích cỡ."""

from dataclasses import dataclass, field
from decimal import Decimal

from ooad.domain.errors import InvalidData, InvalidProductError
from ooad.domain.records import money, whole


@dataclass(frozen=True)
class Product:
    code: str
    name: str
    price: Decimal
    is_visible: bool = True
    category: str = ""
    unit: str = ""
    description: str = ""
    image_url: str = ""
    low_stock_threshold: int = 5
    stock_by_size: dict[str, int] = field(default_factory=dict)

    def __post_init__(self) -> None:
        code, name = self.code.strip(), self.name.strip()
        if not code or len(code) > 30 or not name or len(name) > 150:
            raise InvalidProductError("Mã hoặc tên sản phẩm không hợp lệ.")
        if len(self.category) > 100 or len(self.unit) > 30 or len(self.image_url) > 500:
            raise InvalidProductError("Thông tin sản phẩm vượt độ dài cho phép.")
        if any(not size.strip() or len(size) > 50 for size in self.stock_by_size):
            raise InvalidProductError("Kích cỡ không hợp lệ.")
        try:
            price = money(self.price)
            whole(self.low_stock_threshold, 0)
            for qty in self.stock_by_size.values():
                whole(qty, 0)
        except InvalidData as err:
            raise InvalidProductError(str(err)) from err
        object.__setattr__(self, "code", code)
        object.__setattr__(self, "name", name)
        object.__setattr__(self, "price", price)
