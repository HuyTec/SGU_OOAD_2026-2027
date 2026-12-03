"""Chạy đúng FastAPI/SQLite bằng ASGI cho bài kiểm thử trình duyệt không cần cổng mạng."""

import base64
import json
import os
import sys
import tempfile
from datetime import date
from pathlib import Path

from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from ooad.core.config import Settings
from ooad.core.database import build_engine
from ooad.domain.passwords import hash_password
from ooad.domain.records import Customer, Profile
from ooad.main import create_app
from ooad.repositories.people import PeopleRepository

tmp = tempfile.TemporaryDirectory(prefix="moc-browser-")
url = "sqlite:///" + (Path(tmp.name) / "ui.db").as_posix()
os.environ["OOAD_DATABASE_URL"] = url
os.environ["OOAD_IMAGE_DIR"] = str(Path(tmp.name) / "images")
command.upgrade(Config("alembic.ini"), "head")
engine = build_engine(url)
with Session(engine) as db, db.begin():
    repo = PeopleRepository(db)
    for username, role, name in [
        ("quanly.test", "QuanLy", "Quản lý kiểm thử"),
        ("nhanvien.test", "NhanVien", "Nhân viên kiểm thử"),
    ]:
        repo.create_staff(
            Profile(name, "0901", "ui@example.test", "Kiểm thử", date(2026, 1, 1)),
            username,
            hash_password("Moctest123!"),
            role,
        )
    repo.save_customer(Customer("Khách thử", "0902", "Quận 5"))
with TestClient(
    create_app(Settings(database_url=url, log_level="WARNING")),
    base_url="http://moc.test",
    follow_redirects=False,
) as client:
    for raw in sys.stdin:
        msg = json.loads(raw)
        try:
            client.cookies.clear()
            resp = client.request(
                msg["method"],
                msg["url"],
                headers=msg["headers"],
                content=base64.b64decode(msg["body"]) if msg["body"] else None,
            )
            out = {
                "status": resp.status_code,
                "headers": dict(resp.headers),
                "body": base64.b64encode(resp.content).decode(),
            }
        except Exception as exc:
            out = {"error": repr(exc)}
        print(json.dumps({"id": msg["id"], **out}), flush=True)
engine.dispose()
tmp.cleanup()
