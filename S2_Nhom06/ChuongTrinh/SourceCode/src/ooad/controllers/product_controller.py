"""Các endpoint sản phẩm mẫu để kiểm chứng kiến trúc."""

from typing import Annotated

from fastapi import APIRouter, Query, Response, status

from ooad.dependencies import ProductServiceDep
from ooad.dto.product_dto import ProductCreateDTO, ProductResponseDTO

router = APIRouter(prefix="/api/v1/products", tags=["products"])


@router.get("")
def list_products(
    service: ProductServiceDep,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> list[ProductResponseDTO]:
    """Lấy sản phẩm đang hiển thị, có giới hạn mỗi trang."""
    return [
        ProductResponseDTO.model_validate(product)
        for product in service.list_visible(limit=limit, offset=offset)
    ]


@router.post("", status_code=status.HTTP_201_CREATED)
def create_product(
    data: ProductCreateDTO, response: Response, service: ProductServiceDep
) -> ProductResponseDTO:
    """Chuyển DTO sang dữ liệu nghiệp vụ rồi trả kết quả đã lưu."""
    product = service.create(code=data.code, name=data.name, price=data.price)
    response.headers["Location"] = f"/api/v1/products/{product.code}"
    return ProductResponseDTO.model_validate(product)


@router.get("/{code}")
def get_product(code: str, service: ProductServiceDep) -> ProductResponseDTO:
    """Lấy chi tiết sản phẩm theo mã."""
    return ProductResponseDTO.model_validate(service.get(code))
