# Mã nguồn S2_Nhom06

Đề tài: Hệ thống quản lý cửa hàng cây cảnh.

Hướng dẫn cài đặt đầy đủ nằm ở `../S2_Nhom06_HD_CaiDat.docx`.
Mở PowerShell tại thư mục SourceCode rồi chạy:

```powershell
py -3 -m venv .venv
.venv\Scripts\python.exe -m pip install -e ".[dev]"
Copy-Item cau_hinh_mau.txt .env
.venv\Scripts\python.exe khoi_tao_database.py
.venv\Scripts\python.exe -m uvicorn ooad.main:create_app --factory --host 127.0.0.1 --port 8000
```

Python yêu cầu 3.12 trở lên. Database là SQLite; SQL đi kèm không dùng cho SQL Server/MySQL.
Nếu đã nhập SQL thì không cần tạo lại database. Có thể dùng Alembic upgrade head trên
database mới thay cho nhập SQL. Đường dẫn database mặc định: sqlite:///./ooad.db.

UI: http://127.0.0.1:8000/ ; API: http://127.0.0.1:8000/docs.

Hiện trạng: skeleton FastAPI, một luồng thêm/xem sản phẩm mẫu và tám ORM model;
chưa triển khai đầy đủ UC1–UC8, đăng nhập, phân quyền hay giao dịch nhập/bán hàng.
Chưa có tài khoản đăng nhập mặc định. SQL cung cấp schema, không có dữ liệu cá nhân.

Mã chạy nằm trong src/ooad; tests gồm kiểm thử unit/integration; migrations là lịch sử schema.
docs chứa ghi chú kiến trúc và model. agents chứa bảy skill tham khảo cho coding agent.
Bản nộp giữ mã chương trình, test, migration, cấu hình và tài liệu; không đóng gói .git,
.github, .venv, .env riêng, cache, database local hoặc kết quả kiểm tra tạm.

Kiểm tra: .venv\Scripts\python.exe -m pytest -q
