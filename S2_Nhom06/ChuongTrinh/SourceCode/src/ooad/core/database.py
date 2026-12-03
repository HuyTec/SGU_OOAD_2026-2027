"""Quản lý engine và session; schema được quản lý bởi Alembic."""

from sqlite3 import Connection

from sqlalchemy import Engine, create_engine, event
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """Metadata chung của các ORM model."""


def build_engine(database_url: str) -> Engine:
    """Tạo engine; SQLite cho phép request chạy trong thread pool của FastAPI."""
    connect_args = {"check_same_thread": False} if database_url.startswith("sqlite") else {}
    engine = create_engine(database_url, connect_args=connect_args, pool_pre_ping=True)
    if engine.dialect.name == "sqlite":
        event.listen(engine, "connect", _enable_sqlite_foreign_keys)
    return engine


def _enable_sqlite_foreign_keys(connection: Connection, connection_record: object) -> None:
    """SQLite phải bật FK cho từng connection để từ chối tham chiếu không tồn tại."""
    connection.create_function("casefold", 1, str.casefold, deterministic=True)
    cursor = connection.cursor()
    try:
        cursor.execute("PRAGMA foreign_keys=ON")
    finally:
        cursor.close()
