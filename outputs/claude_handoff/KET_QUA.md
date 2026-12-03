# Bàn giao chương trình Mộc

Bản sửa nằm tại `S2_Nhom06/ChuongTrinh/SourceCode`, trên bản nguồn Git `1cd574b4dfcec807f36543d077d77a393903e77e`. Có 27 use case trong UC1–UC8, 27 sơ đồ tuần tự, 8 lớp nghiệp vụ với 56 phương thức và 10 bảng với 71 cột nghiệp vụ. Bản bàn giao gồm mã nguồn, migration, SQL khởi tạo, hướng dẫn cài đặt và bằng chứng kiểm thử.

## Phần đã sửa

| Phạm vi | Hành vi đã thực hiện | Nơi đối chiếu trong SourceCode |
| --- | --- | --- |
| UC1, UC4 · Tài khoản và nhân viên | Máy chủ kiểm tra mật khẩu, trạng thái và vai trò ở từng yêu cầu. Thêm nhân viên tạo hồ sơ và tài khoản trong cùng giao dịch. Đổi trạng thái thu hồi phiên của nhân viên bị vô hiệu hóa. Chức vụ trong hồ sơ độc lập với quyền truy cập. | `services/people.py`, `repositories/people.py`, `dependencies.py`, `ui/static/js/people.js` dưới `src/ooad/` |
| UC2 · Sản phẩm | Thêm, sửa, tìm, ẩn và khôi phục. Lưu ảnh và danh sách kích cỡ, đọc lại tồn theo cỡ. Form sửa giữ các trường bị lược khỏi màn hình. Cỡ mới có tồn 0. Cỡ có tồn hoặc có dòng nhập, bán hay lịch sử kho được giữ lại. | `ProductService`, `SqlAlchemyProductRepository`, `product_controller.py`, `products.js` |
| UC3 · Khách hàng | So trùng đồng thời họ tên, điện thoại và địa chỉ. Khi sửa, bỏ qua chính hồ sơ đang chọn. Tìm theo mã, họ tên hoặc số điện thoại. Lịch sử mua chỉ tải khi bấm xem và chỉ lấy đơn đã thanh toán của đúng khách. | `PeopleService.save_customer`, `PeopleRepository.duplicate`, `TradingService.history`, `people.js` |
| UC5 · Nhập hàng | Lập phiếu chờ, giữ số dòng kể cả khi một cặp sản phẩm–cỡ xuất hiện nhiều lần. Xác nhận tăng tồn và ghi lịch sử trong cùng giao dịch. Hủy phiếu chờ giữ nguyên tồn và các dòng hàng. | `TradingService.create_receipt/act_receipt`, `LedgerRepository`, `trades.js` |
| UC6 · Bán hàng | Nhân viên chọn khách, gộp dòng bán trùng sản phẩm–cỡ, lưu giá tại thời điểm lập. Thanh toán kiểm tra số tiền, xác nhận đã nhận và toàn bộ tồn trước khi ghi. Nếu nhiều cỡ thiếu hàng, giao diện nhận danh sách các cỡ thiếu. Đơn chờ có thể hủy. Quản lý được tra cứu và hủy đơn chờ. | `Basket`, `TradingService.create_order/pay/cancel`, `controllers/trading.py`, `trades.js` |
| UC7 · Kho | Tra theo sản phẩm–cỡ, gồm cả sản phẩm ẩn. Đếm thực tế 16 khi sổ đang ghi 17 thì tồn sau lưu là 16. Ghi số trước, số sau, lý do, người và thời điểm. | `Balance`, `TradingService.inventory/adjust`, `LedgerRepository.movement`, `reports.js` |
| UC8 · Báo cáo | Doanh thu, lượng bán theo sản phẩm–cỡ và xếp hạng khách lấy đơn đã thanh toán theo ngày thanh toán và giá đã lưu. Báo cáo tồn lấy số hiện tại, gồm cỡ của sản phẩm ẩn. | `ReportService.revenue/sales/inventory/top_customers`, `reports.js` |

