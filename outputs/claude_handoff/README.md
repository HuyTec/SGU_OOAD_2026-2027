# Tài liệu đầu vào cho Claude

Đối chiếu ngày 03/12/2026. Đây là bộ bàn giao để triển khai tiếp, không phải xác nhận chương trình đã hoàn thiện.

## Bắt đầu

Đọc [PROMPT_CLAUDE.md](PROMPT_CLAUDE.md), sau đó [AUDIT.md](AUDIT.md).

- Mốc đường dẫn là thư mục gốc dự án, nơi có `S2_Nhom06/` và `outputs/`.
- Repository: `.`
- Application root: `./S2_Nhom06/ChuongTrinh/SourceCode`
- Handoff root: `./outputs/claude_handoff`

Mở Claude tại thư mục gốc dự án trước khi dùng prompt. Khi chuyển cho người khác,
giữ nguyên cả `S2_Nhom06/` và `outputs/claude_handoff/`; không chỉ gửi riêng file prompt.
Các liên kết Markdown trong tài liệu được tính từ thư mục chứa chính tài liệu đó.
Các đường dẫn trong backtick được tính từ gốc dự án, trừ khi có ghi mốc khác.

## Nguồn gốc

| Nguồn | Đường dẫn | Phạm vi sử dụng |
| --- | --- | --- |
| Báo cáo Google Docs hiện hành | [PTTKHDT](https://docs.google.com/document/d/1XjZgLwo5h3Ra3D24EJxc-R2mT2f2yZ_g-wvIvkS8ck4/edit) | Chương 2: phạm vi/quyền; 3.2: 27 UC; 3.4: 10 bảng; 3.5: 8 lớp |
| Sơ đồ gốc 40 trang | [Quản Lý sản phẩm.drawio](https://drive.google.com/file/d/1R7Q6IujHpCeXbb_Lzk7DQH_iWlkxX-JS/view) | Trang 12–38: 27 SD; 39: Class Diagram; 40: RDM |
| Figma | [Mộc Desktop UC1–UC8](https://www.figma.com/design/yP9ma6PoT53guE31eaGc7H?node-id=7-4744) | Giao diện; nghiệp vụ vẫn phải đối chiếu UC/SD |
| Quy tắc của môn học | [QuyTac_SD.docx](sources/QuyTac_SD.docx) | BCE, điều kiện, luồng thay thế, lặp; bản sao từ file người dùng cung cấp |
| Figma do người dùng xuất | [Figma_Desktop_Export.zip](sources/Figma_Desktop_Export.zip) | 161 PNG: 127 màn hình/trạng thái và 34 ảnh component; có thể đọc offline |

Metadata revision của Docs và thời điểm sửa drawio được lưu tại [Nguon.json](sources/Nguon.json).
Đối chiếu lại nguồn live nếu có sửa tài liệu sau bản chụp này; không trộn các phiên bản mà không ghi nhận.

## Bản chụp và danh mục trích xuất

Các đường dẫn dưới đây đều tương đối với handoff root.

| File | Nội dung và giới hạn |
| --- | --- |
| [BaoCao_Docs.txt](sources/BaoCao_Docs.txt) | Toàn bộ 2.271 đoạn văn bản được connector trả về, gồm text trong bảng, kèm số đoạn và chỉ số Google Docs. Không chứa ảnh embedded. |
| [SoDo.drawio](sources/SoDo.drawio) | Bản gốc drawio tải từ Drive, đủ 40 trang. |
| [SoDo_TrichXuat.txt](sources/SoDo_TrichXuat.txt) | Text/lifeline/message, số trang và các endpoint có khai báo trong XML. Thứ tự cell không thay thế thứ tự thời gian trên hình. |
| [HopDong_UseCase.json](sources/HopDong_UseCase.json) | 27 UC: tên, Actor, luồng chính và thay thế từ thân đặc tả. Cuối một số block còn tiêu đề chuyển tiếp của bảng kế tiếp; tra nguồn gốc khi cần. |
| [HopDong_SD.json](sources/HopDong_SD.json) | Danh mục text của 27 SD. Không suy hướng mũi tên từ source/target trống. |
| [HopDong_Lop_PhuongThuc.json](sources/HopDong_Lop_PhuongThuc.json) | 8 lớp nghiệp vụ, thuộc tính và toàn bộ 56 chữ ký phương thức từ trang 39. |
| [HopDong_RDM.json](sources/HopDong_RDM.json) | 10 bảng, cột, SQL type, NULL/default hiện trên hình, nhãn PK/FK/UQ từ trang 40. Đích FK ghép và diễn giải phải đọc thêm mục 3.4 và sơ đồ gốc. |
| [ORM_HienTai.json](sources/ORM_HienTai.json) | Reflection metadata của 8 ORM hiện tại; ghi nhận hiện trạng, không phải schema đã chốt theo RDM. |
| [MaNguon_HienTai.txt](sources/MaNguon_HienTai.txt) | Bản ghép Python source tại thời điểm audit; triển khai phải đọc file thực tế trong application root. |
| [PhuongThuc_Code_HienTai.json](sources/PhuongThuc_Code_HienTai.json) | Function/method hiện có và vị trí dòng; không phải bảng ánh xạ đã hoàn thành 56 phương thức. |
| [Figma_Export_Manifest.json](sources/Figma_Export_Manifest.json) | Tên ảnh, kích thước và SHA256 ZIP do người dùng gửi. |
| [Figma_Export](sources/Figma_Export) | Ảnh gốc đủ độ phân giải, tên frame được giữ theo bản xuất. |
| [QuyTac_SD.txt](sources/QuyTac_SD.txt) | Text của tài liệu quy tắc BCE; đối chiếu bản Word nếu cần định dạng. |
| [source_audit.md](sources/source_audit.md) | Ghi chú đối chiếu nguồn của lần thiết kế trước, chỉ dùng hỗ trợ tìm nguồn; không thay nguồn gốc. |
| [RESUME.md](sources/RESUME.md), [pending_prototype_TODO.md](sources/pending_prototype_TODO.md) | Những việc prototype trước đây chưa thực hiện; không được coi script kế hoạch là liên kết đã hoạt động. |
| [SHA256.json](sources/SHA256.json) | Dấu vân tay nguồn và bản trích xuất; ảnh lẻ không liệt kê riêng, ZIP ảnh có hash trong manifest. |

Các mẫu bảng truy vết ở handoff root: [SCHEMA_MAP.csv](SCHEMA_MAP.csv),
[METHOD_MAP.csv](METHOD_MAP.csv), [UC_SD_MAP.csv](UC_SD_MAP.csv).
Chúng liệt kê hợp đồng gốc, để trống vị trí implementation cần Claude hoàn thiện;
không dùng số dòng CSV làm bằng chứng đã triển khai đủ.

## Đọc mã nguồn tại application root

- `AGENTS.md`, `CLAUDE.md`, `pyproject.toml`.
- `docs/architecture.md`, `docs/models.md` (đặc biệt lưu ý tài liệu model hiện mô tả schema JSON cũ).
- `src/ooad/{controllers,services,domain,repositories,models,dto,core,ui}`.
- `migrations/versions/0001_products.py`, `0002_business_models_add_eight_business_models.py`.
- `tests/unit`, `tests/integration`.
- SQL hiện tại: `./S2_Nhom06/ChuongTrinh/Database/S2_Nhom06_DB.sql`.

`S2_Nhom06/BaoCao/S2_Nhom06_BaoCao.docx` hiện là placeholder trắng do người dùng yêu cầu;
không sử dụng file này làm đặc tả. Các bản PTTKHDT cũ trong Downloads không tự động là bản mới nhất.

## Skill được cung cấp trong dự án

Đọc các file `SKILL.md` ở application root, theo công việc đang làm:

- `agents/skills/python_project_structure/SKILL.md`.
- `agents/skills/python_design_patterns/SKILL.md`.
- `agents/skills/architecture_patterns/SKILL.md`.
- `agents/skills/python_testing_patterns/SKILL.md`.
- `agents/skills/python_error_handling/SKILL.md`.
- `agents/skills/python_code_style/SKILL.md`.
- `agents/skills/python_performance_optimization/SKILL.md` khi có vấn đề hiệu năng đã đo.

Các skill nằm trong repo để Claude đọc như tài liệu; không mặc định chúng đã tự đăng ký thành slash command.
Nếu Claude có skill Figma Design to Code, dùng nó khi đọc design context và thích nghi output sang FastAPI/Jinja2.

## Giới hạn xác minh giao diện

Figma MCP báo hết quota Starter khi gọi get_design_context trong lượt này. Người dùng sau đó cung cấp ZIP;
127 ảnh giao diện đã được xem theo nhóm bằng 19 contact sheet, với đối chiếu văn bản UC/SD.
Bản PNG xác minh hình thức tĩnh, không chứng minh prototype reactions, event hay code thực thi.
Các frame tài liệu trong `state-final.json` trước đây không nằm trong ZIP ảnh; không coi chúng là màn hình ứng dụng.

