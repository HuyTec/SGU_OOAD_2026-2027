"""Ánh xạ ngoại lệ domain sang HTTP tại tầng giao tiếp."""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from ooad.domain.errors import (
    DomainError,
    DuplicateProductError,
    InvalidProductError,
    ProductNotFoundError,
)


async def domain_error_handler(request: Request, exc: Exception) -> JSONResponse:
    """Không để thông tin SQL hoặc stack trace trở thành thông báo nghiệp vụ."""
    statuses: dict[type[DomainError], int] = {
        DuplicateProductError: 409,
        ProductNotFoundError: 404,
        InvalidProductError: 422,
    }
    status_code = next(
        (code for error_type, code in statuses.items() if isinstance(exc, error_type)), 400
    )
    return JSONResponse(
        status_code=status_code,
        content={"error": {"code": type(exc).__name__, "message": str(exc)}},
    )


def register_error_handlers(app: FastAPI) -> None:
    """Đăng ký một điểm chuyển đổi lỗi domain sang HTTP."""
    app.add_exception_handler(DomainError, domain_error_handler)
