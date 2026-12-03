# Checklist prototype desktop UC1–UC8

Nguồn checklist: bản yêu cầu giao diện do người dùng đính kèm. Các số tiểu UC ngoài UC4 và ví dụ được nêu phải chốt lại theo đặc tả/SD bản cuối; không dùng checklist này để tự mở rộng phạm vi.

## 1. Bộ frame gọn đề xuất

59 frame tối đa nếu tài liệu xác nhận cả điều chỉnh và lịch sử tồn. Các trạng thái dưới đây có thể là biến thể của cùng một màn hình, hộp thoại overlay hoặc snapshot trong vùng kiểm thử; không cần biến mỗi trạng thái thành một trang điều hướng mới.

| Nhóm | Frame / trạng thái | Số lượng |
|---|---|---:|
| UC1 | Đăng nhập; thiếu bắt buộc; sai thông tin; tài khoản ngừng hoạt động; đã nhập thông tin hợp lệ | 5 |
| UC2 | Danh sách; thêm; sửa; chi tiết; lỗi nhập liệu; xác nhận ẩn; sản phẩm đã ẩn kèm khôi phục | 7 |
| UC3 | Danh sách; thêm; sửa; chi tiết và lịch sử mua; lỗi nhập liệu/trùng thông tin theo nguồn; tìm không có kết quả | 6 |
| UC4 | Danh sách đang hoạt động; thêm; thêm lỗi; sửa; sửa lỗi; không có thay đổi; không tìm thấy nhân viên; chi tiết và chọn trạng thái; xác nhận đổi trạng thái; trạng thái được chọn trùng hiện tại; danh sách rỗng vẫn có search/filter | 11 |
| UC5 | Danh sách; lập phiếu; lập phiếu lỗi; chi tiết chờ xác nhận; xác nhận nhập; chi tiết đã xác nhận; xác nhận hủy; chi tiết đã hủy | 8 |
| UC6 | Lập đơn tại quầy; giỏ có dòng; thêm cùng sản phẩm/kích cỡ theo quy tắc gộp; danh sách đơn; chi tiết chờ; thanh toán tiền mặt; thanh toán chuyển khoản; không đủ tồn; chi tiết đã thanh toán; xác nhận hủy; chi tiết đã hủy; thao tác không được phép theo trạng thái | 12 |
| UC7 | Tra cứu tồn; không có kết quả; cảnh báo sắp hết/hết hàng; điều chỉnh tồn có điều kiện; lịch sử tồn có điều kiện | 5 |
| UC8 | Doanh thu; sản phẩm; tồn kho; khách mua nhiều nhất; không có dữ liệu theo bộ lọc | 5 |

Không đưa trạng thái lỗi runtime mới vào UC4. Không thêm PIN, OTP, quên mật khẩu, tạo tài khoản khách hàng, giao hàng, trả hàng, hoàn tiền, giảm giá, nhà cung cấp, xuất Excel, AI dự báo hay quản lý hồ sơ cá nhân.

## 2. Luồng click phải nối được

1. Đăng nhập hợp lệ mở đúng giao diện vai trò. Thiếu/sai/vô hiệu hóa ở lại đăng nhập với thông báo gần trường, không có timeout tự chuyển thành công.
2. Danh sách → thêm/sửa → lỗi giữ dữ liệu có thể sửa → sửa lại → lưu thành công cập nhật danh sách. Hủy đóng form và quay lại danh sách, không tạo/cập nhật bản ghi.
3. Sản phẩm đang hiển thị → xác nhận ẩn → danh sách sản phẩm đã ẩn → khôi phục. Không có xóa vĩnh viễn; sửa sản phẩm không đổi số lượng tồn.
4. Khách hàng → chi tiết → lịch sử chỉ của khách được chọn → chứng từ liên quan. Tổng chi tiêu đã thu chỉ gồm đơn đã thanh toán nếu đó là chỉ số nguồn yêu cầu.
5. Nhân viên → xem thông tin và trạng thái hiện tại → chọn trạng thái → nếu giống hiện tại thì thông báo và dừng; nếu khác thì xác nhận → Hủy giữ nguyên hoặc Xác nhận cập nhật danh sách. Hồ sơ/lịch sử giao dịch vẫn còn.
6. Lập phiếu nhập → chọn sản phẩm → kích cỡ thuộc sản phẩm → số lượng/đơn giá → các dòng và tổng → lưu chờ. Phiếu chờ → xác nhận nhập → xác nhận thành công → đã xác nhận và tăng tồn. Hủy dialog giữ chờ; hủy phiếu chỉ theo quyền/trạng thái cho phép.
7. Bán hàng → tìm sản phẩm → chọn kích cỡ/số lượng → thêm/gộp theo SD → chọn khách theo nguồn → lưu chờ. Đơn chờ → thanh toán → chọn tiền mặt/chuyển khoản → xác nhận → kiểm tra tất cả dòng → thành công và giảm tồn. Một dòng thiếu tồn phải chặn toàn bộ thanh toán, không giảm kho một phần.
8. Đơn chờ → xác nhận hủy → Hủy dialog giữ chờ hoặc Xác nhận thành đã hủy. Hủy đơn chờ không cộng trả tồn vì chưa từng trừ/giữ chỗ.
9. Tồn kho → lọc theo nguồn → cảnh báo có chữ. Chỉ nếu có trong nguồn: điều chỉnh nhập số kiểm đếm thực tế và lý do; Hủy không đổi tồn; thành công lưu số thực tế, không cộng thêm nó vào số cũ.
10. Báo cáo → chọn nhóm/kỳ/bộ lọc đúng nguồn → kết quả. Đơn chờ và đã hủy không được tính vào doanh thu đã thu.

