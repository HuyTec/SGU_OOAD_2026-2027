# Đối chiếu nguồn cho thiết kế Mộc Desktop

Nguồn đã đọc ngày 03/12/2026:

- Google Doc **PTTKHDT**: https://docs.google.com/document/d/1XjZgLwo5h3Ra3D24EJxc-R2mT2f2yZ_g-wvIvkS8ck4/edit
- **Quản Lý sản phẩm.drawio**, 40 trang: https://drive.google.com/file/d/1R7Q6IujHpCeXbb_Lzk7DQH_iWlkxX-JS/view
- Yêu cầu giao diện người dùng đính kèm trong chat. Khi mâu thuẫn, ưu tiên chỉ dẫn trực tiếp của người dùng, Chương 2 cho phạm vi/phân quyền, thân đặc tả và SD hiện hành cho thứ tự xử lý.

## 1. Phân quyền

| Nhóm | Quản lý | Nhân viên |
|---|---|---|
| UC2 sản phẩm | Thêm, sửa, ẩn/khôi phục, tra cứu | Tra cứu sản phẩm và tồn theo kích cỡ |
| UC3 khách hàng | Thêm, sửa, tra cứu, lịch sử mua | Thêm, tra cứu, lịch sử mua; không sửa |
| UC4 nhân viên | Toàn bộ | Không có menu |
| UC5 nhập hàng | Lập, xác nhận, hủy, tra cứu | Chỉ danh sách, tìm kiếm, lọc, chi tiết |
| UC6 đơn hàng | Tra cứu, hủy Chờ thanh toán | Lập, thanh toán, tra cứu, hủy Chờ thanh toán |
| UC7 tồn kho | Tra cứu, điều chỉnh | Không có menu; xem tồn qua sản phẩm |
| UC8 báo cáo | Toàn bộ | Không có menu |

Nguồn: Chương 2, mục 2.1.1.2–2.1.1.8, bảng 2.1.2.2, bảng vai trò 2.1.3, giới hạn 2.1.5; Chương 4 mục 4.1.1–4.1.8. UC6.1 và UC6.2 ghi Actor và tiền điều kiện chỉ **Nhân viên**, không suy rộng quyền Quản lý.

## 2. UC1 — Đăng nhập

Mã UC1. Tên đăng nhập, mật khẩu, Đăng nhập. Đặc tả bước 1–2 mở giao diện; bước 3 nhập/bấm; bước 4 kiểm tra dữ liệu và tài khoản; bước 5 kiểm tra trạng thái; bước 6 mở giao diện theo vai trò. Nhánh 5.1 sai tên/mật khẩu và 5.2 tài khoản ngưng hoạt động đều kết thúc lượt xử lý. Brief yêu cầu thêm trạng thái thiếu dữ liệu bắt buộc.

SD: trang `SD - UC1`, boundary **Giao diện đăng nhập**, chuyển **giao diện theo vai trò**.

## 3. UC2 — Sản phẩm

- UC2.1 Thêm sản phẩm: bước 1–2 mở form, 3 nhập, 4 Lưu, 5 kiểm tra, 6 lưu, 7 báo thành công/cập nhật danh sách. Nhánh 4.1 Hủy về danh sách không lưu; 5.1 thông tin không hợp lệ; 5.2 trùng mã không lưu. SD có thao tác **Lưu sản phẩm và kích cỡ**. Tạo mới không tăng tồn.
- UC2.2 Thay đổi trạng thái hiển thị: bước 1–2 chọn/xem trạng thái, 3 chọn Ẩn hoặc Hiển thị lại, 4 yêu cầu xác nhận, 5 Xác nhận, 6 đổi, 7 cập nhật danh sách. Nhánh Hủy giữ trạng thái/về danh sách. Không xóa vĩnh viễn.
- UC2.3 Sửa: bước 1–4 xem sản phẩm/mở form sửa, 5 chỉnh, 6 Lưu, 7 kiểm tra, 8 lưu, 9 báo/cập nhật. Hủy hoặc dữ liệu không hợp lệ không lưu. Không sửa tồn như một phần form thông tin.
- UC2.4 Tra cứu: bước 1–2 mở danh sách, 3 nhập **mã/tên hoặc chọn loại**, 4 kết quả, 5 chọn sản phẩm, 6 chi tiết và tồn từng kích cỡ. Chọn trực tiếp từ danh sách hợp lệ. Không kết quả: danh sách trống và “Không tìm thấy sản phẩm phù hợp”. Không thấy đặc tả bộ lọc hiển thị trong UC này.

