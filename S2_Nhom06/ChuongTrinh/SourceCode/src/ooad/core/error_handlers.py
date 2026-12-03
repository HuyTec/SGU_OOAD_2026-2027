"""Phản hồi JSON cho lỗi nghiệp vụ và DTO, không lộ thông tin bí mật."""

import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError

from ooad.domain.errors import (
    Conflict,
    DomainError,
    Forbidden,
    InvalidData,
    NotFound,
    Unauthenticated,
)


async def domain_error_handler(request: Request, exc: Exception) -> JSONResponse:
    statuses = {
        Unauthenticated: 401,
        Forbidden: 403,
        NotFound: 404,
        Conflict: 409,
        InvalidData: 422,
    }
    code = next((status for kind, status in statuses.items() if isinstance(exc, kind)), 400)
    return JSONResponse(
        status_code=code, content={"error": {"code": type(exc).__name__, "message": str(exc)}}
    )


async def validation_error(request: Request, exc: Exception) -> JSONResponse:
    fields = (
        [str(e["loc"][-1]) for e in exc.errors()] if isinstance(exc, RequestValidationError) else []
    )
    return JSONResponse(
        status_code=422,
        content={
            "error": {"code": "InvalidData", "message": "Dữ liệu không hợp lệ.", "fields": fields}
        },
    )


async def database_error(request: Request, exc: Exception) -> JSONResponse:
    logging.getLogger(__name__).error("Database operation failed (%s)", type(exc).__name__)
    return JSONResponse(
        status_code=503,
        content={
            "error": {
                "code": "DatabaseError",
                "message": "Chưa thực hiện được thao tác dữ liệu. Vui lòng thử lại.",
            }
        },
    )


def register_error_handlers(app: FastAPI) -> None:
    app.add_exception_handler(SQLAlchemyError, database_error)
    app.add_exception_handler(DomainError, domain_error_handler)
    app.add_exception_handler(RequestValidationError, validation_error)