## Cơ sở dữ liệu và các quyết định kỹ thuật

- Migration `0003_rdm` chuyển dữ liệu từ 8 bảng cũ sang 10 bảng vật lý theo RDM. Hai cấu trúc JSON cũ được tách thành `SanPhamKichCo` và `ChiTietPhieuNhap`. Dòng bán, dòng nhập và lịch sử kho đều ràng buộc đúng cặp sản phẩm–kích cỡ. Bảng kỹ thuật `alembic_version` được tính riêng.
- SQLite dùng `INTEGER PRIMARY KEY` 64 bit cho khóa số tự sinh. Cột tiền khai báo `DECIMAL(18,2)` và lưu nguyên theo đơn vị 0,01. Python dùng `Decimal`, giao diện tính tiền theo đơn vị nhỏ nhất. Khi đọc SQL trực tiếp, giá trị lưu 1.555 tương ứng số tiền 15,55.
- Thời điểm sự kiện lưu theo UTC. Bộ lọc ngày và số liệu từng ngày dùng múi giờ cửa hàng UTC+7. Các lần ghi đồng thời được tuần tự hóa bằng giao dịch SQLite. Phiên đăng nhập hiện phục vụ cách chạy một tiến trình trong hướng dẫn.
- SQL đi kèm phục hồi được schema tại revision `0003_rdm`. Dữ liệu cũ không biểu diễn an toàn sẽ làm migration dừng và hoàn tác, gồm cả trường hợp mất tham chiếu, tổng tiền chứng từ sai hoặc số thứ tự dòng không thể giữ khi hạ phiên bản.
- Ba quyết định nghiệp vụ do nhóm xác nhận là khóa trùng khách hàng, trường tìm khách và quy tắc sửa kích cỡ. Giới hạn kỹ thuật của ảnh tải lên là PNG/JPEG, tối đa 2 MiB và 16 triệu điểm ảnh. [Bảng quyết định](CONFLICTS.md) · [Mô hình lưu trữ](../../S2_Nhom06/ChuongTrinh/SourceCode/docs/models.md)

## Kiểm thử đã thực hiện

Chạy trong Python 3.13.9 với các cơ sở dữ liệu SQLite tạm. Bộ kiểm thử sử dụng hai vai trò có thông tin đăng nhập độc lập.

| Lệnh chạy từ SourceCode | Kết quả | Bằng chứng chính |
| --- | --- | --- |
| `python -m ruff check .` | Đạt | Kiểm tra mã và thứ tự import |
| `python -m ruff format --check .` | Đạt | 61 tệp Python |
| `python -m mypy` | Đạt | 48 tệp mã nguồn |
| `python -m pytest --cov=ooad` | 53 bài đạt, độ phủ dòng lệnh 97% | Đăng nhập và phân quyền, quan hệ SQL, nâng/hạ schema có dữ liệu, phục hồi SQL, các ca nghiệp vụ và hoàn tác giao dịch |
| `node tests/browser/smoke.cjs` | Đạt | Chromium chạy JavaScript thật ở 1440×900 và 1366×768. Kiểm tra thêm tràn ngang của màn sản phẩm ở 390×844 |

Kịch bản trình duyệt gửi request tới ứng dụng FastAPI qua ASGI trong máy và đọc, ghi SQLite đã chạy Alembic. Đã thao tác thêm và sửa sản phẩm có ảnh, ẩn/hiện lại, sửa nhân viên và khách hàng, từ chối khi chọn lại trạng thái, nhập và hủy phiếu, kiểm đếm, lập đơn, hủy hộp thoại, thanh toán chuyển khoản, lịch sử mua và cả bốn báo cáo. Trường hợp quên đánh dấu đã nhận tiền giữ đúng phương thức và số tiền để nhân viên sửa.

