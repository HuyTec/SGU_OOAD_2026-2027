"""Kiểu vật lý theo RDM và biểu diễn chính xác trên SQLite."""

from decimal import Decimal
from enum import StrEnum

from sqlalchemy import DECIMAL, BigInteger, Enum, Integer
from sqlalchemy.engine import Dialect
from sqlalchemy.ext.compiler import compiles
from sqlalchemy.types import TypeDecorator, TypeEngine

Identifier = BigInteger().with_variant(Integer(), "sqlite")


def enum_column[E: StrEnum](kind: type[E]) -> Enum:
    return Enum(
        kind,
        values_callable=lambda cls: [item.value for item in cls],
        length=20,
        create_constraint=True,
        native_enum=False,
        validate_strings=True,
    )


class ExactMoney(TypeDecorator[Decimal]):
    """Lưu phần trăm đơn vị bằng INTEGER bên trong cột DECIMAL của SQLite."""

    impl = BigInteger
    cache_ok = True

    def load_dialect_impl(self, dialect: Dialect) -> TypeEngine[int] | TypeEngine[Decimal]:
        if dialect.name == "sqlite":
            return dialect.type_descriptor(BigInteger())
        return dialect.type_descriptor(DECIMAL(18, 2))

    def process_bind_param(self, value: Decimal | None, dialect: Dialect) -> int | Decimal | None:
        if value is None:
            return None
        amount = Decimal(value)
        if (
            not amount.is_finite()
            or not 0 <= amount < 10**16
            or amount != amount.quantize(Decimal(".01"))
        ):
            raise ValueError("Giá trị tiền vượt DECIMAL(18,2).")
        return int(amount * 100) if dialect.name == "sqlite" else amount

    def process_result_value(self, value: int | Decimal | None, dialect: Dialect) -> Decimal | None:
        if value is None:
            return None
        return Decimal(value).scaleb(-2) if dialect.name == "sqlite" else Decimal(value)


@compiles(ExactMoney, "sqlite")
def sqlite_money_ddl(element: ExactMoney, compiler: object, **kw: object) -> str:
    return "DECIMAL(18, 2)"
