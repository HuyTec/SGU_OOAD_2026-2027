# Kiến trúc ứng dụng Mộc

FastAPI phục vụ các trang Jinja2 và API JSON từ cùng một tiến trình. Giao diện dùng JavaScript để gửi biểu mẫu, giữ giỏ hàng và hiển thị kết quả. Cả giao diện và người gọi API đi qua cùng controller, DTO và service.

| Thành phần | Trách nhiệm |
| --- | --- |
| `controllers/`, `dto/` | Kiểm tra vai trò, phân tích dữ liệu nhập, định dạng dữ liệu trả về. |
| `services/people.py`, `product_service.py` | Đăng nhập, hồ sơ nhân viên, khách hàng và danh mục sản phẩm. |
| `services/trading.py` | Điều phối chứng từ, kiểm đủ tất cả các dòng và ghi lịch sử trong giao dịch. |
| `services/reports.py` | Tổng hợp doanh thu, số lượng bán, cảnh báo tồn và thứ hạng khách hàng. |
| `domain/` | Giá tiền, dòng hàng, giỏ hàng, số dư và hợp đồng truy cập dữ liệu. |
| `repositories/`, `models/` | Chuyển đổi thực thể với SQLAlchemy, quản lý bản ghi và khóa ngoại. |
| `dependencies.py` | Tạo Session, kết nối các tầng và kết thúc giao dịch trước khi gửi phản hồi. |

## Phiên và quyền

Đăng nhập thành công tạo một mã phiên ngẫu nhiên trong cookie HttpOnly. Máy chủ kiểm tra trạng thái tài khoản trên từng yêu cầu. Vô hiệu hóa tài khoản thu hồi các phiên của nhân viên. Phiên nằm trong bộ nhớ của một tiến trình, thời hạn 12 giờ. Sau khi khởi động lại ứng dụng, người dùng đăng nhập lại. Người thực hiện và thời điểm phát sinh lấy từ máy chủ.

## Chứng từ và giao dịch

Các yêu cầu ghi lấy quyền ghi của SQLite khi bắt đầu bằng `BEGIN IMMEDIATE`. Lập phiếu hoặc đơn chỉ lưu chứng từ chờ. Xác nhận nhập hàng kiểm tra dòng, cập nhật tồn, ghi biến động rồi ghi trạng thái và người xác nhận. Thanh toán kiểm tra thông tin tiền, kiểm đủ tất cả các dòng, cập nhật tồn, ghi biến động rồi ghi thông tin thanh toán. Mỗi yêu cầu dùng một transaction. Nếu có lỗi ở bất kỳ bước nào, dữ liệu đã ghi trong yêu cầu được hoàn tác.

Mỗi dòng bán lưu đơn giá tại thời điểm lập. Báo cáo theo ngày thanh toán dùng số lượng và đơn giá đã lưu. Thời điểm lưu theo UTC, còn ngày giao dịch hiển thị theo UTC+7. UI và DTO giữ tiền ở dạng số thập phân chính xác.

## Truy vết

Tên phương thức trong Class Diagram được đối chiếu với hàm thực thi và phép chiếu dữ liệu trong [METHOD_MAP](../../../../outputs/claude_handoff/METHOD_MAP.csv). [Bảng UC và SD](../../../../outputs/claude_handoff/UC_SD_MAP.csv) liên kết đoạn đặc tả, trang sơ đồ, frame và bài kiểm thử.