## 3. Dữ liệu mẫu có thể kiểm tra bằng tay

Dùng một chuỗi tình huống nhất quán; các snapshot ở thời điểm khác nhau cần đặt rõ trong ghi chú thiết kế.

| Định danh | Thông tin cố định |
|---|---|
| SP001 | Kim ngân, kích cỡ L, đơn vị Chậu, giá bán 150.000 ₫, tồn ban đầu 8 |
| SP002 | Trầu bà, kích cỡ M, đơn vị Chậu, giá bán 90.000 ₫, tồn ban đầu 12 |
| KH001 | Nguyễn An, số điện thoại 0901234567, địa chỉ 12 Nguyễn Trãi, TP.HCM |
| NV001 | Trần Mai, thu ngân, vai trò Nhân viên, đang hoạt động |
| PN0007 | SP001/L 5 × 100.000 ₫ và SP002/M 10 × 60.000 ₫; tổng 1.100.000 ₫ |
| DH0021 | KH001, SP001/L 2 × 150.000 ₫ và SP002/M 1 × 90.000 ₫; tổng 390.000 ₫ |

Tồn kho theo tiến trình: ban đầu (8, 12); lưu PN0007 chờ vẫn (8, 12); xác nhận nhập thành công (13, 22); lưu DH0021 chờ vẫn (13, 22); thanh toán thành công (11, 21). Một nhánh hủy DH0021 khi chờ phải giữ (13, 22). Không ghép nhánh hủy và nhánh thanh toán thành công thành một chuỗi cho cùng chứng từ.

Tiền mặt chỉ hiển thị tiền nhận/tiền thừa nếu đặc tả có yêu cầu. Nếu được phép dùng 500.000 ₫ tiền nhận cho đơn 390.000 ₫, tiền thừa phải là 110.000 ₫. Chuyển khoản chỉ là ghi nhận phương thức tại quầy; không dựng QR hoặc cổng ngân hàng khi nguồn chưa yêu cầu.

## 4. Kiểm tra trước khi giao

- Mỗi nút thao tác chính có đích đúng: không trỏ nhầm phiếu, khách hay trạng thái; dialog Hủy quay đúng nguồn.
- Không có lỗi tự thành công, auto retry hoặc timeout thực hiện tiếp nhánh SD đã dừng.
- Vai trò Nhân viên không có menu Nhân viên; các quyền khác đối chiếu Chương 2, không suy rộng từ Quản lý.
- UC4 mặc định Đang hoạt động; từ khóa rỗng hợp lệ; lọc có Đang hoạt động/Vô hiệu hóa/Tất cả; empty vẫn giữ ô tìm và filter.
- Chứng từ chờ, đã xử lý, đã hủy chỉ có thao tác nguồn cho phép; không cho xác nhận hai lần hoặc hủy đơn đã thanh toán.
- Số dòng, đơn giá, thành tiền, tổng tiền, tên khách, mã hàng, kích cỡ và thời điểm nhất quán giữa danh sách, chi tiết, dialog và báo cáo.
- Nội dung giao diện tiếng Việt có dấu, tiền dạng 150.000 ₫, trạng thái có nhãn chữ, không có thuật ngữ phân tích/triển khai trong UI.
- Kiểm tra 1440 × 900 và 1366 × 768; không mất nút chính, không cắt chữ, cột số dễ đối chiếu, vùng chạm khoảng 44 px.
- Ghi chú nguồn UC/SD và mâu thuẫn nằm ngoài các frame giao diện. Không tuyên bố đã đối chiếu các bước chưa đọc được từ SD.

