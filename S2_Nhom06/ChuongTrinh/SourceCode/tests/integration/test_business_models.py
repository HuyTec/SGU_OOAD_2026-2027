"""Kiểm tra liên kết dữ liệu và ràng buộc nghiệp vụ của các ORM model."""

from datetime import UTC, date, datetime
from decimal import Decimal

import pytest
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ooad.models import (
    AccountModel,
    CustomerModel,
    EmployeeModel,
    GoodsReceiptModel,
    OrderItemModel,
    OrderModel,
    ProductModel,
    ProductSizeModel,
    ReceiptLineModel,
    StockMovementModel,
)
from ooad.models.enums import AccountRole, AccountStatus, MovementType, OrderStatus

pytestmark = pytest.mark.integration


def employee() -> EmployeeModel:
    return EmployeeModel(
        full_name="Nhân viên mẫu",
        phone="0900000000",
        email="staff@example.test",
        position="Bán hàng",
        hired_on=date(2026, 12, 3),
    )


def test_relationships_and_money_round_trip(session: Session) -> None:
    staff = employee()
    account = AccountModel(employee=staff, username="staff", password_hash="test-hash")
    customer = CustomerModel(full_name="Khách mẫu", phone="0910000000", address="TP.HCM")
    product = ProductModel(
        code="SP01",
        name="Trầu bà",
        price=Decimal("150000.25"),
        sizes=[ProductSizeModel(size="M", quantity=8)],
    )
    session.add(product)
    session.flush()
    order = OrderModel(
        customer=customer,
        creator=staff,
        created_at=datetime.now(UTC),
        total_amount=Decimal("300000.50"),
    )
    order.items.append(
        OrderItemModel(
            product_code=product.code,
            size="M",
            quantity=2,
            unit_price=Decimal("150000.25"),
            line_total=Decimal("300000.50"),
        )
    )
    receipt = GoodsReceiptModel(
        creator=staff,
        created_at=datetime.now(UTC),
        total_amount=Decimal("100000.00"),
        lines=[
            ReceiptLineModel(
                line_number=1,
                product_code="SP01",
                size="M",
                quantity=1,
                unit_price=Decimal("100000.00"),
                line_total=Decimal("100000.00"),
            )
        ],
    )
    movement = StockMovementModel(
        product_code=product.code,
        performed_by=staff,
        performed_at=datetime.now(UTC),
        size="M",
        movement_type=MovementType.ADJUSTMENT,
        quantity_before=9,
        quantity_after=8,
        reason="Cây hư",
    )
    session.add_all([account, order, receipt, movement])
    session.commit()
    session.expire_all()

    assert staff.account is account
    assert account.role == AccountRole.EMPLOYEE
    assert account.status == AccountStatus.ACTIVE
    assert order.status == OrderStatus.PENDING
    assert order.items[0].product_code == product.code
    assert order.items[0].unit_price == Decimal("150000.25")
    assert order.items[0].order is order
    assert receipt.lines[0].unit_price == Decimal("100000.00")
    assert movement.performed_by is staff
    # Lưu đơn chờ thanh toán không tự trừ tồn kho.
    assert product.sizes[0].quantity == 8
    product.sizes[0].quantity = 7
    session.commit()
    session.expire_all()
    assert product.sizes[0].quantity == 7


def test_account_requires_existing_employee(session: Session) -> None:
    session.add(AccountModel(employee_id=999, username="missing", password_hash="test-hash"))
    with pytest.raises(IntegrityError):
        session.commit()
    session.rollback()


def test_employee_cannot_have_two_accounts(session: Session) -> None:
    staff = employee()
    session.add(AccountModel(employee=staff, username="one", password_hash="test-hash"))
    session.commit()
    session.add(AccountModel(employee_id=staff.id, username="two", password_hash="test-hash"))
    with pytest.raises(IntegrityError):
        session.commit()
    session.rollback()


@pytest.mark.parametrize(
    "movement_type, reason",
    [
        (MovementType.RECEIPT, None),
        (MovementType.SALE, None),
        (MovementType.ADJUSTMENT, None),
        (MovementType.ADJUSTMENT, "  "),
    ],
)
def test_stock_movement_requires_source_or_adjustment_reason(
    session: Session,
    movement_type: MovementType,
    reason: str | None,
) -> None:
    session.add(
        ProductModel(
            code="SP01",
            name="Trầu bà",
            price=Decimal("100"),
            sizes=[ProductSizeModel(size="M", quantity=1)],
        )
    )
    session.flush()
    session.add(
        StockMovementModel(
            product_code="SP01",
            performed_by=employee(),
            performed_at=datetime.now(UTC),
            size="M",
            movement_type=movement_type,
            quantity_before=2,
            quantity_after=1,
            reason=reason,
        )
    )
    with pytest.raises(IntegrityError):
        session.commit()
    session.rollback()
