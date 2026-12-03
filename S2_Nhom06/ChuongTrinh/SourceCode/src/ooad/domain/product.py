"""Entity sản phẩm mẫu, chưa triển khai đầy đủ UC2."""

from dataclasses import dataclass
from decimal import Decimal
from re import fullmatch

from ooad.domain.errors import InvalidProductError


@dataclass(frozen=True, slots=True)
class Product:
    """Sản phẩm với giá tiền chính xác, không dùng số thực float."""

    code: str
    name: str
    price: Decimal
    is_visible: bool = True

    def __post_init__(self) -> None:
        """Bảo vệ invariant khi entity được tạo từ HTTP hoặc một nguồn khác."""
        code, name = self.code.strip(), self.name.strip()
        if not fullmatch(r"[A-Za-z0-9_-]{1,64}", code) or not name or len(name) > 200:
            raise InvalidProductError("Mã hoặc tên sản phẩm không hợp lệ.")
        if (
            not self.price.is_finite()
            or not Decimal("0") <= self.price < Decimal("1000000000000")
            or self.price % Decimal("0.01") != 0
        ):
            raise InvalidProductError("Giá phải không âm và có tối đa hai chữ số thập phân.")
        object.__setattr__(self, "code", code)
        object.__setattr__(self, "name", name)