Trường mô hình: mã (VARCHAR30), tên (150), loại (100), đơn vị tính (30), **giá bán hiện tại theo sản phẩm**, mô tả, hình ảnh (500), hiển thị, ngưỡng cảnh báo. `SanPhamKichCo` chỉ có mã SP, kích cỡ, tồn; **không giá theo kích cỡ**. Giá trong đơn là snapshot tại lập đơn.

Ngưỡng cảnh báo mỗi sản phẩm mặc định **5**, áp từng kích cỡ: tồn=0 Hết hàng; 0<tồn<=ngưỡng Sắp hết; tồn>ngưỡng Còn hàng. Sản phẩm Ẩn không chọn bán mới, vẫn giữ tồn và lịch sử/chứng từ.

SD: ` SD-UC2.1`, `SD-UC2.2`, `SD-UC2.3`, `SD-UC2.4`; boundary **Giao diện quản lý sản phẩm**.

## 4. UC3 — Khách hàng

- UC3.1 Thêm hồ sơ: 1–2 mở form, 3 nhập, 4 Lưu, 5 kiểm tra hợp lệ và trùng, 6 lưu, 7 thông báo/cập nhật. 4.1 Hủy về danh sách không lưu; 5.1 sai dữ liệu; 5.2 “Khách hàng đã tồn tại trong hệ thống”.
- UC3.2 Cập nhật: chỉ Quản lý. 1–2 chọn/xem khách, 3–4 chọn cập nhật/mở form, 5 chỉnh, 6 Lưu, 7 kiểm tra hợp lệ/trùng, 8 lưu, 9 báo/cập nhật. Nhánh 7.2: **“Thông tin trùng với hồ sơ khách hàng khác”**. Hủy và lỗi không lưu.
- UC3.3 Tra cứu: 1–2 mở danh sách; 3 **nhập thông tin tìm kiếm khách hàng**; 4 danh sách phù hợp; 5 chọn; 6 chi tiết. Đặc tả và SD không chốt cụ thể search field mã/tên/SĐT hay bộ lọc khác. Không kết quả: “Không tìm thấy khách hàng phù hợp” và kết quả trống.
- UC3.4 Lịch sử: 1–2 chọn/xem khách; 3 Xem lịch sử mua; 4 danh sách **chỉ đơn Đã thanh toán**; 5 chọn đơn; 6 chi tiết đơn. Không có đơn: “Khách hàng chưa có đơn hàng đã thanh toán” và bảng trống.

Hồ sơ gồm mã, họ tên, SĐT, địa chỉ. Tài liệu yêu cầu kiểm tra trùng nhưng **không quy định chính xác unique theo số điện thoại**; tránh khẳng định quy tắc này là nguồn đã chốt. Không tạo tài khoản khách hàng.

SD: `SD-UC3.1`, `SD-UC3.2`, `DS-UC3.3`, `DS-UC3.4`; boundary **Giao diện quản lý khách hàng**.

## 5. UC4 — Nhân viên

- UC4.1 Thêm: họ tên, SĐT, email, chức vụ, ngày vào làm, tên đăng nhập, mật khẩu ban đầu. Bước 1–2 mở form; 3 nhập và Lưu; 4 kiểm tra bắt buộc/định dạng/username không trùng; 5 tạo hồ sơ và tài khoản liên kết (Nhân viên, hoạt động); 6 báo/cập nhật danh sách. Lỗi giữ hồ sơ và username; Hủy không tạo hồ sơ/tài khoản.
- UC4.2 Trạng thái: 1 chọn nhân viên/thay đổi; 2 lấy hồ sơ/tài khoản, kiểm tra tồn tại và vai trò Nhân viên **trước khi hiển thị lựa chọn**; 3 chọn Vô hiệu hóa/Kích hoạt lại; 4 kiểm tra khác hiện tại; 5 yêu cầu xác nhận; 6 Xác nhận; 7 cập nhật; 8 thông báo; 9 cập nhật danh sách. Trùng hiện tại: “Tài khoản đã ở trạng thái này”, không cập nhật. Hủy tại xác nhận quay danh sách, giữ trạng thái. Giữ hồ sơ/giao dịch.
- UC4.3 Sửa: chỉ 5 trường hồ sơ họ tên/SĐT/email/chức vụ/ngày vào làm. Mã, username, vai trò, trạng thái không đổi. 1 chọn sửa; 2 tải và mở form (username chỉ đọc trong SD); 3 sửa/Lưu; 4 kiểm tra bắt buộc/định dạng/khác dữ liệu cũ; 5 cập nhật; 6 báo; 7 cập nhật danh sách. Không tìm thấy không mở form. Không thay đổi báo “Không có thay đổi”. Lỗi nhập giữ dữ liệu; Hủy đóng form.
- UC4.4 Tra cứu: 1 mở; 2 lấy nhân viên tài khoản hoạt động; 3 bảng mã/họ tên/SĐT/chức vụ/trạng thái + tìm kiếm/lọc. 4 tìm **mã hoặc họ tên**, trạng thái **Đang hoạt động / Bị vô hiệu hóa / Tất cả**, bấm Tìm kiếm. 5 query; 6 kết quả; 7 chọn; 8 chi tiết gồm mã + 5 trường hồ sơ + trạng thái. Default trống vẫn có tìm/lọc. Keyword trống hợp lệ. Không phù hợp bảng trống và thông báo. Không tìm thấy hồ sơ không mở chi tiết.

