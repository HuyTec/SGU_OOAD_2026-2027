# Mô hình lưu trữ Mộc

RDM ở trang 40 của sơ đồ và mục 3.4 của báo cáo có 10 bảng, 71 cột. Tám lớp nghiệp vụ nằm ở trang 39. SQL dùng tên tiếng Việt của RDM, thuộc tính Python dùng tên tiếng Anh.

| Bảng | Lớp SQLAlchemy | Khóa chính |
| --- | --- | --- |
| TaiKhoan | AccountModel | maTaiKhoan |
| NhanVien | EmployeeModel | maNhanVien |
| PhieuNhap | GoodsReceiptModel | maPhieuNhap |
| ChiTietPhieuNhap | ReceiptLineModel | maPhieuNhap, soDong |
| KhachHang | CustomerModel | maKhachHang |
| DonHang | OrderModel | maDonHang |
| ChiTietDonHang | OrderItemModel | maDonHang, maSanPham, kichCo |
| SanPham | ProductModel | maSanPham |
| SanPhamKichCo | ProductSizeModel | maSanPham, kichCo |
| LichSuTonKho | StockMovementModel | maBienDong |

Các dòng nhập, dòng bán và lịch sử kho tham chiếu cặp `(maSanPham, kichCo)` trong `SanPhamKichCo`. Số dòng nhập phân biệt hai lần nhập cùng cỡ trên một phiếu. Dòng bán gộp theo đơn, mã sản phẩm và kích cỡ. Tên đăng nhập và liên kết tài khoản–nhân viên có ràng buộc duy nhất. Khách được kiểm tra trùng theo cả họ tên, số điện thoại và địa chỉ trong transaction.

## Kiểu và giá trị

- Trên SQLite, khóa số tự cấp phát dùng `INTEGER PRIMARY KEY` 64 bit. Các cột tham chiếu số dùng BIGINT. Mã dạng KH001, NV001, PN001, DH001 là định dạng hiển thị của khóa số.
- ORM và API dùng Decimal, DDL công bố DECIMAL(18,2). SQLite lưu số nguyên đơn vị 0,01. Ví dụ 15,55 đồng được ghi là 1555. Truy vấn SQL trực tiếp cần giải mã hai chữ số cuối. Các CHECK xác minh kiểu lưu và giới hạn. Không chuyển tiền qua float.
- DTO, domain và CHECK kiểm soát độ dài, giá trị không âm và trạng thái phù hợp. Ngưỡng cảnh báo mặc định 5. Tồn 0 là Hết hàng. Từ 1 đến ngưỡng là Sắp hết. Cao hơn ngưỡng là Còn hàng.
- Các cột người và thời điểm xác nhận, thanh toán hoặc hủy để NULL tới khi phát sinh. Lịch sử điều chỉnh lưu số trước, số sau và lý do. Hình sản phẩm lưu đường dẫn tối đa 500 ký tự.

## Nâng cấp và khôi phục

Migration `0003_rdm` tách tồn JSON theo cỡ và các dòng nhập JSON của phiên bản cũ. Mỗi dòng nhập được đánh số theo vị trí cũ. Kiểm tra khóa, độ dài và độ chính xác trong cùng transaction. Hạ cấp dừng nếu dữ liệu vượt khả năng biểu diễn của schema cũ. Bản SQL đóng gói khôi phục trực tiếp tại revision `0003_rdm`.

Chi tiết tên thuộc tính, kiểu, dữ liệu có thể để trống, mặc định và ràng buộc từng cột nằm trong [SCHEMA_MAP](../../../../outputs/claude_handoff/SCHEMA_MAP.csv). Các trường trên form, người ghi và giá trị suy ra nằm trong [FIELD_MAP](../../../../outputs/claude_handoff/FIELD_MAP.csv).
