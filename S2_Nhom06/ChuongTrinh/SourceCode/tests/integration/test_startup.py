"""Hai đường cài đặt được xuất cho nhóm đều chạy trên tệp mới trong thư mục tạm."""

import sqlite3
from contextlib import closing
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient

from khoi_tao_database import restore
from ooad import bootstrap
from ooad.core.config import Settings
from ooad.main import create_app

ROOT = Path(__file__).resolve().parents[2]


def test_sql_install_no_clobber_or_partial_file(tmp_path):
    db = tmp_path / "restore.db"
    bad = tmp_path / "bad.sql"
    bad.write_text("CREATE TABLE part(n); invalid SQL;", encoding="utf8")
    with pytest.raises(sqlite3.Error):
        restore(bad, db)
    assert not db.exists()
    source = ROOT.parent / "Database" / "S2_Nhom06_DB.sql"
    restore(source, db)
    original = db.read_bytes()
    with pytest.raises(FileExistsError):
        restore(source, db)
    assert db.read_bytes() == original
    with closing(sqlite3.connect(db)) as conn:
        assert conn.execute("select version_num from alembic_version").fetchone() == ("0003_rdm",)


def test_initial_manager_can_login_and_bootstrap_runs_once(tmp_path, monkeypatch):
    url = "sqlite:///" + (tmp_path / "first-run.db").as_posix()
    monkeypatch.setenv("OOAD_DATABASE_URL", url)
    command.upgrade(Config(str(ROOT / "alembic.ini")), "head")
    answers = iter(
        [
            "Quản lý đầu tiên",
            "09123",
            "manager@example.test",
            "Cửa hàng trưởng",
            "2026-12-01",
            "quanly",
        ]
    )
    monkeypatch.setattr("builtins.input", lambda _: next(answers))
    monkeypatch.setattr(bootstrap.getpass, "getpass", lambda _: "test-init")
    bootstrap.main()
    with pytest.raises(SystemExit, match="Đã có"):
        bootstrap.main()
    with TestClient(create_app(Settings(database_url=url))) as browser:
        response = browser.post(
            "/api/v1/login", json={"username": "quanly", "password": "test-init"}
        )
        assert response.status_code == 200 and response.json()["role"] == "QuanLy"
        assert browser.get("/ui/employees").status_code == 200
