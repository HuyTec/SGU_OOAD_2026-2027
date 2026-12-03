"""UC5–UC7. Các thao tác ghi chạy dưới cùng giao dịch đã khóa quyền ghi."""

from dataclasses import replace
from datetime import date
from decimal import Decimal

from ooad.domain.errors import Conflict, InvalidData, NotFound
from ooad.domain.ledger_port import Ledger
from ooad.domain.people_port import People
from ooad.domain.product_repository import ProductRepository
from ooad.domain.records import (
    Balance,
    Basket,
    Document,
    Line,
    LineInput,
    ReceiptInput,
    clock,
    date_bounds,
    money,
    whole,
)


class TradingService:
    def __init__(self, ledger: Ledger, people: People, products: ProductRepository) -> None:
        self.ledger = ledger
        self.people = people
        self.products = products

    def balance(self, code: str, size: str) -> Balance:
        row = self.ledger.balance(code, size)
        if row is None:
            raise NotFound("Không tìm thấy sản phẩm và kích cỡ.")
        return row

    def inventory(self, keyword: str = "", status: str | None = None) -> list[Balance]:
        rows = self.ledger.balances(keyword)
        return [b for b in rows if not status or b.status == status]

    def adjust(self, actor: int, code: str, size: str, actual: int, reason: str) -> Balance:
        balance = self.balance(code, size)
        whole(actual, 0)
        if actual == balance.quantity:
            raise Conflict("Số lượng thực tế bằng số lượng tồn hiện tại.")
        if not reason.strip() or len(reason.strip()) > 500:
            raise InvalidData("Vui lòng nhập lý do điều chỉnh hợp lệ.")
        self.ledger.set_quantity(code, size, actual)
        self.ledger.movement(balance, actual, actor, clock(), "DIEU_CHINH", None, reason.strip())
        return self.balance(code, size)

    def receipt(self, receipt_id: int) -> Document:
        r = self.ledger.receipt(receipt_id)
        if r is None:
            raise NotFound("Không tìm thấy phiếu nhập.")
        return r

    def receipts(self, receipt_id: int | None, status: str | None) -> list[Document]:
        return self.ledger.receipts(receipt_id, status)

    def create_receipt(self, actor: int, items: list[ReceiptInput]) -> Document:
        if not items:
            raise InvalidData("Phiếu nhập cần ít nhất một dòng hàng.")
        lines = []
        for item in items:
            if not self.products.has_size(item.product_code, item.size):
                raise NotFound("Không tìm thấy sản phẩm và kích cỡ.")
            whole(item.quantity)
            if money(item.unit_price) <= 0:
                raise InvalidData("Đơn giá nhập phải lớn hơn 0.")
            lines.append(Line(item.product_code, item.size, item.quantity, item.unit_price))
        total = money(sum((line.line_total for line in lines), Decimal(0)))
        return self.ledger.create_receipt(actor, clock(), lines, total)

    def act_receipt(self, actor: int, receipt_id: int, confirm: bool) -> Document:
        row = self.receipt(receipt_id)
        at = clock()
        if row.status != "ChoXacNhan":
            raise Conflict("Phiếu không ở trạng thái Chờ xác nhận.")
        if not confirm:
            return self.ledger.finish_receipt(receipt_id, "DaHuy", actor, at)
        if not row.lines:
            raise InvalidData("Phiếu chưa có dòng hàng hợp lệ.")
        current: dict[tuple[str, str], Balance] = {}
        changes: list[tuple[Balance, int]] = []
        for line in row.lines:
            if money(line.unit_price) <= 0:
                raise InvalidData("Đơn giá nhập không hợp lệ.")
            key = line.product_code, line.size
            previous = current.get(key) or self.balance(*key)
            updated = previous.after_receipt(line.quantity)
            current[key] = replace(previous, quantity=updated)
            changes.append((previous, updated))
        for balance in current.values():
            self.ledger.set_quantity(balance.product_code, balance.size, balance.quantity)
        for previous, updated in changes:
            self.ledger.movement(previous, updated, actor, at, "NHAP", row.id, None)
        return self.ledger.finish_receipt(row.id, "DaXacNhan", actor, at)

    def order(self, order_id: int) -> Document:
        row = self.ledger.order(order_id)
        if not row:
            raise NotFound("Không tìm thấy đơn hàng.")
        return row

    def orders(
        self,
        order_id: int | None,
        customer_id: int | None,
        status: str | None,
        start: date | None,
        end: date | None,
    ) -> list[Document]:
        return self.ledger.orders(order_id, customer_id, status, *date_bounds(start, end))

    def history(self, customer_id: int) -> list[Document]:
        if not self.people.customer(customer_id):
            raise NotFound("Không tìm thấy khách hàng.")
        return self.ledger.paid(None, None, customer_id)

    def create_order(self, actor: int, customer_id: int, items: list[LineInput]) -> Document:
        if not self.people.customer(customer_id):
            raise NotFound("Không tìm thấy khách hàng đã chọn.")
        if not items:
            raise InvalidData("Đơn hàng cần ít nhất một dòng.")
        basket = Basket(customer_id)
        for item in items:
            whole(item.quantity)
            p = self.products.get_by_size(item.product_code, item.size)
            if not p or not p.is_visible:
                raise InvalidData("Sản phẩm đang ẩn hoặc kích cỡ không tồn tại.")
            basket.add(Line(item.product_code, item.size, item.quantity, p.price))
        return self.ledger.create_order(actor, clock(), basket)

    def pay(
        self, actor: int, order_id: int, method: str, received: Decimal, confirmed: bool
    ) -> Document:
        row = self.order(order_id)
        if row.status != "ChoThanhToan" or not row.lines:
            raise Conflict("Đơn chưa có dòng hàng hoặc không còn Chờ thanh toán.")
        if method not in {"TienMat", "ChuyenKhoan"} or money(received) < row.total_amount:
            raise InvalidData("Phương thức không hợp lệ hoặc số tiền nhận chưa đủ.")
        if not confirmed:
            raise InvalidData("Vui lòng xác nhận đã nhận tiền.")
        changes: list[tuple[Balance, int]] = []
        shortages: list[str] = []
        for line in row.lines:
            b = self.balance(line.product_code, line.size)
            try:
                remaining = b.after_sale(line.quantity)
            except Conflict:
                shortages.append(
                    f"{b.product_code} / {b.size} (cần {line.quantity}, còn {b.quantity})"
                )
            else:
                changes.append((b, remaining))
        if shortages:
            raise Conflict("Không đủ tồn kho. " + ", ".join(shortages) + ".")
        at = clock()
        for b, new in changes:
            self.ledger.set_quantity(b.product_code, b.size, new)
        for b, new in changes:
            self.ledger.movement(b, new, actor, at, "BAN", row.id, None)
        return self.ledger.pay(row.id, actor, at, method, received)

    def cancel(self, actor: int, order_id: int) -> Document:
        row = self.order(order_id)
        if row.status != "ChoThanhToan":
            raise Conflict("Chỉ hủy được đơn Chờ thanh toán.")
        return self.ledger.cancel_order(row.id, actor, clock())
