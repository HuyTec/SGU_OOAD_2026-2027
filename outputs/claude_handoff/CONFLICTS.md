# Đối chiếu ngày 03/12/2026

Bản nguồn main `1cd574b`. Thân 27 UC trong Docs đối chiếu với bản trích xuất. Sơ đồ live 22:07 (UTC+7) giữ các lớp, RDM và các thông điệp. Trang UC7.1 đã bỏ ghi chú cuối, quy tắc sản phẩm ẩn và ngưỡng vẫn nằm trong thân UC. Giao diện dùng PNG trong Figma_Export.

|Điểm cần quyết định|Nguồn|Quyết định|
|---|---|---|
|Trùng khách hàng|UC3.1/3.2 thiếu trường so sánh|Người dùng xác nhận so cả họ tên, SĐT và địa chỉ. Khi sửa loại chính bản ghi đang chọn.|
|Tìm khách|UC3.3 và placeholder Figma|Người dùng xác nhận mã, họ tên, SĐT.|
|Kích cỡ|UC2.3 và form sửa|Cho thêm kích cỡ với tồn 0. Chỉ bỏ khi tồn 0 và chưa phát sinh tham chiếu dòng nhập, bán, lịch sử.|
|Tồn ở POS|UC6.1_ThieuTon, UC6.2|Kiểm đủ toàn bộ giỏ khi thanh toán.|
|Kiểm đếm|UC7.2_XacNhan, UC7.2|Lưu trực tiếp từ form, ghi lịch sử trong cùng giao dịch.|
|Lịch sử khách và bộ lọc|UC3_ChiTiet, UC4.4, UC5.4, UC7.1|Có thao tác Xem lịch sử mua và Tìm kiếm.|
|Kiểu tiền|SQLite và RDM DECIMAL(18,2)|Tên và khai báo theo RDM. SQLite lưu số nguyên đơn vị 0,01. Migration chuyển đổi dữ liệu và kiểm tra tính biểu diễn.|
|Thời gian|Khoảng ngày UC6/8|Lưu UTC, dùng ngày tại cửa hàng UTC+7. Khoảng đóng theo ngày, nửa mở theo thời điểm.|
|Giới hạn dữ liệu|RDM và màn hình mẫu|Độ dài theo RDM. Mã hiển thị NV/KH/PN/DH là định dạng của khóa số. Mật khẩu băm. Không suy ra quy tắc duy nhất từ dấu sao.|
|Form sửa UC2.3|UC2_Sua.png và đầy đủ trường SanPham trong RDM|Sửa thông tin và kích cỡ theo quyết định nhóm. Khi form bỏ qua ảnh hoặc ngưỡng thì giữ giá trị đang lưu.|
|Tra cứu và hủy phiếu|Trang 27 và 28 Drawio xếp khác thứ tự đánh số UC|Đối chiếu bằng tên và các thông điệp. UC5.3 nằm ở trang 28, UC5.4 ở trang 27.|
|Lỗi kỹ thuật|Thân UC4.1 đến UC4.4 còn 5 nhánh runtime cũ|Theo chỉ dẫn đã chốt, bắt lỗi và hoàn tác ở backend. Bảng truy vết chỉ rõ 5 nhánh nguồn cũ.|
|Tên nhóm và báo cáo nộp|Thư mục S2_Nhom06, tên tệp/nhãn S2_Nhom07 và bản Word giữ chỗ|Giữ nguyên nhận diện và báo cáo học thuật theo chỉ dẫn bàn giao. Tài liệu cài đặt chỉ cập nhật các bước chạy chương trình.|