Các ca tích hợp riêng đã kiểm tra hai lần xác nhận cùng phiếu, thanh toán đồng thời trên cùng tồn, một hoặc nhiều cỡ thiếu hàng, đổi giá sau khi lập đơn, biên ngày thanh toán ở Việt Nam và các nhánh lỗi. Có ca chủ động gây lỗi sau khi tạo hồ sơ nhân viên hoặc trong lúc ghi lịch sử nhập để kiểm tra các thay đổi trước đó được hoàn tác. [Kiểm thử nghiệp vụ](../../S2_Nhom06/ChuongTrinh/SourceCode/tests/integration/test_use_cases.py) · [Kiểm thử migration](../../S2_Nhom06/ChuongTrinh/SourceCode/tests/integration/test_migrations.py) · [Kịch bản Chromium](../../S2_Nhom06/ChuongTrinh/SourceCode/tests/browser/smoke.cjs)

| Ảnh giao diện thực tế | Kích thước |
| --- | --- |
| [Đăng nhập](ui_evidence/login-1440x900.png) · [Danh sách sản phẩm](ui_evidence/san-pham-1440x900.png) · [Lập phiếu nhập](ui_evidence/phieu-nhap-1440x900.png) · [Tồn sau kiểm đếm](ui_evidence/ton-kho-1440x900.png) | 1440×900 |
| [Lập đơn tại quầy](ui_evidence/pos-1366x768.png) · [Thanh toán khi thiếu xác nhận](ui_evidence/thanh-toan-1366x768.png) | 1366×768 |

## Bảng truy vết

| Tệp | Nội dung |
| --- | --- |
| [SCHEMA_MAP.csv](SCHEMA_MAP.csv) · [FIELD_MAP.csv](FIELD_MAP.csv) | 71 cột, kiểu và khóa, thuộc tính ORM, dữ liệu vào/ra, trường giao diện và quy tắc giữ giá trị khi sửa |
| [METHOD_MAP.csv](METHOD_MAP.csv) | 56 chữ ký thuộc 8 lớp, symbol Python thực thi, tham số/kết quả và ca kiểm thử |
| [UC_SD_MAP.csv](UC_SD_MAP.csv) | 27 UC ghép đúng tên sơ đồ. Trang 27 là UC5.4 tra cứu phiếu, trang 28 là UC5.3 hủy phiếu |
| [TRACEABILITY.csv](TRACEABILITY.csv) | 191 bước luồng chính, 92 nhánh thay thế và 5 nhánh lỗi hệ thống còn trong nguồn cũ. Các nhánh cũ được ghi nhận tại tầng xử lý lỗi. Cột bằng chứng phân biệt ca tích hợp liên quan với thao tác UI |

## Phần còn khác hoặc chưa kiểm chứng

| Trạng thái | Phạm vi |
| --- | --- |
| BLOCKED | Các quyết định nghiệp vụ cần để triển khai 27 UC đã được nhóm trả lời. |
| MISSING | Báo cáo Word trong thư mục nộp là bản giữ chỗ. Nguồn đặc tả thực hiện là thân 27 UC trong Google Docs và sơ đồ Drawio. Tên tệp nguồn `S2_Nhom07_Readme.txt` và nhãn nhóm ở tài liệu cài đặt vẫn khác thư mục `S2_Nhom06`. |
| NOT_VERIFIED | Đối chiếu hình thức với bản xuất Figma gồm 127 trạng thái UC và 34 component. Chưa kiểm thử prototype Figma trực tiếp hoặc so từng điểm ảnh ở cả 127 trạng thái. Sáu ảnh trong báo cáo chụp từ chương trình. |
| NOT_VERIFIED | Đã kiểm thử cục bộ qua ASGI và SQLite tạm. Chưa chạy GitHub Actions trên máy chủ, nâng cấp CSDL vận hành của nhóm hoặc xác nhận triển khai qua mạng LAN. |

[Tài liệu cài đặt Word](../../S2_Nhom06/ChuongTrinh/S2_Nhom06_HD_CaiDat.docx) · [README chạy chương trình và kiểm thử](../../S2_Nhom06/ChuongTrinh/SourceCode/README.md)
