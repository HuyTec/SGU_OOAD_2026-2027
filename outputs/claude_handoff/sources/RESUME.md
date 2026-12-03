# Tiếp tục thiết kế Figma Mộc

File: https://www.figma.com/design/yP9ma6PoT53guE31eaGc7H

## Trạng thái thực tế

- Đã tạo 127 frame giao diện/trạng thái UC1–UC8 và 11 frame tài liệu/kịch bản; đây là snapshot mẫu cố định.
- Đã tạo component dùng chung, tokens màu/khoảng cách và text styles. Giao diện là các node Figma có thể chỉnh sửa, không phải ảnh chụp toàn màn hình.
- Đã đối chiếu Google Doc và 40 trang drawio hiện hành. Xem `source-audit.md`.
- Đã xem ảnh màn hình danh sách sản phẩm và POS 1440 × 900. Chưa kiểm tra trực quan toàn bộ bộ màn hình, bản 1366 × 768 và kết quả sau các bản sửa cuối.
- **Chưa gán reactions prototype.** Các `links` trong JSON chỉ là kế hoạch cần áp dụng.
- Figma MCP trả lỗi hết lượt gọi trên Starter plan. Không gọi vòng qua công cụ khác để vượt hạn mức.

## Thứ tự tiếp tục

1. Đọc `state-final.json` để lấy file/session, ID frame, component và token. Không tạo lại file hoặc frame đã có.
2. Khi hạn mức cho phép, đọc lại canvas đúng các frame liên quan trước khi sửa. `pending-last-corrections.js` đã chuẩn bị nhưng chưa chạy; xác nhận trạng thái trước khi áp dụng.
3. Sửa các lỗi ngữ cảnh còn mở trong phần dưới, sau đó nối prototype từ `pending-wire-prototype.js`. Script này cần chạy **sau** các sửa cuối, bổ sung ID frame mới vào map và cập nhật link nếu có.
4. Đọc lại số lượng node, font Inter, instance/component/token bindings; kiểm tra liên kết không có đích thiếu. Kiểm tra màn hình 1366 × 768 và các form/dialog/report bằng ảnh.
5. Chỉ báo hoàn tất khi prototype đã nối và kiểm tra cuối đạt yêu cầu.

## Điểm còn phải xử lý

- Từ POS trống, card Trầu bà hoặc chọn khách đang dẫn sang giỏ hai dòng; cần giữ ngữ cảnh hoặc giới hạn điểm click của kịch bản cố định. Không được tự sinh dòng sản phẩm.
- `pending-last-corrections.js` đề xuất tài khoản/khách mẫu có sẵn ở POS, bỏ điểm click không bảo toàn ngữ cảnh, bổ sung kết quả tìm kiếm rỗng và danh sách sau hủy cho Quản lý.
- Checkbox trong thanh toán Chuyển khoản cần trạng thái chưa xác nhận riêng để không đổi sang Tiền mặt.
- Nút tra cứu đơn của Quản lý và nút về danh sách sau hủy đã được dự kiến self-loop tạm thời; cần thay bằng các frame đúng trạng thái do bản sửa cuối tạo.
- Những dòng mẫu không có luồng được nối có thể chỉ trình bày, nhưng không được liên kết sang hồ sơ của bản ghi khác.
- Tiếp tục kiểm tra sample data khi điều hướng sau thao tác. Các kịch bản thay thế DH002/DH003 và kiểm đếm tồn độc lập với chuỗi PN001 → DH001; không cộng vào báo cáo DH001.

## Nguồn và quyết định

- Google Doc: https://docs.google.com/document/d/1XjZgLwo5h3Ra3D24EJxc-R2mT2f2yZ_g-wvIvkS8ck4/edit
- Drawio: https://drive.google.com/file/d/1R7Q6IujHpCeXbb_Lzk7DQH_iWlkxX-JS/view
- User đã cho phép đọc hai nguồn bằng remote workbench Composio. Việc chặn tự động trước đó đã được giải quyết bằng sự đồng ý này.
- User yêu cầu dùng subagent cho các công việc độc lập.
- Skill `i-have-adhd` đã có sẵn; không cài trùng/ghi đè. Chỉ kích hoạt khi được gọi rõ ràng.
