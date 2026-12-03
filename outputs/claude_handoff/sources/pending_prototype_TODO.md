# Công việc prototype còn lại — CHƯA ÁP DỤNG

Trạng thái: Figma đã chạm hạn mức công cụ gói Starter. Các file dưới đây chỉ là kế hoạch cục bộ; chưa nối prototype và chưa chứng minh các luồng hoạt động.

1. Xử lý `pending-last-corrections.js` trước khi nối các nhánh bị ảnh hưởng. Script này chưa chạy: chưa có các frame kết quả quản lý không tìm thấy / sau hủy, hoặc checkbox chuyển khoản chưa xác nhận. Không đưa tên đích chưa tồn tại vào `pending-wire-prototype.js`.
2. Kiểm tra ngữ cảnh POS: từ đơn trống không được chọn Trầu bà/khách hàng rồi tự sinh thêm dòng Kim tiền; thêm lại SP001 trong giỏ phải gộp, không làm mất dòng khác. Các nguồn bị gỡ liên kết đã được loại theo `removed`; các ngữ cảnh chưa sửa phải xem là TODO.
3. Tra cứu không kết quả của Quản lý phải giữ vai trò Quản lý; quay về danh sách sau hủy đơn phải giữ trạng thái Đã hủy. Hiện một số điểm đã được tạm nối về cùng màn hình an toàn thay vì nhánh hoàn chỉnh; cần kiểm tra lại sau khi áp dụng corrections.
4. Toggle xác nhận nhận tiền của Chuyển khoản phải giữ phương thức và số tiền Chuyển khoản. Frame sửa riêng chưa được tạo.
5. Chạy `pending-wire-prototype.js` qua `use_figma` sau khi có quota; có thể đặt `APPLY = false` để kiểm tra trước. Xem `skipped` và `failed`, xử lý nguồn bảng cũ đã bị replace và các node không còn tồn tại. Sau đó kiểm tra trực quan và chạy thử từng luồng; chỉ cập nhật `prototypeWired` sau khi xác nhận kết quả thực tế.

Kế hoạch wire hiện có 452 liên kết tĩnh sau hợp nhất 509 bản ghi nguồn và loại 30 bản ghi có source đã gỡ; sidebar được phân vai và nối động khi chạy. Đây là số kế hoạch, không phải số reaction đã ghi lên Figma.

