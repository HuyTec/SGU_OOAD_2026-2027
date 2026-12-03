"""Dữ liệu nghiệp vụ dùng chung cho kho, nhập hàng và bán hàng."""

from dataclasses import dataclass, field
from datetime import UTC, date, datetime, time, timedelta, timezone
from decimal import Decimal

from ooad.domain.errors import Conflict, InvalidData

LOCAL = timezone(timedelta(hours=7))
CENT = Decimal("0.01")


def clock() -> datetime:
    return datetime.now(UTC).replace(tzinfo=None)


def business_day(value: datetime) -> date:
    return value.replace(tzinfo=UTC).astimezone(LOCAL).date()


def date_bounds(
    start: date | None, end: date | None, *, required: bool = False
) -> tuple[datetime | None, datetime | None]:
    if required and (start is None or end is None):
        raise InvalidData("Vui lòng chọn đủ khoảng ngày.")
    if start and end and start > end:
        raise InvalidData("Ngày bắt đầu phải trước hoặc bằng ngày kết thúc.")

    def boundary(value: date) -> datetime:
        return datetime.combine(value, time.min, LOCAL).astimezone(UTC).replace(tzinfo=None)

    return boundary(start) if start and start > date.min else None, boundary(end) + timedelta(
        days=1
    ) if end and end < date.max else None


def money(value: Decimal) -> Decimal:
    if not value.is_finite() or not 0 <= value < 10**16 or value != value.quantize(CENT):
        raise InvalidData(
            "Giá trị tiền phải không âm, tối đa 16 chữ số nguyên và 2 chữ số thập phân."
        )
    return value.quantize(CENT)


def whole(value: int, minimum: int = 1) -> int:
    if type(value) is not int or not minimum <= value <= 2**63 - 1:
        raise InvalidData(f"Số lượng phải là số nguyên từ {minimum} trở lên trong phạm vi lưu trữ.")
    return value


@dataclass(frozen=True)
class Actor:
    account_id: int
    employee_id: int
    full_name: str
    role: str
    status: str


@dataclass(frozen=True)
class Account:
    actor: Actor
    password_hash: str = field(repr=False)


@dataclass(frozen=True)
class Profile:
    full_name: str
    phone: str
    email: str
    position: str
    hired_on: date


@dataclass(frozen=True)
class Staff:
    id: int
    profile: Profile
    username: str
    status: str


@dataclass(frozen=True)
class Customer:
    full_name: str
    phone: str
    address: str
    id: int = 0


@dataclass(frozen=True)
class LineInput:
    product_code: str
    size: str
    quantity: int


@dataclass(frozen=True)
class ReceiptInput(LineInput):
    unit_price: Decimal


@dataclass(frozen=True)
class Line(ReceiptInput):
    line_number: int | None = None

    @property
    def line_total(self) -> Decimal:
        return money(self.unit_price * self.quantity)


@dataclass
class Basket:
    customer_id: int
    lines: dict[tuple[str, str], Line] = field(default_factory=dict)

    def add(self, line: Line) -> Line:
        key = (line.product_code, line.size)
        previous = self.lines.get(key)
        quantity = whole(line.quantity + (previous.quantity if previous else 0))
        updated = Line(*key, quantity, line.unit_price)
        self.lines[key] = updated
        return updated

    def total(self) -> Decimal:
        return money(sum((line.line_total for line in self.lines.values()), Decimal(0)))


@dataclass(frozen=True)
class Document:
    id: int
    creator_id: int
    created_at: datetime
    status: str
    total_amount: Decimal
    lines: tuple[Line, ...]
    customer_id: int | None = None
    confirmed_by_id: int | None = None
    confirmed_at: datetime | None = None
    payment_method: str | None = None
    amount_received: Decimal | None = None
    paid_by_id: int | None = None
    paid_at: datetime | None = None
    cancelled_by_id: int | None = None
    cancelled_at: datetime | None = None


@dataclass(frozen=True)
class Balance:
    product_code: str
    name: str
    category: str
    unit: str
    size: str
    quantity: int
    threshold: int
    is_visible: bool

    def enough(self, quantity: int) -> bool:
        return self.quantity >= whole(quantity)

    def after_receipt(self, quantity: int) -> int:
        return whole(self.quantity + whole(quantity), 0)

    def after_sale(self, quantity: int) -> int:
        if not self.enough(quantity):
            raise Conflict(f"Không đủ tồn kho cho {self.product_code} / {self.size}.")
        return self.quantity - quantity

    @property
    def status(self) -> str:
        if self.quantity == 0:
            return "HetHang"
        return "SapHet" if self.quantity <= self.threshold else "ConHang"


@dataclass(frozen=True)
class Movement:
    id: int
    product_code: str
    size: str
    kind: str
    before: int
    after: int
    reason: str | None
    actor: int
    at: datetime
    receipt_id: int | None
    order_id: int | None
