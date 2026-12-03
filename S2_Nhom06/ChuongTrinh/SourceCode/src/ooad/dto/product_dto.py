"""Biên giao tiếp quản lý sản phẩm."""

from decimal import Decimal
from typing import Annotated

from pydantic import Field

from ooad.dto.store import Code, Count, Input, Money, Name, ReadModel, Size

type Category = Annotated[str, Field(max_length=100)]
type Unit = Annotated[str, Field(max_length=30)]
type Picture = Annotated[str, Field(max_length=500)]


class ProductImageInput(Input):
    image_data: Annotated[str, Field(max_length=2_796_204)] | None = None


class ProductCreateDTO(ProductImageInput):
    code: Code
    name: Name
    price: Money
    category: Category = ""
    unit: Unit = ""
    description: str = ""
    image_url: Picture = ""
    low_stock_threshold: Count = 5
    sizes: list[Size] = []


class ProductEdit(ProductImageInput):
    name: Name | None = None
    price: Money | None = None
    category: Category | None = None
    unit: Unit | None = None
    description: str | None = None
    image_url: Picture | None = None
    low_stock_threshold: Count | None = None
    sizes: list[Size] | None = None


class ProductResponseDTO(ReadModel):
    code: str
    name: str
    price: Decimal
    category: str
    unit: str
    description: str
    image_url: str
    low_stock_threshold: int
    stock_by_size: dict[str, int]
    is_visible: bool
