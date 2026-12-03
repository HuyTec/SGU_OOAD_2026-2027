"""Kiểm tra migration thật trên database tạm."""

from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import inspect, text

from ooad.core.database import build_engine


@pytest.mark.integration
def test_upgrade_is_repeatable_and_schema_matches_model(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    url = f"sqlite:///{(tmp_path / 'migration.db').as_posix()}"
    monkeypatch.setenv("OOAD_DATABASE_URL", url)
    config = Config(str(Path(__file__).parents[2] / "alembic.ini"))
    command.upgrade(config, "0001_products")
    engine = build_engine(url)
    with engine.begin() as connection:
        connection.execute(
            text(
                "INSERT INTO products (code, name, price, is_visible) "
                "VALUES ('OLD', 'Existing product', 100, 1)"
            )
        )
    command.upgrade(config, "head")
    command.upgrade(config, "head")
    try:
        assert set(inspect(engine).get_table_names()) == {
            "products",
            "employees",
            "accounts",
            "customers",
            "goods_receipts",
            "orders",
            "order_items",
            "stock_movements",
            "alembic_version",
        }
        assert {column["name"] for column in inspect(engine).get_columns("products")} == {
            "code",
            "name",
            "price",
            "is_visible",
            "category",
            "unit",
            "description",
            "image_url",
            "low_stock_threshold",
            "stock_by_size",
        }
        with engine.connect() as connection:
            assert connection.execute(
                text(
                    "SELECT name, low_stock_threshold, stock_by_size FROM products WHERE code='OLD'"
                )
            ).one() == ("Existing product", 5, "{}")
        assert "ck_products_threshold_nonnegative" in {
            item["name"] for item in inspect(engine).get_check_constraints("products")
        }
        command.check(config)
        command.downgrade(config, "0001_products")
        with engine.connect() as connection:
            assert connection.scalar(text("SELECT count(*) FROM products WHERE code='OLD'")) == 1
        command.upgrade(config, "head")
        command.check(config)
    finally:
        engine.dispose()
