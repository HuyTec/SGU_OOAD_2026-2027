# Skill kiến trúc và chất lượng Python

Bảy skill được lưu trong `agents/skills/` cùng các file references của nguồn gốc.
Đây là tài liệu hướng dẫn cho coding agent, không phải dependency chạy website.
`AGENTS.md` ở gốc repo chỉ định khi nào cần đọc mỗi skill; ở lượt làm việc tiếp theo,
agent trong repo có thể sử dụng chúng qua các đường dẫn này.

| Skill | Dùng khi |
| --- | --- |
| [python-project-structure](skills/python_project_structure/SKILL.md) | Tạo hoặc tổ chức module |
| [python-design-patterns](skills/python_design_patterns/SKILL.md) | Thiết kế thành phần, DI và SRP |
| [architecture-patterns](skills/architecture_patterns/SKILL.md) | Kiểm tra chiều phụ thuộc giữa các tầng |
| [python-testing-patterns](skills/python_testing_patterns/SKILL.md) | Viết unit/integration test |
| [python-performance-optimization](skills/python_performance_optimization/SKILL.md) | Profiling và tối ưu sau khi đo |
| [python-error-handling](skills/python_error_handling/SKILL.md) | Validation và ngoại lệ |
| [python-code-style](skills/python_code_style/SKILL.md) | Quy ước code, lint, type check |

## Nguồn

- Repository: https://github.com/wshobson/agents
- Commit đã tải: `e66c24f24d475dff3d34cc3042038b4003ced44e`
- Ngày tải: 2026-12-03.
- `architecture-patterns`: `plugins/backend-development/skills/architecture-patterns`.
- Sáu skill Python: `plugins/python-development/skills/<tên-skill>`.
- Cài bằng `skill-installer/scripts/install-skill-from-github.py`, đích là `agents/skills`.

Giữ các file upstream nguyên bản. Khi cập nhật, chọn commit nguồn cụ thể, rà lại thay đổi
và cập nhật ghi nhận ở đây. Xem `UPSTREAM_LICENSE` cho giấy phép nguồn.

Bản nộp đổi tên đường dẫn có gạch ngang thành gạch dưới theo quy định nộp bài.
