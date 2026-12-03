"""Repository SQLAlchemy thực thi cổng dữ liệu của domain."""

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ooad.domain.errors import DuplicateProductError
from ooad.domain.product import Product
from ooad.models.product_model import ProductModel


class SqlAlchemyProductRepository:
    """Chuyển đổi giữa ORM model và domain entity."""

    def __init__(self, session: Session) -> None:
        self.session = session

    @staticmethod
    def _to_entity(model: ProductModel) -> Product:
        return Product(model.code, model.name, model.price, model.is_visible)

    def get(self, code: str) -> Product | None:
        """Đọc theo khóa chính."""
        model = self.session.get(ProductModel, code)
        return self._to_entity(model) if model is not None else None

    def list_visible(self, *, limit: int, offset: int) -> list[Product]:
        """Đọc có phân trang; không đưa sản phẩm ẩn ra danh sách mặc định."""
        query = (
            select(ProductModel)
            .where(ProductModel.is_visible.is_(True))
            .order_by(ProductModel.code)
            .limit(limit)
            .offset(offset)
        )
        return [self._to_entity(model) for model in self.session.scalars(query)]

    def add(self, product: Product) -> Product:
        """Lưu một sản phẩm, đồng thời bảo vệ trường hợp hai request trùng mã."""
        self.session.add(
            ProductModel(
                code=product.code,
                name=product.name,
                price=product.price,
                is_visible=product.is_visible,
            )
        )
        try:
            self.session.commit()
        except IntegrityError as exc:
            self.session.rollback()
            if self.get(product.code) is not None:
                raise DuplicateProductError("Mã sản phẩm đã tồn tại.") from exc
            raise
        return product
