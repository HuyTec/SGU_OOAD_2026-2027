"""Tạo tài khoản Quản lý đầu tiên trên database đã migration."""

import getpass
from datetime import date

from sqlalchemy import select, text
from sqlalchemy.orm import Session

from ooad.core.config import Settings
from ooad.core.database import build_engine
from ooad.domain.passwords import hash_password
from ooad.dto.store import NewStaff
from ooad.models import AccountModel
from ooad.models.enums import AccountRole
from ooad.repositories.people import PeopleRepository


def main() -> None:
    engine = build_engine(Settings().database_url)
    try:
        with Session(engine) as db, db.begin():
            db.execute(text("BEGIN IMMEDIATE"))
            if db.scalar(
                select(AccountModel.id).where(AccountModel.role == AccountRole.MANAGER).limit(1)
            ):
                raise SystemExit("Đã có tài khoản Quản lý.")
            data = NewStaff(
                full_name=input("Họ tên: "),
                phone=input("Số điện thoại: "),
                email=input("Email: "),
                position=input("Chức vụ: "),
                hired_on=date.fromisoformat(input("Ngày vào làm (YYYY-MM-DD): ")),
                username=input("Tên đăng nhập: "),
                password=getpass.getpass("Mật khẩu ban đầu: "),
            )
            PeopleRepository(db).create_staff(
                data.profile(), data.username, hash_password(data.password), "QuanLy"
            )
        print("Đã tạo tài khoản Quản lý.")
    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
