# Mộc · Quản lý cửa hàng cây cảnh

Ứng dụng tại quầy cho Quản lý và Nhân viên. Các màn hình bao gồm sản phẩm, khách hàng, nhân viên, nhập hàng, bán hàng, tồn kho và báo cáo. Đăng nhập tại `/login`. Máy chủ kiểm tra quyền theo tài khoản ở mỗi thao tác.

## Chạy thử trên Windows

Mở [CHAY_THU_MOC.cmd](../CHAY_THU_MOC.cmd) trong thư mục `ChuongTrinh`. Lần đầu, nhập thông tin để tạo tài khoản Quản lý. Trình duyệt sẽ mở trang đăng nhập khi máy chủ sẵn sàng. Dữ liệu thử được giữ tại `%LOCALAPPDATA%\Moc_Nhom06_ChayThu`. Nhấn Ctrl+C ở cửa sổ lệnh để dừng.


## Chạy từ SourceCode

Dùng Python 3.12 trở lên. Mở PowerShell tại thư mục chứa `pyproject.toml`.

```powershell
py -3 -m venv .venv
.venv\Scripts\python.exe -m pip install -e ".[dev]"
if (-not (Test-Path .env)) { Copy-Item cau_hinh_mau.txt .env }
.venv\Scripts\python.exe -m alembic upgrade head
.venv\Scripts\python.exe -m ooad.bootstrap
.venv\Scripts\python.exe -m uvicorn ooad.main:create_app --factory --host 127.0.0.1 --port 8000
```

Chạy `ooad.bootstrap` một lần với cơ sở dữ liệu mới và tự nhập thông tin Quản lý. Mở [giao diện](http://127.0.0.1:8000/) rồi đăng nhập bằng tài khoản vừa tạo. Quản lý tạo tài khoản Nhân viên ở mục Nhân viên. Tài khoản Nhân viên mới có thể lập đơn và xác nhận thanh toán. API có tại [OpenAPI](http://127.0.0.1:8000/docs).

## Dữ liệu

SQLite mặc định ở `./ooad.db`. Ảnh tải lên nằm tại `./data/images`, có thể đổi bằng `OOAD_IMAGE_DIR`. Giữ database và thư mục ảnh cùng bản sao lưu. Khi nâng cấp dữ liệu cũ, dừng ứng dụng, sao lưu, sau đó chạy `alembic upgrade head`. Migration dừng và hoàn tác nếu có cỡ bị tham chiếu nhưng thiếu, số tiền vượt phạm vi hoặc dữ liệu sai cấu trúc. Sửa dữ liệu ở bản sao rồi chạy lại.

Với database mới, cũng có thể chạy `python khoi_tao_database.py` để nạp bản SQL đi kèm vào `ooad.db`. Lệnh từ chối ghi đè tệp hiện có. Chi tiết tại [hướng dẫn cài đặt](../S2_Nhom06_HD_CaiDat.docx) và [mô hình lưu trữ](docs/models.md).

## Kiểm thử

```powershell
.venv\Scripts\python.exe -m ruff check .
.venv\Scripts\python.exe -m ruff format --check .
.venv\Scripts\python.exe -m mypy
.venv\Scripts\python.exe -m pytest --cov=ooad --cov-report=term-missing
```

Bài kiểm thử trình duyệt dùng Node.js, gói `playwright` và Chrome. Khi Node phân giải được gói này, chạy `node tests/browser/smoke.cjs` từ SourceCode. Kịch bản tự tạo SQLite tạm, chạy migration, dùng hai tài khoản thử và gửi yêu cầu trình duyệt vào ứng dụng FastAPI thực. Có thể đặt `OOAD_TEST_PYTHON` để chọn trình thông dịch hoặc `OOAD_CHROME_CHANNEL` để chọn kênh Chromium. Ảnh kiểm thử được lưu trong [thư mục bàn giao](../../../outputs/claude_handoff/ui_evidence/).
