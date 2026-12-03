# Hướng dẫn làm việc trong repo OOAD

## Phạm vi và cách phối hợp

- Trao đổi và giải thích bằng tiếng Việt. Dùng tên module/class/function tiếng Anh thống nhất.
- Giữ kiến trúc gọn; chỉ thêm lớp trừu tượng khi phục vụ phân tách trách nhiệm hoặc test.
- Đây là modular monolith theo tầng, chưa cần microservices, CQRS, event bus hoặc cache.
- Đặc tả UC và các quyết định đã được nhóm chốt là nguồn nghiệp vụ. Không tự thêm PIN,
  xóa dữ liệu giao dịch hoặc đổi thời điểm tăng/giảm tồn.
- Luồng sản phẩm hiện tại là ví dụ kiến trúc, chưa phải toàn bộ UC2 hoặc sản phẩm production.
- Giữ mã tiền dạng Decimal; không dùng float để tính tiền.

## Kiến trúc

`UI / HTTP → Controller → Service → repository port → SQLAlchemy repository → database`

- `controllers/`: HTTP, DTO, status code, render template; không viết truy vấn SQL.
- `services/`: điều phối nghiệp vụ; chỉ phụ thuộc `domain/`, không import FastAPI/SQLAlchemy.
- `domain/`: entity, ngoại lệ và repository Protocol; không import framework, DTO hoặc ORM.
- `repositories/`: truy cập DB, transaction và mapping ORM ↔ domain.
- `models/`: ORM model; không trả trực tiếp qua HTTP.
- `dto/`: Pydantic request/response, validation tại biên giao tiếp.
- `core/`: settings, database, error mapping. `dependencies.py` ghép các implementation.
- `ui/`: Jinja2, CSS và JavaScript; không truy cập repository hoặc database trực tiếp.
- `tests/unit/`: Service và domain với fake repository.
- `tests/integration/`: HTTP, SQLite và migration thật trên database tạm.

## Skill trong dự án

Mở `agents/README.md`, sau đó đọc SKILL.md liên quan trước khi làm việc:

| Công việc | Skill |
| --- | --- |
| Tổ chức module, cấu trúc thư mục | `agents/skills/python_project_structure/SKILL.md` |
| SRP, DI, chọn abstraction | `agents/skills/python_design_patterns/SKILL.md` |
| Ranh giới các tầng, dependency | `agents/skills/architecture_patterns/SKILL.md` |
| Unit/integration test, fixture pytest | `agents/skills/python_testing_patterns/SKILL.md` |
| Profiling khi có vấn đề hiệu năng đã đo được | `agents/skills/python_performance_optimization/SKILL.md` |
| Ngoại lệ và validation | `agents/skills/python_error_handling/SKILL.md` |
| Code style, type hints, lint/format | `agents/skills/python_code_style/SKILL.md` |

Chỉ dùng phần skill phù hợp với phạm vi hiện tại. Không tự áp dụng toàn bộ pattern hoặc
cài dependency trong ví dụ của skill. Skill là hướng dẫn; yêu cầu trực tiếp của người dùng
và quyết định nghiệp vụ đã chốt được ưu tiên.

## Kiểm tra trước khi bàn giao

```powershell
.venv\Scripts\ruff.exe check .
.venv\Scripts\ruff.exe format --check .
.venv\Scripts\mypy.exe
.venv\Scripts\python.exe -m pytest
```

Khi đổi schema: tạo migration trong `migrations/versions/`, kiểm tra migration và model
đồng bộ. Khi sửa UI: kiểm tra trang render, mobile và các luồng lỗi liên quan.
Không commit `.env`, database, `.venv` hoặc dữ liệu thật. Không tự commit/push khi chưa được yêu cầu.
