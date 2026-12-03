# Kết quả đối chiếu trước khi viết prompt

Ngày kiểm tra: 03/12/2026. Chỉ tạo bộ nguồn/prompt trong `outputs/claude_handoff`; không chỉnh nghiệp vụ,
schema, migration hay giao diện của chương trình.

## Những phần đã kiểm tra

- Cấu trúc application root, AGENTS/CLAUDE, cấu hình stack, source Python/UI, ORM/DTO/Repository/Service và migration hiện tại.
- Báo cáo Google Docs live: 2.271 đoạn trả về, các mục Chương 2, 3.2, 3.4, 3.5 và các luồng thay thế liên quan.
- Drawio live 40 trang: 27 SD ở trang 12–38, 8 lớp/56 phương thức ở trang 39 và 10 bảng ở trang 40.
- Quy tắc Sequence Diagram người dùng cung cấp: BCE là mô hình phân tích, Entity không đồng nghĩa bảng SQL;
  lifeline có thể được gộp/tách khi thiết kế chi tiết có giải thích.
- ZIP Figma người dùng gửi: 161 PNG, gồm 127 ảnh UC và 34 component. Đã xem 19 contact sheet bao phủ 127 ảnh UC.
- Bộ test thực tế tại application root: **27 passed**. Mypy: **30 source files**, không lỗi.
- Ruff hiện có **1 lỗi I001** và **1 file chưa format** ở `khoi_tao_database.py` (import order/blank line).
  Chưa sửa trong lượt audit này. Lần chạy đầu trong sandbox không ghi được cache; kết quả nêu trên lấy từ lần chạy không dùng Ruff cache và dùng mypy cache tại handoff root.

27 test hiện có xác minh skeleton, một phần ràng buộc ORM và migration; chưa phải kiểm thử đủ 27 UC.

## 1. Cần thống nhất schema trước khi triển khai đầy đủ

**8 lớp nghiệp vụ và 10 bảng dữ liệu là hai mức thiết kế khác nhau, không mâu thuẫn về số lượng.**
Sai lệch nằm ở việc skeleton hiện dùng 8 bảng và hai cột JSON thay cho cấu trúc 10 bảng trong RDM hiện hành.

| Nội dung | RDM/Docs hiện hành | Skeleton hiện tại |
| --- | --- | --- |
| Tồn theo kích cỡ | SanPhamKichCo, PK (maSanPham, kichCo), soLuongTon | products.stock_by_size JSON |
| Dòng nhập | ChiTietPhieuNhap, PK (maPhieuNhap, soDong) | goods_receipts.lines JSON, không có soDong trong TypedDict |
| FK kích cỡ | Cặp (maSanPham, kichCo) tham chiếu SanPhamKichCo trong dòng nhập, dòng bán và lịch sử | Chỉ FK product_code → products.code; không ràng buộc cặp sản phẩm/kích cỡ |
| Tiền | DECIMAL(18,2) | Numeric(14,2) trong các ORM liên quan và DTO sản phẩm |
| Mã sản phẩm | VARCHAR(30) | String(64), DTO/domain tối đa 64 |
| Tên sản phẩm | VARCHAR(150) | String(200), DTO/domain tối đa 200 |
| Đơn vị tính | VARCHAR(30) | String(50) |
| Ảnh sản phẩm | VARCHAR(500) | String(1000) |
| Tên đăng nhập | VARCHAR(100) | String(64) |
| Họ tên NV/KH | VARCHAR(150) | String(200) |
| Địa chỉ KH | VARCHAR(255) | String(500) |
| ID định danh số | BIGINT | Integer mặc định của SQLAlchemy; cần khai báo/mapping dialect có chủ đích |
| Tên bảng/cột SQL | TaiKhoan, NhanVien, maTaiKhoan... | accounts, employees, id...; chưa có mapping vật lý theo tên RDM |

Nguồn: Docs 3.4.2–3.4.3; drawio trang 40; `src/ooad/models/`; `dto/product_dto.py`; SQL đi kèm.
Tài liệu `docs/models.md` vẫn mô tả phương án JSON cũ. Không được dùng tài liệu skeleton này để phủ nhận RDM.
SQLite không tự bảo đảm độ dài VARCHAR và precision/scale theo cách một số hệ SQL khác thực thi;
cần nêu rõ cơ chế kiểm soát và kiểm thử, không chỉ khai báo Numeric rồi tuyên bố đã đạt mọi ràng buộc.

