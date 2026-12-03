"""Danh mục, kích cỡ và các tham chiếu phải giữ khi sửa sản phẩm."""

from sqlalchemy import exists, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ooad.domain.errors import Conflict, DuplicateProductError, ProductNotFoundError
from ooad.domain.product import Product
from ooad.models import (
    OrderItemModel,
    ProductModel,
    ProductSizeModel,
    ReceiptLineModel,
    StockMovementModel,
)


class SqlAlchemyProductRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    @staticmethod
    def _to_entity(m: ProductModel) -> Product:
        return Product(
            m.code,
            m.name,
            m.price,
            m.is_visible,
            m.category,
            m.unit,
            m.description,
            m.image_url,
            m.low_stock_threshold,
            {s.size: s.quantity for s in m.sizes},
        )

    def code_exists(self, code: str) -> bool:
        return (
            self.session.scalar(select(ProductModel.code).where(ProductModel.code == code))
            is not None
        )

    def has_size(self, code: str, size: str) -> bool:
        return self.session.get(ProductSizeModel, (code, size)) is not None

    def get_by_size(self, code: str, size: str) -> Product | None:
        product = self.get(code)
        return product if product is not None and size in product.stock_by_size else None

    def get(self, code: str) -> Product | None:
        m = self.session.get(ProductModel, code)
        return self._to_entity(m) if m else None

    def search(
        self,
        code: str,
        name: str,
        category: str,
        visible: bool | None,
        limit: int | None,
        offset: int,
    ) -> list[Product]:
        query = select(ProductModel)
        if code:
            query = query.where(
                func.casefold(ProductModel.code).contains(code.casefold(), autoescape=True)
            )
        if name:
            query = query.where(
                func.casefold(ProductModel.name).contains(name.casefold(), autoescape=True)
            )
        if category:
            query = query.where(func.casefold(ProductModel.category) == category.casefold())
        if visible is not None:
            query = query.where(ProductModel.is_visible == visible)
        return [
            self._to_entity(m)
            for m in self.session.scalars(
                query.order_by(ProductModel.code).limit(limit).offset(offset)
            )
        ]

    def list_visible(self, *, limit: int, offset: int) -> list[Product]:
        return self.search("", "", "", True, limit, offset)

    def add(self, product: Product) -> Product:
        row = ProductModel(
            code=product.code,
            name=product.name,
            price=product.price,
            is_visible=product.is_visible,
            category=product.category,
            unit=product.unit,
            description=product.description,
            image_url=product.image_url,
            low_stock_threshold=product.low_stock_threshold,
        )
        row.sizes = [
            ProductSizeModel(size=size, quantity=qty) for size, qty in product.stock_by_size.items()
        ]
        try:
            with self.session.begin_nested():
                self.session.add(row)
                self.session.flush()
        except IntegrityError as exc:
            if self.code_exists(product.code):
                raise DuplicateProductError("Mã sản phẩm đã tồn tại.") from exc
            raise
        return self._to_entity(row)

    def set_visibility(self, code: str, visible: bool) -> bool:
        row = self.session.get(ProductModel, code)
        if row is None:
            return False
        row.is_visible = visible
        self.session.flush()
        return row.is_visible == visible

    def save(self, product: Product, sizes: list[str] | None) -> Product:
        row = self.session.get(ProductModel, product.code)
        if row is None:
            raise ProductNotFoundError("Không tìm thấy sản phẩm.")
        if sizes is not None:
            removed = [s for s in row.sizes if s.size not in sizes]
            for size in removed:
                used = any(
                    self.session.scalar(
                        select(
                            exists().where(
                                model.product_code == product.code, model.size == size.size
                            )
                        )
                    )
                    for model in (ReceiptLineModel, OrderItemModel, StockMovementModel)
                )
                if size.quantity or used:
                    raise Conflict("Kích cỡ còn tồn hoặc đã phát sinh chứng từ, lịch sử kho.")
            current = {s.size for s in row.sizes}
            for size in removed:
                row.sizes.remove(size)
            for name in sizes:
                if name not in current:
                    row.sizes.append(ProductSizeModel(size=name, quantity=0))
        row.name = product.name
        row.category = product.category
        row.unit = product.unit
        row.price = product.price
        row.description = product.description
        row.image_url = product.image_url
        row.low_stock_threshold = product.low_stock_threshold
        row.is_visible = product.is_visible
        self.session.flush()
        return self._to_entity(row)
