"""Kiểm tra HTTP → DTO → Service → repository → SQLite."""

from decimal import Decimal

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from ooad.domain.errors import DuplicateProductError
from ooad.domain.product import Product
from ooad.repositories.sqlalchemy_product_repository import SqlAlchemyProductRepository

pytestmark = pytest.mark.integration


def test_create_get_and_duplicate_response(client: TestClient) -> None:
    payload = {"code": "SP001", "name": "Trầu bà", "price": "150000.25"}
    created = client.post("/api/v1/products", json=payload)
    assert created.status_code == 201
    assert created.headers["location"] == "/api/v1/products/SP001"
    assert client.get(created.headers["location"]).json()["price"] == "150000.25"
    duplicate = client.post("/api/v1/products", json=payload)
    assert duplicate.status_code == 409
    assert duplicate.json()["error"]["code"] == "DuplicateProductError"
    assert len(client.get("/api/v1/products").json()) == 1


@pytest.mark.parametrize(
    "change",
    [
        {"name": "  "},
        {"code": "x" * 31},
        {"price": "-1"},
        {"price": "0.001"},
        {"unexpected": True},
    ],
)
def test_invalid_payload_is_not_saved(client: TestClient, change: dict[str, object]) -> None:
    payload = {"code": "SP001", "name": "Trầu bà", "price": "100"} | change
    assert client.post("/api/v1/products", json=payload).status_code == 422
    assert client.get("/api/v1/products").json() == []


def test_missing_product_returns_404(client: TestClient) -> None:
    assert client.get("/api/v1/products/UNKNOWN").status_code == 404


def test_hidden_product_is_excluded_and_pagination_is_stable(
    client: TestClient, session: Session
) -> None:
    repository = SqlAlchemyProductRepository(session)
    repository.add(Product("SP003", "Cây ẩn", Decimal("1"), is_visible=False))
    repository.add(Product("SP002", "Cây 2", Decimal("2")))
    repository.add(Product("SP001", "Cây 1", Decimal("3")))
    session.commit()
    result = client.get("/api/v1/products?visible=true&limit=1&offset=1")
    assert [item["code"] for item in result.json()] == ["SP002"]


def test_repository_handles_duplicate_insert_and_recovers_session(session: Session) -> None:
    repository = SqlAlchemyProductRepository(session)
    repository.add(Product("SP001", "Cây 1", Decimal("100")))
    with pytest.raises(DuplicateProductError):
        repository.add(Product("SP001", "Tên khác", Decimal("200")))
    repository.add(Product("SP002", "Cây 2", Decimal("300")))
    assert repository.get("SP001").name == "Cây 1"
    assert repository.get("SP002") is not None


def test_web_escapes_product_name_and_serves_static_files(client: TestClient) -> None:
    client.post(
        "/api/v1/products",
        json={"code": "SP001", "name": "<script>alert(1)</script>", "price": "0"},
    )
    page = client.get("/")
    assert page.status_code == 200
    assert client.get("/api/v1/products/SP001").json()["name"] == "<script>alert(1)</script>"
    assert "workspace" in page.text
    assert "<script>alert(1)</script>" not in page.text
    assert client.get("/static/css/app.css").status_code == 200
    assert client.get("/static/js/products.js").status_code == 200


def test_health_and_openapi(client: TestClient) -> None:
    assert client.get("/health").json() == {"status": "ok"}
    assert "/api/v1/products" in client.get("/openapi.json").json()["paths"]
