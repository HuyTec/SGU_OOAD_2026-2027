# Tám model nghiệp vụ

Model nằm trong `src/ooad/models/`, dựa trên bản
`Quản Lý sản phẩm-Class - Entity theo SD.drawio.png` trong Downloads.
Tên tiếng Anh tuân theo quy ước repo; dữ liệu trạng thái giữ giá trị trong sơ đồ.

| Class trong sơ đồ | ORM class | Bảng | Khóa chính |
| --- | --- | --- | --- |
| TaiKhoan | AccountModel | accounts | id |
| NhanVien | EmployeeModel | employees | id |
| KhachHang | CustomerModel | customers | id |
| SanPham | ProductModel | products | code (chuỗi) |
| PhieuNhap | GoodsReceiptModel | goods_receipts | id |
| DonHang | OrderModel | orders | id |
| ChiTietDonHang | OrderItemModel | order_items | order_id + product_code + size |
| LichSuTonKho | StockMovementModel | stock_movements | id |

Các id là số nguyên tự tăng. Các cột FK khai báo trực tiếp bằng `ForeignKey`;
SQLite được bật kiểm tra FK trên mỗi connection. `Mapped[T | None]` là cột cho phép NULL.
Không thêm lớp Quản lý: vai trò nằm trong AccountModel, hồ sơ nằm trong EmployeeModel.

Quan hệ chính:

- Tài khoản tham chiếu nhân viên qua `employee_id` UNIQUE. Một hồ sơ có tối đa một tài khoản.
  Service thêm nhân viên sau này phải tạo cả hồ sơ và tài khoản trong cùng transaction.
- Phiếu nhập tham chiếu người lập và người xác nhận.
- Đơn hàng tham chiếu khách hàng, người lập, người thanh toán và người hủy.
- Chi tiết đơn hàng tham chiếu đơn hàng và sản phẩm; giá bán được lưu riêng tại lúc lập đơn.
- Lịch sử tồn kho tham chiếu sản phẩm, người thực hiện và chứng từ nguồn.
  NHAP phải gắn phiếu nhập, BAN phải gắn đơn hàng; DIEU_CHINH không gắn chứng từ và có lý do.

Tiền dùng Decimal/Numeric(14, 2). `password_hash` chỉ chứa hash, không chứa mật khẩu gốc.
Các field thanh toán/hủy/xác nhận để NULL trước khi phát sinh thao tác tương ứng.
Model không tự xóa dây chuyền chứng từ hoặc tự tăng/giảm tồn khi thêm một đơn hàng.

Để giữ đúng tám lớp trong sơ đồ:

- `ProductModel.stock_by_size` là JSON map, ví dụ `{"S": 3, "M": 8}`.
  MutableDict nhận thay đổi trực tiếp như `product.stock_by_size["M"] = 7`.
- `GoodsReceiptModel.lines` là JSON list có cấu trúc ReceiptLine (TypedDict, không phải ORM class).
  Mỗi dòng có product_code, size, quantity, unit_price, line_total. Tiền trong JSON dùng chuỗi
  như `"100000.00"` để chuyển sang Decimal chính xác. Khi sửa dòng, gán lại toàn bộ `lines`;
  SQLAlchemy JSON không theo dõi thay đổi lồng nhau tại chỗ.
- Mã sản phẩm trong JSON là tham chiếu logic; database không áp dụng FK cho từng phần tử JSON.
  Service nhập hàng phải kiểm tra sản phẩm/kích cỡ, số lượng dương và tính tổng trước khi lưu.
  Nếu cần chuẩn hóa các dòng nhập thành bảng riêng sau này, phải bổ sung lớp thứ chín.

Đây là model cơ bản. Kiểm tra chuyển trạng thái, người được phép thao tác, đơn có ít nhất
một dòng, kích cỡ hợp lệ, tồn không âm trong JSON và tính nhất quán tổng tiền thuộc Service
khi triển khai UC. Các phương thức truy vấn trên sơ đồ sẽ được triển khai ở Repository,
điều phối nghiệp vụ ở Service theo kiến trúc đã chọn; không thêm các method giả vào ORM.

Migration `0002_business_models` bổ sung bảy bảng và mở rộng bảng products, giữ sản phẩm cũ.
Các cột phân loại/đơn vị/mô tả/ảnh mặc định rỗng để API sản phẩm mẫu tiếp tục chạy;
DTO/Service sản phẩm hiện chỉ xử lý code, name, price và is_visible.

Chạy migration khi muốn cập nhật database local:

```powershell
.venv\Scripts\alembic.exe upgrade head
```