## 2. API/domain sản phẩm mới là ví dụ kiến trúc

ProductCreateDTO nhận code, name, price. Domain Product chỉ có code, name, price, is_visible.
Các trường loại/đơn vị/mô tả/ảnh/ngưỡng/kích cỡ chưa đi xuyên qua Controller–DTO–Service–Repository.
Repository mapping đọc lại cũng chỉ trả bốn trường. Không thể đánh dấu UC2 hoàn thành chỉ vì bảng ORM có cột.
Các phương thức còn lại phải được ánh xạ với toàn bộ danh mục 56 phương thức; không ép truy vấn SQL vào domain.
Repository.add hiện commit riêng; cần thiết kế lại ranh giới transaction cho luồng nhiều bảng trước khi tái sử dụng nó cho giao dịch.

## 3. Phân quyền phải bám Chương 2 và Actor của từng UC

| Nhóm | Quản lý | Nhân viên |
| --- | --- | --- |
| UC2 | Thêm, sửa, ẩn/khôi phục, tra cứu | Tra cứu |
| UC3 | Thêm, cập nhật, tra cứu, lịch sử mua | Thêm, tra cứu, lịch sử mua |
| UC4 | Thêm/sửa/tra cứu nhân viên, đổi trạng thái tài khoản Nhân viên | Không có quyền |
| UC5 | Lập, xác nhận, hủy phiếu chờ, tra cứu | Chỉ tra cứu |
| UC6 | Tra cứu, hủy đơn chờ | Lập, thanh toán, tra cứu, hủy đơn chờ |
| UC7 | Tra cứu, điều chỉnh | Không có menu; xem tồn qua UC2 |
| UC8 | Toàn bộ | Không có quyền |

Nguồn: Docs 2.1.1, 2.1.2.2, 2.1.3, 2.1.5 và Actor của các UC.
Không suy rộng quyền Quản lý từ tên gọi, sơ đồ kế thừa Actor hoặc việc ẩn/hiện nút.
Header/nhãn chức vụ trong PNG không là nguồn xác thực. Vai trò lấy từ tài khoản phía server.

## 4. Các sai lệch Figma cần xử lý theo đặc tả khi code

| Ảnh / phạm vi | Quan sát từ bản xuất | Cách xử lý theo nguồn nghiệp vụ |
| --- | --- | --- |
| UC6.1_ThieuTon.png | Báo hết hàng và không thể thêm số lượng khi đang chọn sản phẩm lập đơn | UC6.1 kiểm tra dữ liệu/SP-size/hiển thị; kiểm tra đủ tồn ở UC6.2. Không biến ảnh này thành rule chặn lập đơn khi thiếu tồn. Nếu muốn thêm rule phải được sửa/chốt trong đặc tả trước. |
| UC7.2_XacNhan.png | Thêm bước hộp thoại xác nhận điều chỉnh tồn | UC7.2 bước 4 Lưu → 5 kiểm tra → 6 cập nhật → 7 lịch sử. Không tự thêm bước bắt buộc Xác nhận theo riêng PNG. |
| Các danh sách UC4.4, UC5.4, UC7.1 | Có input/filter nhưng nhiều frame không thấy nút Tìm kiếm/Tra cứu riêng | Bổ sung thao tác kích hoạt rõ theo bước SD; không tự thực hiện ghi dữ liệu hoặc tự đổi luồng chỉ vì nhập ký tự. |
| UC3_ChiTiet.png, UC3_ChiTiet_NhanVien.png | Lịch sử mua được trình bày cùng hồ sơ, không thấy thao tác “Xem lịch sử mua” riêng | Có thể giữ panel/tab, nhưng cần thể hiện action UC3.4 bước 3 và chỉ lấy đơn Đã thanh toán của khách đã chọn. |
| UC2_Sua.png | Form sửa không hiển thị tất cả thuộc tính, trong khi form thêm có ảnh/kích cỡ | Lập FIELD_MAP trước khi code; không âm thầm làm mất ảnh, mô tả, ngưỡng hoặc kích cỡ khi submit form chỉ sửa một phần. Chính sách sửa kích cỡ/thuộc tính chưa chốt phải làm rõ. |
| UC4.4_TraCuu/TatCa/SauThem | Có dòng NV001 mang chức vụ Quản lý | Backend UC4.4 lọc tài khoản vai trò Nhân viên theo SD. Không suy vai trò từ cột chức vụ và không cho UC4.2 đổi trạng thái tài khoản Quản lý. |
| POS, đơn và báo cáo | Dùng dữ liệu cố định KH001, SP001, DH001... và các nhánh 300k/390k/540k | Cài đặt phải dùng dữ liệu thật; không tự chọn KH001, tự sinh dòng hàng hoặc seed mọi nhánh mâu thuẫn vào cùng một chứng từ. |
| UC6.2 chuyển khoản | Có phương thức, tiền nhận, checkbox; ảnh lỗi checkbox hiện có dùng tiền mặt | Khi triển khai, bỏ/chọn checkbox phải giữ đúng phương thức và tiền đã nhập; rule xác nhận áp dụng cả tiền mặt lẫn chuyển khoản. |

