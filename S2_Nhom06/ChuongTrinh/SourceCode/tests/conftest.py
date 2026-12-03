"""Fixture database riêng cho từng bài test, không chạm database local."""

from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine
from sqlalchemy.orm import Session, sessionmaker

from ooad.core.config import Settings
from ooad.core.database import Base, build_engine
from ooad.main import create_app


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


@pytest.fixture
def client(engine: Engine) -> Iterator[TestClient]:
    app = create_app(Settings(database_url="sqlite://", debug=False))
    app.state.session_factory = sessionmaker(engine, expire_on_commit=False)
    with TestClient(app) as client:
        yield client
