"""Chứng từ, số dư và lịch sử kho trong session của một yêu cầu."""

from collections import defaultdict
from datetime import datetime
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session, raiseload

from ooad.domain.errors import NotFound
from ooad.domain.records import Balance, Basket, Document, Line, Movement
from ooad.models import (
    GoodsReceiptModel,
    OrderItemModel,
    OrderModel,
    ProductModel,
    ProductSizeModel,
    ReceiptLineModel,
    StockMovementModel,
)
from ooad.models.enums import MovementType, OrderStatus, PaymentMethod, ReceiptStatus


def receipt_record(row: GoodsReceiptModel) -> Document:
    return Document(
        row.id,
        row.creator_id,
        row.created_at,
        row.status.value,
        row.total_amount,
        tuple(
            Line(x.product_code, x.size, x.quantity, x.unit_price, x.line_number) for x in row.lines
        ),
        confirmed_by_id=row.confirmed_by_id,
        confirmed_at=row.confirmed_at,
    )


def order_record(row: OrderModel, lines: tuple[Line, ...] | None = None) -> Document:
    return Document(
        row.id,
        row.creator_id,
        row.created_at,
        row.status.value,
        row.total_amount,
        lines
        if lines is not None
        else tuple(Line(x.product_code, x.size, x.quantity, x.unit_price) for x in row.items),
        customer_id=row.customer_id,
        payment_method=row.payment_method.value if row.payment_method else None,
        amount_received=row.amount_received,
        paid_by_id=row.paid_by_id,
        paid_at=row.paid_at,
        cancelled_by_id=row.cancelled_by_id,
        cancelled_at=row.cancelled_at,
    )


def balance_record(s: ProductSizeModel, p: ProductModel) -> Balance:
    return Balance(
        p.code, p.name, p.category, p.unit, s.size, s.quantity, p.low_stock_threshold, p.is_visible
    )


class LedgerRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def receipt(self, receipt_id: int) -> Document | None:
        row = self.session.get(GoodsReceiptModel, receipt_id)
        return receipt_record(row) if row else None

    def order(self, order_id: int) -> Document | None:
        row = self.session.get(OrderModel, order_id)
        return order_record(row) if row else None

    def receipts(self, receipt_id: int | None, status: str | None) -> list[Document]:
        q = select(GoodsReceiptModel).order_by(
            GoodsReceiptModel.created_at.desc(), GoodsReceiptModel.id.desc()
        )
        if receipt_id is not None:
            q = q.where(GoodsReceiptModel.id == receipt_id)
        if status:
            q = q.where(GoodsReceiptModel.status == ReceiptStatus(status))
        return [receipt_record(r) for r in self.session.scalars(q)]

    def orders(
        self,
        order_id: int | None,
        customer_id: int | None,
        status: str | None,
        start: datetime | None,
        end: datetime | None,
    ) -> list[Document]:
        q = select(OrderModel).order_by(OrderModel.created_at.desc(), OrderModel.id.desc())
        if order_id is not None:
            q = q.where(OrderModel.id == order_id)
        if customer_id is not None:
            q = q.where(OrderModel.customer_id == customer_id)
        if status:
            q = q.where(OrderModel.status == OrderStatus(status))
        if start:
            q = q.where(OrderModel.created_at >= start)
        if end:
            q = q.where(OrderModel.created_at < end)
        return [order_record(r) for r in self.session.scalars(q)]

    def paid(
        self, start: datetime | None, end: datetime | None, customer_id: int | None
    ) -> list[Document]:
        q = (
            select(OrderModel)
            .where(OrderModel.status == OrderStatus.PAID, OrderModel.paid_at.is_not(None))
            .order_by(OrderModel.paid_at.desc(), OrderModel.id.desc())
        )
        if start:
            q = q.where(OrderModel.paid_at >= start)
        if end:
            q = q.where(OrderModel.paid_at < end)
        if customer_id is not None:
            q = q.where(OrderModel.customer_id == customer_id)
        rows = list(self.session.scalars(q.options(raiseload(OrderModel.items))))
        lines = self.lines_for_orders([row.id for row in rows])
        return [order_record(row, tuple(lines.get(row.id, ()))) for row in rows]

    def lines_for_orders(self, ids: list[int]) -> dict[int, list[Line]]:
        result: dict[int, list[Line]] = defaultdict(list)
        # Chia nhóm để tôn trọng giới hạn số tham số của SQLite.
        for start in range(0, len(ids), 500):
            q = (
                select(OrderItemModel)
                .where(OrderItemModel.order_id.in_(ids[start : start + 500]))
                .order_by(OrderItemModel.order_id, OrderItemModel.product_code, OrderItemModel.size)
            )
            for item in self.session.scalars(q):
                result[item.order_id].append(
                    Line(item.product_code, item.size, item.quantity, item.unit_price)
                )
        return result

    def create_receipt(
        self, actor: int, at: datetime, lines: list[Line], total: Decimal
    ) -> Document:
        r = GoodsReceiptModel(
            creator_id=actor, created_at=at, total_amount=total, status=ReceiptStatus.PENDING
        )
        r.lines = [
            ReceiptLineModel(
                line_number=i,
                product_code=x.product_code,
                size=x.size,
                quantity=x.quantity,
                unit_price=x.unit_price,
                line_total=x.line_total,
            )
            for i, x in enumerate(lines, 1)
        ]
        self.session.add(r)
        self.session.flush()
        return receipt_record(r)

    def create_order(self, actor: int, at: datetime, basket: Basket) -> Document:
        row = OrderModel(
            customer_id=basket.customer_id,
            creator_id=actor,
            created_at=at,
            total_amount=basket.total(),
            status=OrderStatus.PENDING,
        )
        row.items = [
            OrderItemModel(
                product_code=x.product_code,
                size=x.size,
                quantity=x.quantity,
                unit_price=x.unit_price,
                line_total=x.line_total,
            )
            for x in basket.lines.values()
        ]
        self.session.add(row)
        self.session.flush()
        return order_record(row)

    def finish_receipt(self, receipt_id: int, status: str, actor: int, at: datetime) -> Document:
        r = self.session.get_one(GoodsReceiptModel, receipt_id)
        r.status = ReceiptStatus(status)
        if r.status == ReceiptStatus.CONFIRMED:
            r.confirmed_by_id = actor
            r.confirmed_at = at
        self.session.flush()
        return receipt_record(r)

    def pay(
        self, order_id: int, actor: int, at: datetime, method: str, received: Decimal
    ) -> Document:
        r = self.session.get_one(OrderModel, order_id)
        r.status = OrderStatus.PAID
        r.payment_method = PaymentMethod(method)
        r.amount_received = received
        r.paid_by_id = actor
        r.paid_at = at
        self.session.flush()
        return order_record(r)

    def cancel_order(self, order_id: int, actor: int, at: datetime) -> Document:
        r = self.session.get_one(OrderModel, order_id)
        r.status = OrderStatus.CANCELLED
        r.cancelled_by_id = actor
        r.cancelled_at = at
        self.session.flush()
        return order_record(r)

    def balance(self, code: str, size: str) -> Balance | None:
        row = self.session.get(ProductSizeModel, (code, size))
        return balance_record(row, row.product) if row else None

    def balances(self, keyword: str) -> list[Balance]:
        q = (
            select(ProductSizeModel, ProductModel)
            .join(ProductModel, ProductSizeModel.product_code == ProductModel.code)
            .order_by(ProductModel.code, ProductSizeModel.size)
        )
        key = keyword.strip().casefold()
        return [
            balance_record(s, p)
            for s, p in self.session.execute(q)
            if not key or key in p.code.casefold() or key in p.name.casefold()
        ]

    def set_quantity(self, code: str, size: str, new: int) -> int:
        row = self.session.get(ProductSizeModel, (code, size))
        if not row:
            raise NotFound("Không tìm thấy sản phẩm và kích cỡ.")
        row.quantity = new
        return row.quantity

    def movement(
        self,
        balance: Balance,
        new: int,
        actor: int,
        at: datetime,
        kind: str,
        source: int | None,
        reason: str | None,
    ) -> Movement:
        row = StockMovementModel(
            product_code=balance.product_code,
            size=balance.size,
            movement_type=MovementType(kind),
            quantity_before=balance.quantity,
            quantity_after=new,
            performed_by_id=actor,
            performed_at=at,
            reason=reason,
            receipt_id=source if kind == "NHAP" else None,
            order_id=source if kind == "BAN" else None,
        )
        self.session.add(row)
        self.session.flush()
        return Movement(
            row.id,
            row.product_code,
            row.size,
            row.movement_type.value,
            row.quantity_before,
            row.quantity_after,
            row.reason,
            row.performed_by_id,
            row.performed_at,
            row.receipt_id,
            row.order_id,
        )