Đã xem phong cách chung và phân vai sidebar trong 127 ảnh; chưa có prototype tương tác để kiểm thử bằng click.
PNG không chứa reactions; file `pending-wire-prototype.js` là kế hoạch, không là bằng chứng điều hướng đã chạy.

## 5. Một số nội dung chưa được nguồn quy định đủ

- UC3 yêu cầu kiểm tra trùng nhưng chưa nêu bộ trường xác định trùng. Không tự đặt UNIQUE cho số điện thoại/email khách hàng.
- UC3.3 ghi “nhập thông tin tìm kiếm”; placeholder mã/tên/SĐT trong Figma không tự trở thành quy tắc truy vấn đã được đặc tả.
- Required/regex cụ thể của mọi trường SP/KH, độ dài tối thiểu mật khẩu và các chính sách sửa kích cỡ chưa được xác định đầy đủ.
- Regex ASCII của mã sản phẩm trong domain/DTO skeleton là lựa chọn của ví dụ ban đầu; RDM chỉ quy định VARCHAR(30).
  Không tự coi mọi validation cũ trong skeleton là quy tắc đã được Chương 2 phê duyệt.
- Figma dùng mã hiển thị NV001/KH001/PN001/DH001 trong khi RDM dùng BIGINT. Cần mapping hiển thị riêng hoặc chốt quy ước; không đổi PK SQL thành VARCHAR theo ảnh.
- Vị trí cắt ngày giờ, múi giờ và cách biểu diễn khoảng ngày cần thống nhất kỹ thuật khi làm báo cáo; không được tùy ý dùng thời điểm lập đơn thay thời điểm thanh toán.

Đây là các câu hỏi cụ thể cho phần triển khai liên quan, không phải lý do dừng toàn bộ những UC độc lập đã đủ nguồn.

## 6. Nguồn cũ cần loại khỏi quyết định triển khai

- Mục lục báo cáo còn mã UC0–UC6, PIN, in hóa đơn và chức năng cũ; dùng thân đặc tả UC1–UC8 hiện hành.
- Báo cáo trong thư mục nộp là placeholder trắng. Nguồn nghiệp vụ là Docs live và bản chụp text trong handoff.
- UC4.1/2/3/4 trong Docs và SD4.2 vẫn còn nhánh runtime người dùng đã yêu cầu bỏ.
  Chỉ dẫn trực tiếp đã chốt được ưu tiên: không hồi sinh các nhánh này trong UC/SD/UI.
  Backend vẫn phải bắt lỗi phù hợp, rollback và không báo thành công sai.
- Các sơ đồ có nhiều edge đặt theo tọa độ, source/target trống. Điều này không tự chứng minh sơ đồ sai;
  cần xem bản render và ngữ cảnh khi quyết định thứ tự/hướng gọi, không suy từ thứ tự cell.
- Figma live chưa đọc lại được do quota Starter; việc đối chiếu hình thức trong audit dựa trên ZIP người dùng vừa cung cấp.

## 7. Kết luận dùng cho prompt

Có đủ nguồn để lập prompt triển khai có truy vết. Chưa đủ cơ sở để tuyên bố mọi tài liệu/code/Figma đã khớp.
Prompt phải giữ riêng hợp đồng nghiệp vụ, hợp đồng lớp, hợp đồng lưu trữ và giao diện; xử lý các điểm lệch có nguồn,
không lấy sự nhất quán giữa ORM cũ với SQL cũ làm bằng chứng chúng đúng RDM.

