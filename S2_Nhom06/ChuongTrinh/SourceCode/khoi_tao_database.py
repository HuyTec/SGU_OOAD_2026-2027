"""Nhập SQL đi kèm vào database SQLite mới; không ghi đè database đã có."""
from pathlib import Path
import sqlite3


def main() -> None:
    source = Path(__file__).resolve().parent
    target = source / "ooad.db"
    sql_file = source.parent / "Database" / "S2_Nhom06_DB.sql"
    if target.exists():
        raise SystemExit("ooad.db da ton tai. Giu lai hoac doi ten ban cu truoc khi nhap SQL.")
    connection = sqlite3.connect(target)
    try:
        connection.executescript(sql_file.read_text(encoding="utf-8"))
        connection.commit()
        print("Da tao database ooad.db thanh cong.")
    finally:
        connection.close()


if __name__ == "__main__":
    main()
