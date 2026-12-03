"""UC2. Danh mục theo vai trò và lựa chọn sản phẩm cho POS."""

from pathlib import Path
from typing import Annotated, cast
from urllib.parse import quote

from fastapi import APIRouter, Query, Request, Response
from fastapi import Path as PathParam
from fastapi.responses import FileResponse
from sqlalchemy import event

from ooad.core.product_images import decode_picture, store_picture
from ooad.dependencies import DB, Manager, ProductServiceDep, User
from ooad.domain.errors import NotFound
from ooad.dto.product_dto import ProductCreateDTO, ProductEdit, ProductResponseDTO
from ooad.dto.store import Visibility

router = APIRouter(prefix="/api/v1/products", tags=["products"])


@router.get("")
def list_products(
    actor: User,
    service: ProductServiceDep,
    code: str = "",
    name: str = "",
    category: str = "",
    visible: bool | None = None,
    limit: Annotated[int | None, Query(ge=1, le=1000)] = None,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> list[ProductResponseDTO]:
    return [
        ProductResponseDTO.model_validate(p)
        for p in service.search(code, name, category, visible, limit, offset)
    ]


def with_picture[T: (ProductCreateDTO, ProductEdit)](data: T, request: Request, session: DB) -> T:
    if data.image_data is not None:
        filename, raw = decode_picture(data.image_data)
        directory = cast(Path, request.app.state.image_dir)
        created = store_picture(directory, filename, raw)
        if created is not None:
            event.listen(
                session, "after_rollback", lambda _: created.unlink(missing_ok=True), once=True
            )
        return data.model_copy(update={"image_url": "/api/v1/products/images/" + filename})
    return data


@router.get("/images/{filename}")
def picture(
    filename: Annotated[str, PathParam(pattern=r"^[0-9a-f]{64}\.(png|jpg)$")],
    actor: User,
    request: Request,
) -> FileResponse:
    path = cast(Path, request.app.state.image_dir) / filename
    if not path.is_file():
        raise NotFound("Không tìm thấy ảnh sản phẩm.")
    return FileResponse(path)


@router.post("", status_code=201)
def create_product(
    data: ProductCreateDTO,
    response: Response,
    actor: Manager,
    service: ProductServiceDep,
    request: Request,
    session: DB,
) -> ProductResponseDTO:
    prepared = with_picture(data, request, session)
    p = service.create(**prepared.model_dump(exclude={"image_data"}))
    response.headers["Location"] = f"/api/v1/products/{quote(p.code, safe='')}"
    return ProductResponseDTO.model_validate(p)


@router.put("/visibility")
def visibility(
    code: str, data: Visibility, actor: Manager, service: ProductServiceDep
) -> ProductResponseDTO:
    return ProductResponseDTO.model_validate(service.visibility(code, data.visible))


@router.patch("/{code:path}")
def edit_product(
    code: str,
    data: ProductEdit,
    actor: Manager,
    service: ProductServiceDep,
    request: Request,
    session: DB,
) -> ProductResponseDTO:
    prepared = with_picture(data, request, session)
    return ProductResponseDTO.model_validate(
        service.edit(code, **prepared.model_dump(exclude_unset=True, exclude={"image_data"}))
    )


@router.get("/{code:path}")
def get_product(code: str, actor: User, service: ProductServiceDep) -> ProductResponseDTO:
    return ProductResponseDTO.model_validate(service.get(code))
