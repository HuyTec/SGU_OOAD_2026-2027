"""Database tạm và phiên đăng nhập riêng cho hai vai trò."""

from collections.abc import Iterator
from datetime import date
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine
from sqlalchemy.orm import Session, sessionmaker

from ooad.core.config import Settings
from ooad.core.database import Base, build_engine
from ooad.domain.passwords import hash_password
from ooad.domain.records import Profile
from ooad.main import create_app
from ooad.repositories.people import PeopleRepository


@pytest.fixture
def engine(tmp_path: Path) -> Iterator[Engine]:
    engine = build_engine(f"sqlite:///{(tmp_path / 'test.db').as_posix()}")
    Base.metadata.create_all(engine)
    yield engine
    engine.dispose()


@pytest.fixture
def session(engine: Engine) -> Iterator[Session]:
    with Session(engine) as session:
        yield session


@pytest.fixture(scope="session")
def encoded() -> str:
    return hash_password("test-password")


@pytest.fixture
def anonymous(engine: Engine, encoded: str, tmp_path: Path) -> Iterator[TestClient]:
    with Session(engine) as db, db.begin():
        PeopleRepository(db).create_staff(
            Profile("Quản lý thử", "0901", "ql@example.test", "Cửa hàng trưởng", date(2026, 1, 1)),
            "manager",
            encoded,
            "QuanLy",
        )
    app = create_app(Settings(database_url="sqlite://", debug=False, image_dir=tmp_path / "images"))
    app.state.session_factory = sessionmaker(engine, expire_on_commit=False)
    with TestClient(app) as browser:
        yield browser


@pytest.fixture
def client(anonymous: TestClient) -> TestClient:
    assert (
        anonymous.post(
            "/api/v1/login", json={"username": "manager", "password": "test-password"}
        ).status_code
        == 200
    )
    return anonymous


@pytest.fixture
def staff(client: TestClient) -> Iterator[TestClient]:
    profile = {
        "full_name": "Nhân viên thử",
        "phone": "0912",
        "email": "nv@example.test",
        "position": "Bán hàng",
        "hired_on": "2026-01-02",
        "username": "worker",
        "password": "worker-pass",
    }
    assert client.post("/api/v1/employees", json=profile).status_code == 201
    with TestClient(client.app) as browser:
        assert (
            browser.post(
                "/api/v1/login", json={"username": "worker", "password": "worker-pass"}
            ).status_code
            == 200
        )
        yield browser
