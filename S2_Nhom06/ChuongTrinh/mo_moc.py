"""Chạy bản Mộc trong SourceCode bằng dữ liệu thử riêng trên Windows."""

import os
import socket
import sqlite3
import subprocess
import sys
import threading
import webbrowser
from contextlib import closing
from pathlib import Path

MINIMUM_PYTHON = (3, 12)


def start_server():
    import uvicorn

    with socket.socket() as listener:
        try:
            listener.bind(("127.0.0.1", 8000))
        except OSError:
            listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
        server = uvicorn.Server(
            uvicorn.Config("ooad.main:create_app", factory=True, host="127.0.0.1", port=port)
        )
        done = threading.Event()

        def open_page():
            while not done.wait(0.1):
                if server.started:
                    url = f"http://127.0.0.1:{port}/login"
                    print(f"Mộc đã sẵn sàng. Mở {url}\nNhấn Ctrl+C để dừng.", flush=True)
                    webbrowser.open(url)
                    return

        threading.Thread(target=open_page, daemon=True).start()
        try:
            server.run(sockets=[listener])
        finally:
            done.set()
        if not server.started:
            raise RuntimeError("Máy chủ chưa khởi động được. Xem thông báo trong cửa sổ này.")


def main():
    launcher = Path(__file__).resolve()
    app = launcher.parent / "SourceCode"
    if not (app / "src/ooad/bootstrap.py").is_file():
        raise RuntimeError("Cần giải nén cả thư mục ChuongTrinh trước khi mở chương trình.")
    os.chdir(app)
    data = Path(os.environ["LOCALAPPDATA"]) / "Moc_Nhom06_ChayThu"
    data.mkdir(parents=True, exist_ok=True)
    db = data / "moc_demo.db"
    py = app / ".venv/Scripts/python.exe"
    if not py.is_file():
        if sys.version_info < MINIMUM_PYTHON:
            raise RuntimeError("Cần Python 3.12 trở lên để tạo .venv.")
        subprocess.run([sys.executable, "-m", "venv", ".venv"], check=True)
    env = dict(
        os.environ,
        OOAD_DATABASE_URL="sqlite:///" + db.as_posix(),
        OOAD_IMAGE_DIR=str(data / "images"),
        PYTHONPATH=str(app / "src"),
        PYTHONUTF8="1",
    )
    check = subprocess.run(
        [py, "-c", "import alembic, uvicorn, ooad.main, ooad.bootstrap"],
        env=env,
        capture_output=True,
    )
    if check.returncode:
        subprocess.run([py, "-m", "pip", "install", "-e", "."], env=env, check=True)
    print("Dữ liệu thử được giữ tại", db, flush=True)
    subprocess.run([py, "-m", "alembic", "upgrade", "head"], env=env, check=True)
    with closing(sqlite3.connect(db)) as conn:
        manager = conn.execute(
            "SELECT 1 FROM TaiKhoan WHERE vaiTro = ? LIMIT 1", ("QuanLy",)
        ).fetchone()
    if not manager:
        print("Lần chạy đầu, hãy tạo tài khoản Quản lý cho bản thử.", flush=True)
        subprocess.run([py, "-m", "ooad.bootstrap"], env=env, check=True)
    subprocess.run([py, launcher, "--serve"], env=env, check=True)


if __name__ == "__main__":
    try:
        if sys.argv[1:] == ["--serve"]:
            start_server()
        else:
            main()
    except KeyboardInterrupt:
        pass
    except (OSError, RuntimeError, sqlite3.Error, subprocess.CalledProcessError) as error:
        print("Chưa chạy được Mộc:", error, file=sys.stderr)
        sys.exit(1)
