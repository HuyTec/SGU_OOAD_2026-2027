"""Composition root: ghép session, repository và service cho mỗi request."""

from collections.abc import Iterator
from typing import Annotated, cast

from fastapi import Depends, Request
from sqlalchemy.orm import Session, sessionmaker

from ooad.repositories.sqlalchemy_product_repository import SqlAlchemyProductRepository
from ooad.services.product_service import ProductService


def get_session(request: Request) -> Iterator[Session]:
    """Mở session riêng cho request và luôn đóng sau khi hoàn tất."""
    factory = cast(sessionmaker[Session], request.app.state.session_factory)
    with factory() as session:
        yield session


def get_product_service(session: Annotated[Session, Depends(get_session)]) -> ProductService:
    """Inject repository cụ thể; Service chỉ biết hợp đồng domain."""
    return ProductService(SqlAlchemyProductRepository(session))


ProductServiceDep = Annotated[ProductService, Depends(get_product_service)]
