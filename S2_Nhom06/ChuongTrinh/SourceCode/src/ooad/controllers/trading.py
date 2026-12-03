"""UC5–UC8, quyền kiểm tra trước khi gọi mỗi thao tác."""

from datetime import date

from fastapi import APIRouter

from ooad.dependencies import Employee, Manager, ReportDep, TradeDep, User
from ooad.domain.records import LineInput, ReceiptInput
from ooad.dto.store import (
    Adjustment,
    BalanceOut,
    DocumentOut,
    OrderInput,
    OrderState,
    Payment,
    ReceiptInputDTO,
    ReceiptState,
    StockState,
)
from ooad.services.reports import Report

router = APIRouter(prefix="/api/v1")


@router.get("/receipts")
def receipts(
    actor: User, service: TradeDep, id: int | None = None, status: ReceiptState | None = None
) -> list[DocumentOut]:
    return [DocumentOut.model_validate(d) for d in service.receipts(id, status)]


@router.get("/receipts/{id}")
def receipt(id: int, actor: User, service: TradeDep) -> DocumentOut:
    return DocumentOut.model_validate(service.receipt(id))


@router.post("/receipts", status_code=201)
def new_receipt(data: ReceiptInputDTO, actor: Manager, service: TradeDep) -> DocumentOut:
    return DocumentOut.model_validate(
        service.create_receipt(
            actor.employee_id, [ReceiptInput(**x.model_dump()) for x in data.lines]
        )
    )


@router.post("/receipts/{id}/confirm")
def confirm_receipt(id: int, actor: Manager, service: TradeDep) -> DocumentOut:
    return DocumentOut.model_validate(service.act_receipt(actor.employee_id, id, True))


@router.post("/receipts/{id}/cancel")
def cancel_receipt(id: int, actor: Manager, service: TradeDep) -> DocumentOut:
    return DocumentOut.model_validate(service.act_receipt(actor.employee_id, id, False))


@router.get("/orders")
def orders(
    actor: User,
    service: TradeDep,
    id: int | None = None,
    customer_id: int | None = None,
    start: date | None = None,
    end: date | None = None,
    status: OrderState | None = None,
) -> list[DocumentOut]:
    return [
        DocumentOut.model_validate(d) for d in service.orders(id, customer_id, status, start, end)
    ]


@router.get("/orders/{id}")
def order(id: int, actor: User, service: TradeDep) -> DocumentOut:
    return DocumentOut.model_validate(service.order(id))


@router.post("/orders", status_code=201)
def new_order(data: OrderInput, actor: Employee, service: TradeDep) -> DocumentOut:
    return DocumentOut.model_validate(
        service.create_order(
            actor.employee_id, data.customer_id, [LineInput(**x.model_dump()) for x in data.lines]
        )
    )


@router.post("/orders/{id}/pay")
def pay(id: int, data: Payment, actor: Employee, service: TradeDep) -> DocumentOut:
    return DocumentOut.model_validate(
        service.pay(actor.employee_id, id, data.method, data.received, data.confirmed)
    )


@router.post("/orders/{id}/cancel")
def cancel_order(id: int, actor: User, service: TradeDep) -> DocumentOut:
    return DocumentOut.model_validate(service.cancel(actor.employee_id, id))


@router.get("/inventory")
def inventory(
    actor: Manager, service: TradeDep, q: str = "", status: StockState | None = None
) -> list[BalanceOut]:
    return [BalanceOut.model_validate(b) for b in service.inventory(q, status)]


@router.get("/inventory/detail")
def balance(product_code: str, size: str, actor: Manager, service: TradeDep) -> BalanceOut:
    return BalanceOut.model_validate(service.balance(product_code, size))


@router.post("/inventory/adjust")
def adjust(data: Adjustment, actor: Manager, service: TradeDep) -> BalanceOut:
    return BalanceOut.model_validate(
        service.adjust(actor.employee_id, data.product_code, data.size, data.actual, data.reason)
    )


@router.get("/reports/revenue")
def revenue(
    actor: Manager, reports: ReportDep, start: date | None = None, end: date | None = None
) -> Report:
    return reports.revenue(start, end)


@router.get("/reports/sales")
def sales(
    actor: Manager,
    reports: ReportDep,
    start: date | None = None,
    end: date | None = None,
    descending: bool = True,
) -> Report:
    return reports.sales(start, end, descending)


@router.get("/reports/inventory")
def stock_report(actor: Manager, reports: ReportDep) -> Report:
    return reports.inventory()


@router.get("/reports/customers")
def top_customers(
    actor: Manager, reports: ReportDep, start: date | None = None, end: date | None = None
) -> Report:
    return reports.top_customers(start, end)
