"""Khôi phục bản xuất SQL vào tệp mới và kiểm tra trước khi công bố."""

import os
import sqlite3
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory


def restore(sql_file: Path, target: Path) -> None:
    if target.exists():
        raise FileExistsError(target)
    with TemporaryDirectory(dir=target.parent) as staging:
        path = Path(staging) / "restore.db"
        with closing(sqlite3.connect(path)) as connection:
            connection.executescript(sql_file.read_text(encoding="utf-8"))
            if connection.execute("PRAGMA foreign_key_check").fetchone():
                raise ValueError("Dữ liệu có tham chiếu không hợp lệ.")
            if connection.execute("PRAGMA integrity_check").fetchone() != ("ok",):
                raise ValueError("Cơ sở dữ liệu chưa khôi phục thành công.")
            connection.commit()
        # Xuất hiện nguyên vẹn dưới tên đích. Hai lần khởi tạo đồng thời vẫn giữ bản đầu.
        if os.name == "nt":
            path.rename(target)  # Trên Windows, rename từ chối thay tệp đích đã tồn tại.
        else:
            os.link(path, target)


def main() -> None:
    source = Path(__file__).resolve().parent
    try:
        restore(source.parent / "Database" / "S2_Nhom06_DB.sql", source / "ooad.db")
    except FileExistsError as exc:
        raise SystemExit("ooad.db đã tồn tại. Hãy dùng Alembic để nâng cấp bản hiện có.") from exc
    print("Đã tạo cơ sở dữ liệu ooad.db.")


if __name__ == "__main__":
    main()
