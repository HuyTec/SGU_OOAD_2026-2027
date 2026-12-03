"""Kiểm tra dữ liệu nhập và trả chứng từ ở biên HTTP."""

from datetime import date, datetime
from decimal import Decimal
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StrictBool, StringConstraints, field_validator

from ooad.domain.records import Profile

type Money = Annotated[Decimal, Field(ge=0, max_digits=18, decimal_places=2)]
type Positive = Annotated[int, Field(strict=True, ge=1, le=2**63 - 1)]
type Count = Annotated[int, Field(strict=True, ge=0, le=2**63 - 1)]
type Name = Annotated[str, Field(min_length=1, max_length=150)]
type Size = Annotated[str, Field(min_length=1, max_length=50)]
type Code = Annotated[str, Field(min_length=1, max_length=30)]
type AccountState = Literal["DangHoatDong", "VoHieuHoa"]
type ReceiptState = Literal["ChoXacNhan", "DaXacNhan", "DaHuy"]
type OrderState = Literal["ChoThanhToan", "DaThanhToan", "DaHuy"]
type StockState = Literal["SapHet", "HetHang"]


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class Login(Input):
    model_config = ConfigDict(str_strip_whitespace=False)
    username: Annotated[str, Field(min_length=1, max_length=100)]
    password: Annotated[str, Field(min_length=1)]


class CustomerInput(Input):
    full_name: Name
    phone: Annotated[str, Field(max_length=20)] = ""
    address: Annotated[str, Field(max_length=255)] = ""


class StaffInput(Input):
    full_name: Name
    phone: Annotated[str, Field(min_length=1, max_length=20)]
    email: Annotated[str, Field(min_length=1, max_length=254)]
    position: Annotated[str, Field(min_length=1, max_length=100)]
    hired_on: date

    @field_validator("email")
    @classmethod
    def email_address(cls, value: str) -> str:
        local, sep, domain = value.partition("@")
        if not sep or not local or not domain or "@" in domain or any(c.isspace() for c in value):
            raise ValueError("Email không hợp lệ.")
        return value

    def profile(self) -> Profile:
        return Profile(self.full_name, self.phone, self.email, self.position, self.hired_on)


class NewStaff(StaffInput):
    username: Annotated[str, Field(min_length=1, max_length=100)]
    password: Annotated[str, StringConstraints(min_length=1, strip_whitespace=False)]


class StatusInput(Input):
    status: AccountState


class Visibility(Input):
    visible: StrictBool


class Item(Input):
    product_code: Code
    size: Size
    quantity: Positive


class InboundItem(Item):
    unit_price: Annotated[Money, Field(gt=0)]


class ReceiptInputDTO(Input):
    lines: Annotated[list[InboundItem], Field(min_length=1)]


class OrderInput(Input):
    customer_id: Positive
    lines: Annotated[list[Item], Field(min_length=1)]


class Payment(Input):
    method: Literal["TienMat", "ChuyenKhoan"]
    received: Money
    confirmed: StrictBool


class Adjustment(Input):
    product_code: Code
    size: Size
    actual: Count
    reason: Annotated[str, Field(min_length=1, max_length=500)]


class ReadModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class LineOut(ReadModel):
    line_number: int | None = None
    product_code: str
    size: str
    quantity: int
    unit_price: Decimal
    line_total: Decimal


class DocumentOut(ReadModel):
    id: int
    creator_id: int
    created_at: datetime
    status: str
    total_amount: Decimal
    lines: list[LineOut]
    customer_id: int | None
    confirmed_by_id: int | None
    confirmed_at: datetime | None
    payment_method: str | None
    amount_received: Decimal | None
    paid_by_id: int | None
    paid_at: datetime | None
    cancelled_by_id: int | None
    cancelled_at: datetime | None


class BalanceOut(ReadModel):
    product_code: str
    name: str
    category: str
    unit: str
    size: str
    quantity: int
    threshold: int
    is_visible: bool
    status: str