SD: `SD-UC4.1`, `SD-UC4.2`, `SD-UC4.3`, `SD-UC4.4`; boundary **Giao diện nhân viên**.

## 6. UC5 — Nhập hàng

- UC5.1 Lập: 1 chọn Lập; 2 form, ngày/người lập theo hiện tại; 3 chọn SP, kích cỡ, nhập SL/đơn giá và Lưu; 4 kiểm tra ít nhất một dòng, SP-size tồn tại, SL nguyên dương, giá nhập >0; tính thành tiền/tổng; 5 sinh mã/lưu Chờ xác nhận; 6 thông báo và hiện phiếu đã lưu. Hủy đóng form về danh sách, không lưu. Chưa có hàng hoặc dòng sai giữ input, không lưu. **Chưa tăng tồn**.
- UC5.2 Xác nhận: 1 chọn phiếu/chọn xác nhận; 2 kiểm tra tồn tại, **Chờ xác nhận**, ít nhất một dòng hợp lệ; 3 thông tin và yêu cầu xác nhận; 4 Xác nhận; 5 tăng tồn từng SP-size; 6 ghi lịch sử nhập; 7 Đã xác nhận, người/thời điểm; 8 thành công và cập nhật. Tiền điều kiện hàng thực tế đã nhận và đối chiếu. Hủy đóng hộp thoại về chi tiết, không đổi phiếu/tồn. Đã xác nhận không xác nhận lại hoặc hủy.
- UC5.3 Hủy: 1 chọn phiếu/hủy; 2 kiểm tra tồn tại và Chờ xác nhận; 3 thông tin và xác nhận; 4 Xác nhận hủy; 5 Đã hủy, giữ dòng/tồn; 6 báo/cập nhật danh sách. Chỉ phiếu Chờ xác nhận. Hủy hộp thoại về chi tiết, không hủy phiếu.
- UC5.4 Tra cứu: 1 mở; 2 danh sách **mới nhất trước**, mã/ngày lập/người lập/tổng giá trị/trạng thái + tìm mã/lọc; 3 nhập **mã phiếu**, trạng thái **Chờ xác nhận / Đã xác nhận / Đã hủy / Tất cả**, Tìm kiếm; 4 kết quả; 5 chọn; 6 chi tiết mã/ngày/người/SP/size/SL/giá nhập/thành tiền/tổng/trạng thái. Chưa có phiếu vẫn có tìm/lọc. Keyword rỗng chỉ lọc trạng thái. Chọn trực tiếp hợp lệ. Không kết quả bảng trống/thông báo; không tìm thấy phiếu không mở chi tiết.

Người xác nhận/thời điểm xác nhận hiển thị khi có dữ liệu. Không PIN, nhà cung cấp, tự động lập phiếu.

SD: `UC5.1 - Lập phiếu nhập`, `UC5.2 - Xác nhận nhập hàng`, `UC5.3 - Hủy phiếu nhập`, `UC5.4 - Tra cứu phiếu nhập`; boundary **Giao diện nhập hàng**.

## 7. UC6 — Bán hàng và đơn hàng

