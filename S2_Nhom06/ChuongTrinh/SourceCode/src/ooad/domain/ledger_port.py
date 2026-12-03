"""Hợp đồng truy cập dữ liệu Ledger."""

from datetime import datetime
from decimal import Decimal
from typing import Protocol

from ooad.domain.records import (
    Balance,
    Basket,
    Document,
    Line,
    Movement,
)


class Ledger(Protocol):
    def receipt(self, receipt_id: int) -> Document | None: ...
    def order(self, order_id: int) -> Document | None: ...
    def receipts(self, receipt_id: int | None, status: str | None) -> list[Document]: ...
    def orders(
        self,
        order_id: int | None,
        customer_id: int | None,
        status: str | None,
        start: datetime | None,
        end: datetime | None,
    ) -> list[Document]: ...
    def paid(
        self, start: datetime | None, end: datetime | None, customer_id: int | None
    ) -> list[Document]: ...
    def create_receipt(
        self, actor: int, at: datetime, lines: list[Line], total: Decimal
    ) -> Document: ...
    def create_order(self, actor: int, at: datetime, basket: Basket) -> Document: ...
    def finish_receipt(
        self, receipt_id: int, status: str, actor: int, at: datetime
    ) -> Document: ...
    def pay(
        self, order_id: int, actor: int, at: datetime, method: str, received: Decimal
    ) -> Document: ...
    def cancel_order(self, order_id: int, actor: int, at: datetime) -> Document: ...
    def balances(self, keyword: str) -> list[Balance]: ...
    def balance(self, code: str, size: str) -> Balance | None: ...
    def set_quantity(self, code: str, size: str, new: int) -> int: ...
    def movement(
        self,
        balance: Balance,
        new: int,
        actor: int,
        at: datetime,
        kind: str,
        source: int | None,
        reason: str | None,
    ) -> Movement: ...
