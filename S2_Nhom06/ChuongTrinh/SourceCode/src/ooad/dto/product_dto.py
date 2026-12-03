"""Kiểm tra dữ liệu tại biên HTTP bằng Pydantic."""

from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class ProductCreateDTO(BaseModel):
    """Dữ liệu tạo sản phẩm mẫu; không cho client truyền trường nội bộ."""

    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    code: str = Field(min_length=1, max_length=64, pattern=r"^[A-Za-z0-9_-]+$")
    name: str = Field(min_length=1, max_length=200)
    price: Decimal = Field(ge=0, max_digits=14, decimal_places=2)


class ProductResponseDTO(BaseModel):
    """Kết quả công khai của API sản phẩm."""

    model_config = ConfigDict(from_attributes=True)

    code: str
    name: str
    price: Decimal
    is_visible: bool