- UC6.1 Lập: Actor chỉ Nhân viên. 1 chọn Lập; 2 form/chọn KH/danh sách SP hiển thị; 3 chọn KH; 4 kiểm tra và ghi nhận KH; 5 nhập SP-size-SL/Lưu; 6 KH bắt buộc, >=1 dòng, SL nguyên dương, SP-size tồn tại, SP hiển thị; 7 lấy giá hiện tại, tính thành tiền, **gộp cặp SP-size trùng bằng cộng SL**; 8 tổng; 9 sinh mã/lưu Chờ thanh toán + người/thời điểm; 10 thành công/chi tiết. KH mới thực hiện UC3.1 rồi chọn; hủy thêm KH trở về đơn **chưa ghi nhận KH**. Hủy đơn chưa lưu về danh sách. Lỗi giữ dữ liệu. **Không giảm/giữ chỗ tồn**.
- UC6.2 Thanh toán: Actor chỉ Nhân viên. 1 chọn đơn/xác nhận; 2 tồn tại + Chờ thanh toán + có dòng, hiện form/tổng; 3 chọn **Tiền mặt hoặc Chuyển khoản**, **nhập tiền nhận**, **xác nhận đã nhận tiền**, chọn xác nhận; 4 kiểm tra đủ phương thức, tiền hợp lệ và >=tổng, checkbox; 5 kiểm tra **tất cả dòng** đủ tồn; 6 giảm tồn; 7 lịch sử xuất; 8 Đã thanh toán + phương thức/tiền/người/thời điểm; 9 thành công. Tiền nhận và checkbox cần cả 2 phương thức. Chuyển khoản tự đối chiếu, không gateway. Thiếu một dòng giữ Chờ thanh toán và **không giảm dòng nào**. Lỗi input/thiếu tiền/chưa nhận tiền dừng, giữ dữ liệu. Hủy form về chi tiết, giữ đơn/tồn.
- UC6.3 Tra cứu: cả 2 vai trò. 1 mở; 2 danh sách mới nhất trước gồm mã/ngày lập/người lập/KH/tổng/trạng thái; 3 nhập **mã đơn, khách hàng, khoảng ngày lập, trạng thái**; 4 kiểm tra ngày đầu<=cuối; 5 kết quả; 6 chọn; 7 chi tiết với giá lưu trong đơn và thanh toán nếu có. Status Chờ thanh toán / Đã thanh toán / Đã hủy / Tất cả. Không điều kiện lấy toàn bộ. Default trống vẫn tìm/lọc. Không phù hợp bảng trống, không tìm thấy đơn không mở chi tiết.
- UC6.4 Hủy: cả 2. 1 chọn đơn/hủy; 2 tồn tại + Chờ thanh toán, hiện thông tin/xác nhận; 3 Xác nhận hủy; 4 Đã hủy + người/thời điểm, giữ dòng/tồn; 5 báo; 6 danh sách. Hủy hộp thoại về chi tiết. Đã thanh toán/Đã hủy không hủy, không hoàn tiền/trả hàng/hoàn kho.

SD: `SD-UC6.1` boundary **Giao diện bán hàng**; `SD-UC6.2` **Giao diện thanh toán**; `SD-UC6.3` và `SD-UC6.4` **Giao diện đơn hàng**. SD6.2 có 2 loop tách kiểm tra toàn bộ tồn trước loop giảm tồn.

## 8. UC7 — Tồn kho

- UC7.1 chỉ Quản lý. 1 mở; 2 lấy tất cả SP-size **kể cả Ẩn**; 3 xác định trạng thái; 4 bảng mã/tên/loại/ĐVT/size/tồn/trạng thái, nhãn Ẩn + tìm/lọc; 5 tìm **mã/tên**, lọc **Tất cả / Sắp hết / Hết hàng**; 6 query; 7 kết quả. Không có filter Còn hàng trong đặc tả. Không keyword chỉ áp filter. Kho trống thông báo “Không tồn tại dữ liệu”. Không kết quả “Không tìm thấy sản phẩm phù hợp”.
- UC7.2 1 chọn SP-size/Điều chỉnh; 2 kiểm tra tồn tại; 3 form SP-size/tồn hiện tại/SL thực tế/lý do; 4 nhập/Lưu; 5 thực tế **nguyên >=0, khác hiện tại, lý do không trống**; 6 đặt tồn bằng thực tế; 7 ghi trước/sau/lý do/người/thời điểm; 8 thông báo/tồn và trạng thái mới. Hủy về danh sách giữ tồn/không ghi lịch sử. Lỗi giữ input/không cập nhật. SP Ẩn vẫn điều chỉnh được.

**Không có giao diện tra cứu lịch sử tồn kho độc lập** trong UC/SD. Có bảng LichSuTonKho và xử lý ghi lịch sử nội bộ, chưa có chức năng xem lịch sử. Brief chỉ yêu cầu dựng lịch sử nếu nguồn có giao diện, nên không tự thêm menu/nút này.

