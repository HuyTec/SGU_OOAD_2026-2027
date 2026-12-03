"""Alembic dùng cùng cấu hình database với ứng dụng."""

from alembic import context

from ooad.core.config import Settings
from ooad.core.database import Base, build_engine
from ooad.models import ProductModel  # noqa: F401 - đăng ký metadata cho autogenerate

target_metadata = Base.metadata


def run_migrations_offline() -> None:
    """Xuất SQL mà không mở kết nối database."""
    context.configure(
        url=Settings().database_url,
        target_metadata=target_metadata,
        literal_binds=True,
        compare_type=True,
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Thực thi migration trên database được chọn trong môi trường."""
    engine = build_engine(Settings().database_url)
    try:
        with engine.begin() as connection:
            if connection.dialect.name == "sqlite":
                connection.exec_driver_sql("BEGIN IMMEDIATE")
            context.configure(
                connection=connection,
                target_metadata=target_metadata,
                compare_type=True,
                render_as_batch=True,
            )
            with context.begin_transaction():
                context.run_migrations()
    finally:
        engine.dispose()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
