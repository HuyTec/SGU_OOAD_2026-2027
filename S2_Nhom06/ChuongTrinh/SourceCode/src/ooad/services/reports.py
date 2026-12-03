"""UC8, tổng hợp giá đã lưu và số dư hiện tại."""

from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from ooad.domain.ledger_port import Ledger
from ooad.domain.people_port import People
from ooad.domain.product_repository import ProductRepository
from ooad.domain.records import business_day, date_bounds

type Cell = str | int | Decimal


@dataclass
class Report:
    summary: dict[str, Cell]
    rows: list[dict[str, Cell]]


class ReportService:
    def __init__(self, ledger: Ledger, people: People, products: ProductRepository) -> None:
        self.ledger = ledger
        self.people = people
        self.products = products

    def revenue(self, start: date | None, end: date | None) -> Report:
        docs = self.ledger.paid(*date_bounds(start, end, required=True), None)
        values: dict[str, Decimal] = defaultdict(Decimal)
        counts: Counter[str] = Counter()
        for doc in docs:
            assert doc.paid_at is not None
            day = business_day(doc.paid_at).isoformat()
            counts[day] += 1
            values[day] += sum((x.line_total for x in doc.lines), Decimal(0))
        return Report(
            {"revenue": sum(values.values(), Decimal(0)), "orders": len(docs)},
            [{"day": k, "orders": counts[k], "revenue": v} for k, v in sorted(values.items())],
        )

    def sales(self, start: date | None, end: date | None, descending: bool = True) -> Report:
        docs = self.ledger.paid(*date_bounds(start, end, required=True), None)
        qty: Counter[tuple[str, str]] = Counter()
        totals: dict[tuple[str, str], Decimal] = defaultdict(Decimal)
        for doc in docs:
            for x in doc.lines:
                key = x.product_code, x.size
                qty[key] += x.quantity
                totals[key] += x.line_total
        names = {p.code: p.name for p in self.products.search("", "", "", None, None, 0)}
        keys = sorted(qty, key=lambda k: ((-qty[k] if descending else qty[k]), k))
        return Report(
            {"quantity": sum(qty.values())},
            [
                {
                    "code": k[0],
                    "name": names[k[0]],
                    "size": k[1],
                    "quantity": qty[k],
                    "amount": totals[k],
                }
                for k in keys
            ],
        )

    def inventory(self) -> Report:
        rows = self.ledger.balances("")
        counts = Counter(b.status for b in rows)
        return Report(
            {
                "ConHang": counts["ConHang"],
                "SapHet": counts["SapHet"],
                "HetHang": counts["HetHang"],
                "quantity": sum(b.quantity for b in rows),
            },
            [
                {
                    "code": b.product_code,
                    "name": b.name,
                    "size": b.size,
                    "quantity": b.quantity,
                    "status": b.status,
                }
                for b in rows
                if b.status != "ConHang"
            ],
        )

    def top_customers(self, start: date | None, end: date | None) -> Report:
        docs = self.ledger.paid(*date_bounds(start, end, required=True), None)
        totals: dict[int, Decimal] = defaultdict(Decimal)
        counts: Counter[int] = Counter()
        for doc in docs:
            assert doc.customer_id is not None
            counts[doc.customer_id] += 1
            totals[doc.customer_id] += sum((x.line_total for x in doc.lines), Decimal(0))
        customers = self.people.customers_by_ids(set(totals))
        ids = sorted(totals, key=lambda id: (-totals[id], id))
        return Report(
            {},
            [
                {
                    "rank": i,
                    "id": k,
                    "name": customers[k].full_name,
                    "phone": customers[k].phone,
                    "orders": counts[k],
                    "amount": totals[k],
                }
                for i, k in enumerate(ids, 1)
            ],
        )