SD: `SD-UC7.1 - Tra cứu tồn kho`, `SD-UC7.2 - Điều chỉnh tồn kho`; boundary **Giao diện tồn kho**.

## 9. UC8 — Thống kê và báo cáo

Tất cả chỉ Quản lý. UC8.1/2/4 lọc đủ Từ ngày–Đến ngày, đầu<=cuối; chỉ đơn Đã thanh toán theo **thời điểm thanh toán**, dùng giá đã lưu trong đơn. Không cộng Chờ thanh toán/Đã hủy.

| UC | Màn hình/chỉ tiêu |
|---|---|
| UC8.1 Doanh thu | Bước 1–2 chọn và form ngày; 3 Xem thống kê; 4 kiểm tra; 5 tổng hợp; 6 tổng doanh thu, số đơn Đã thanh toán, bảng ngày/số đơn/doanh thu |
| UC8.2 Sản phẩm bán ra | Bước 1–4 chọn/ngày/kiểm tra; 5 tổng hợp; 6 mã SP/tên/size/SL bán/thành tiền + tổng SL, mặc định SL giảm dần; 7–8 chọn/tái sắp xếp SL tăng hoặc giảm |
| UC8.3 Tồn kho | Bước 1 mở; 2 lấy tồn hiện tại gồm SP Ẩn; 3 trạng thái; 4 số mặt hàng mỗi trạng thái + tổng SL toàn kho; **mỗi SP-size là một mặt hàng**; 5 bảng cảnh báo mã/tên/size/tồn/trạng thái. **Không lọc ngày** |
| UC8.4 KH mua nhiều nhất | Bước 1–4 chọn/ngày/kiểm tra; 5 tổng hợp/xếp tổng giá trị giảm dần; 6 rank/mã KH/họ tên/SĐT/số đơn/tổng mua |

Không đủ ngày hoặc ngược ngày: giữ lựa chọn, thông báo, không query. Không dữ liệu: số tổng hợp 0, bảng trống, thông báo. UC8.3 không có SP cảnh báo vẫn hiển thị tổng hợp.

SD: `SD-UC8.1 - Thống kê doanh thu`, `SD-UC8.2 - Thống kê sản phẩm bán ra`, `SD-UC8.3 - Thống kê tồn kho`, `SD-UC8.4 - Thống kê khách hàng mua nhiều nhất`; boundary **Giao diện thống kê**.

## 10. Mâu thuẫn và giới hạn nguồn cần hiển thị trong ghi chú thiết kế

1. Mục lục và bảng phân công còn mã UC0–UC6 cũ; thân đặc tả và drawio đã UC1–UC8. Dùng thân hiện hành.
2. Brief yêu cầu loại nhánh runtime UC4, nhưng Doc UC4.1/2/3/4 còn nhánh lỗi hệ thống; SD UC4.2 còn cập nhật thất bại. Ưu tiên brief: không dựng các nhánh runtime đã yêu cầu bỏ.
3. Chưa chốt cụ thể required/regex/unique cho mọi field SP/KH. Không tự bịa điều kiện bắt buộc, độ dài mật khẩu hoặc quy tắc unique theo SĐT; nêu cần xác nhận.
4. Nguồn nói “Hiển thị lại sản phẩm”; brief muốn “Khôi phục sản phẩm”. Dùng từ brief, cùng ý nghĩa nghiệp vụ.
5. Không thêm In hóa đơn: chỉ còn trong mục lục cũ, không có thân UC6 hiện hành.
6. Không thêm PIN/OTP, hồ sơ cá nhân, cấp vai trò Quản lý, supplier, giao hàng, online order, promotion, điểm thưởng, gateway, Excel/email report, dự báo, trả hàng/hoàn tiền.
7. SD trong drawio chủ yếu đặt message không đánh số. Số bước trong tài liệu này lấy từ bảng **Basic Course of Events** ở Google Doc, còn tên trang/boundary lấy từ drawio.

## 11. Kiểm tra prototype cần giữ

Mọi nhánh lỗi hoặc Hủy dừng lượt tương ứng; không nối tự động sang thành công. Hủy form chưa lưu không tạo dữ liệu; Hủy hộp thoại giữ trạng thái và quay đúng chi tiết/danh sách theo UC. Lỗi nhập giữ thông tin theo đặc tả. Không làm thay đổi tồn ở tạo/sửa thông tin SP, lập/hủy phiếu Chờ xác nhận, lập/hủy đơn Chờ thanh toán. Các chứng từ terminal ẩn thao tác không được phép.
