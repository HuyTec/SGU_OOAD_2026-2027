# Prompt triển khai dự án Mộc theo đặc tả, SD, Class Diagram, RDM và Figma

Bạn là coding agent triển khai website quản lý cửa hàng cây cảnh tại quầy. Hãy làm việc bằng tiếng Việt,
giữ thiết kế đơn giản, hoàn thành chức năng có bằng chứng kiểm thử và không tự bổ sung nghiệp vụ.

## 1. Địa chỉ làm việc và tài liệu bắt buộc

Mở workspace tại thư mục gốc dự án, nơi có hai thư mục `S2_Nhom06/` và `outputs/`.
Mọi đường dẫn dưới đây đều tương đối với gốc dự án, không phụ thuộc ổ đĩa hoặc tên người dùng.

REPO_ROOT = .
APP_ROOT = ./S2_Nhom06/ChuongTrinh/SourceCode
HANDOFF_ROOT = ./outputs/claude_handoff

REPO_ROOT, APP_ROOT và HANDOFF_ROOT là ký hiệu đường dẫn trong prompt; khi mở file,
thay ký hiệu bằng đường dẫn tương đối tương ứng. Không coi chúng là biến môi trường đã được thiết lập.
Nếu máy nhận chưa có .venv, tạo môi trường mới bằng Python 3.12+ và cài các dependency trong pyproject.toml
tại APP_ROOT. Không sao chép hoặc dùng lại venv có đường dẫn của máy cũ.

Trước khi sửa code, đọc:
1. HANDOFF_ROOT/README.md — danh mục nguồn, link gốc và giới hạn của các bản trích xuất.
2. HANDOFF_ROOT/AUDIT.md — các sai lệch đã phát hiện; tự kiểm tra lại các điểm ảnh hưởng công việc.
3. APP_ROOT/AGENTS.md, CLAUDE.md, pyproject.toml, docs/architecture.md.
4. APP_ROOT/docs/models.md, toàn bộ src/ooad/models, dto, domain, services, repositories, controllers,
   dependencies.py, main.py, UI, migrations và tests có liên quan. Tài liệu model hiện là hiện trạng schema cũ.
5. Báo cáo: https://docs.google.com/document/d/1XjZgLwo5h3Ra3D24EJxc-R2mT2f2yZ_g-wvIvkS8ck4/edit
6. Sơ đồ: https://drive.google.com/file/d/1R7Q6IujHpCeXbb_Lzk7DQH_iWlkxX-JS/view
7. Figma: https://www.figma.com/design/yP9ma6PoT53guE31eaGc7H?node-id=7-4744
8. HANDOFF_ROOT/sources/QuyTac_SD.docx hoặc QuyTac_SD.txt.
9. HANDOFF_ROOT/sources/BaoCao_Docs.txt, SoDo.drawio, SoDo_TrichXuat.txt,
   HopDong_UseCase.json, HopDong_SD.json, HopDong_Lop_PhuongThuc.json và HopDong_RDM.json.
10. HANDOFF_ROOT/sources/Figma_Export/ và Figma_Export_Manifest.json — bản xuất người dùng cung cấp.
11. ./S2_Nhom06/ChuongTrinh/Database/S2_Nhom06_DB.sql — SQL hiện có, chưa khớp RDM 10 bảng.

Đọc source thực tế, không chỉ bản ghép MaNguon_HienTai.txt. Kiểm tra revision/thời gian nguồn trong Nguon.json.
Nếu không đọc được nguồn live, sử dụng bản chụp có xuất xứ và nêu rõ phiên bản. Không nói đã đọc live khi chưa đọc.
Báo cáo Word trong BaoCao là placeholder trắng, không là nguồn nghiệp vụ.

Không chạy các script tạo/sửa Figma hoặc pending-wire trong outputs/figma-moc. Chúng là lịch sử thiết kế/kế hoạch.

## 2. Nguồn nào quyết định phần nào

- Chỉ dẫn trực tiếp đã chốt của người dùng quyết định các thay đổi được chấp nhận, gồm bỏ PIN và bỏ nhánh runtime trong UC/SD.
- Chương 2 quyết định phạm vi, vai trò và giới hạn.
- Thân đặc tả 27 UC hiện hành và 27 SD quyết định tiền điều kiện, thứ tự, nhánh và hậu điều kiện.
- Class Diagram trang 39 và mục 3.5 quyết định 8 lớp nghiệp vụ, thuộc tính và 56 chữ ký phương thức.
- RDM trang 40 và mục 3.4 quyết định cấu trúc lưu trữ 10 bảng, khóa, kiểu dữ liệu và quan hệ.
- Figma/PNG quyết định bố cục, typography, màu và cách trình bày khi không mâu thuẫn nghiệp vụ.
- Code/SQL/migration hiện tại là hiện trạng cần đối chiếu, không tự động là nguồn đúng cuối cùng.

Nếu UC và SD thật sự mâu thuẫn về hành vi, hoặc thiếu ràng buộc nghiệp vụ, lập vấn đề có dẫn nguồn và hỏi đúng điểm đó.
Không âm thầm chọn một nguồn để bỏ nguồn khác; không sửa báo cáo hoặc sơ đồ nhằm hợp thức hóa code.
Các quyết định kỹ thuật thông thường được tự giải quyết trong stack hiện tại, có ghi nhận khi ảnh hưởng mapping.
Tiếp tục phần độc lập đã đủ thông tin, chỉ giữ phần phụ thuộc quyết định còn thiếu.

## 3. Phạm vi và phân quyền bắt buộc

Chỉ có Quản lý và Nhân viên; chức vụ hồ sơ không thay thế vai trò tài khoản.

| Nhóm | Quản lý | Nhân viên |
| --- | --- | --- |
| UC2 sản phẩm | Thêm, sửa, ẩn/khôi phục, tra cứu | Tra cứu |
| UC3 khách hàng | Thêm, cập nhật, tra cứu, lịch sử mua | Thêm, tra cứu, lịch sử mua |
| UC4 nhân viên | Thêm/sửa/tra cứu, đổi trạng thái tài khoản Nhân viên | Không có quyền |
| UC5 nhập hàng | Lập, xác nhận, hủy phiếu chờ, tra cứu | Chỉ tra cứu |
| UC6 đơn hàng | Tra cứu, hủy đơn chờ | Lập, thanh toán, tra cứu, hủy đơn chờ |
| UC7 tồn kho | Tra cứu, điều chỉnh | Không có quyền; đọc tồn trong UC2 |
| UC8 báo cáo | Toàn bộ | Không có quyền |

Kiểm tra quyền tại server cho mọi request, kể cả URL trực tiếp và request giả mạo. Ẩn nút chỉ là trình bày.
Không cho Quản lý lập đơn/thanh toán chỉ vì nghĩ vai trò cao hơn kế thừa tất cả quyền.
Một tài khoản Quản lý được thiết lập ban đầu. Thêm nhân viên tạo tài khoản Nhân viên đang hoạt động.
Không tạo UI cấp thêm Quản lý, tự đăng ký, quên mật khẩu hay tài khoản khách hàng.

Không thêm PIN/OTP, giao hàng, online checkout, supplier, giảm giá/tích điểm, cổng thanh toán, QR ngân hàng,
trả hàng/hoàn tiền/hoàn kho sau thanh toán, in hóa đơn, xuất Excel/email, dự báo, hồ sơ cá nhân hoặc giữ chỗ hàng.
Lịch sử tồn kho là dữ liệu được ghi nội bộ; không tự thêm module tra cứu lịch sử khi UC chưa có giao diện đó.

## 4. Hợp đồng dữ liệu và lớp: không được suy diễn 8 lớp = 8 bảng

Giữ 8 lớp nghiệp vụ: TaiKhoan, NhanVien, KhachHang, SanPham, PhieuNhap, DonHang, ChiTietDonHang, LichSuTonKho.
Map/collection trong mô hình nghiệp vụ có thể được ánh xạ ra nhiều bảng SQL theo RDM. Không ép giữ JSON để chỉ có 8 bảng.

Schema mục tiêu theo nguồn hiện hành có 10 bảng:
- TaiKhoan.
- NhanVien.
- KhachHang.
- SanPham.
- SanPhamKichCo.
- PhieuNhap.
- ChiTietPhieuNhap.
- DonHang.
- ChiTietDonHang.
- LichSuTonKho.

Trước khi sửa schema, hoàn thành SCHEMA_MAP: tên bảng/cột gốc → ORM attribute → DTO field → UI field;
SQL type/length/precision/scale → nullable/default → PK/FK/UQ/CHECK → nguồn → test.
Mọi cột phải có dòng đối chiếu. Không tự thêm/bớt/đổi tên bảng hoặc cột vật lý.
Tên Python có thể dùng tiếng Anh/snake_case theo repo, với mapping rõ đến tên vật lý RDM, không lẫn alias với tên SQL.

Các ràng buộc phải bảo toàn:
- TaiKhoan.maTaiKhoan là PK; maNhanVien là FK UNIQUE đến NhanVien; tenDangNhap UNIQUE.
- SanPham.maSanPham là VARCHAR(30), PK. Tên SP VARCHAR(150), đơn vị VARCHAR(30), ảnh VARCHAR(500).
- Các giá trị tiền trong RDM là DECIMAL(18,2); tên đăng nhập VARCHAR(100); tên NV/KH VARCHAR(150); địa chỉ KH VARCHAR(255).
- SanPhamKichCo có PK ghép (maSanPham, kichCo), FK sản phẩm và tồn nguyên không âm.
- ChiTietPhieuNhap có PK (maPhieuNhap, soDong), FK phiếu và FK ghép (maSanPham, kichCo).
- ChiTietDonHang có PK (maDonHang, maSanPham, kichCo), FK đơn và FK ghép sản phẩm/kích cỡ.
- LichSuTonKho tham chiếu đúng cặp sản phẩm/kích cỡ, người thực hiện và chứng từ nguồn.
- NHAP có phiếu nhập nguồn; BAN có đơn nguồn; DIEU_CHINH không gắn chứng từ nguồn và có lý do.
- Số lượng dòng nhập/bán nguyên dương; giá nhập > 0; tồn và số kiểm đếm nguyên không âm.
- Người/thời điểm xác nhận nhập, thanh toán, hủy được NULL trước khi phát sinh sự kiện tương ứng.
- Thành tiền/tổng tiền phải được tính từ dữ liệu hợp lệ phía server; không nhận tổng tiền hoặc actor id từ client như dữ liệu đáng tin.

Tra đủ tất cả cột còn lại trong HopDong_RDM.json và mục 3.4; danh sách trên không thay hợp đồng đầy đủ.
Không thêm UNIQUE SĐT/email hoặc regex nghiệp vụ từ phỏng đoán. Quy tắc trùng khách hàng chưa rõ phải hỏi, không giả định.
Phân biệt constraint được RDM quy định với invariant nghiệp vụ được Service kiểm tra; ghi nguồn cho cả hai.
NV001/KH001/PN001/DH001 trong PNG là dữ liệu trình bày; không đổi PK BIGINT thành VARCHAR vì ảnh mẫu.

Giữ SQLite/FastAPI hiện tại khi khả thi. Nêu rõ cách ánh xạ BIGINT/auto-id, Decimal và giới hạn SQLite;
không tuyên bố SQLite tự enforce length/precision chỉ vì ORM khai báo. Nếu cần thay dialect hoặc storage representation,
trình bày vấn đề, phương án và migration trước khi đổi; không tự chuyển hệ CSDL.

Chuyển schema JSON cũ sang RDM phải có migration có thể kiểm thử trên database tạm và bảo toàn dữ liệu.
Không sửa migration đã áp dụng, không drop database local, không dùng create_all thay Alembic trong đường chạy ứng dụng.
Sau thay đổi được chốt, đồng bộ ORM, DTO/domain validation, migration, SQL xuất đi kèm, docs/models.md và hướng dẫn cài đặt.
Không nhận việc đồng bộ schema này là đã hoàn thành chỉ vì SQL cũ và ORM cũ khớp nhau.

## 5. Hợp đồng đủ phương thức và ánh xạ BCE

Đọc trọn HopDong_Lop_PhuongThuc.json: 8 lớp, tổng 56 chữ ký phương thức.
Tạo METHOD_MAP với mỗi dòng là Class gốc + chữ ký gốc + UC/SD sử dụng + file/symbol thực thi + tham số/kiểu trả về + test + trạng thái.
Phân biệt các phương thức trùng tên giữa các lớp. Không chỉ tìm theo tên hàm rồi đánh dấu đã có.
Giữ đúng ngữ nghĩa, dữ liệu vào/ra và hành vi không tìm thấy. Cho phép đổi tên sang Python khi mapping một-một rõ ràng.
Không giữ method giả bằng pass, ellipsis, NotImplementedError, return []/True cố định hoặc comment thay implementation.

Theo quy tắc BCE của môn học, Entity phân tích không đồng nghĩa bảng SQL, một lifeline cũng không bắt buộc thành một class hạ tầng riêng.
Phương thức tính toán/trạng thái có thể ở domain; truy vấn/lưu ở Repository; điều phối UC ở Service.
Mọi việc gộp/tách/di chuyển trách nhiệm phải giữ mapping gốc, không làm mất một thao tác SD.

UI/HTTP → Controller → Service → domain/repository port → SQLAlchemy Repository → database.
Service/domain không import FastAPI/SQLAlchemy. DTO không làm nhiệm vụ ORM. Template/JS không truy vấn DB.
Các transaction nhiều bảng phải do một đơn vị công việc điều phối; không để mỗi Repository.commit riêng rồi mất tính nguyên tử.
Không tự thêm microservices, CQRS, event bus, cache hoặc interface/implementation hàng loạt.

## 6. Hợp đồng luồng SD bắt buộc

Đọc từng UC trong HopDong_UseCase.json và SD tương ứng trong SoDo.drawio; 27 UC cần mapping đủ 27 SD.
Với mỗi UC, lập TRACEABILITY: bước/nhánh → action UI → Controller/DTO → Service → domain/repository method → bảng/cột → hậu điều kiện → test.
Thông điệp phản hồi không trở thành thao tác ghi; bước kết thúc nhánh không được tiếp tục sang thành công.
XML có mũi tên chỉ đặt theo tọa độ: xem render khi quyết định hướng và thứ tự, không suy từ thứ tự cell hoặc source/target trống.
loop theo từng dòng hàng được phép; không tạo vòng tự gửi lại khi nhập sai. Người dùng sửa và bấm lại là request mới.

Các bất biến cụ thể:

UC1: kiểm tra tài khoản/mật khẩu và trạng thái; chỉ mở giao diện vai trò khi hợp lệ. Không mở UI trước khi xác thực.
Mật khẩu băm; không lưu/log/đưa password_hash ra response. Actor và thời điểm thao tác lấy từ server.

UC2: ẩn/khôi phục, không xóa vĩnh viễn; sản phẩm ẩn không được chọn bán mới, vẫn giữ kho và chứng từ cũ.
Thêm/sửa thông tin không tự tăng tồn. Giá hiện tại nằm ở sản phẩm, không tự tạo giá bán theo kích cỡ.
Submit form sửa không được làm mất các field không xuất hiện trên form. Chính sách chỉnh kích cỡ chưa có phải làm rõ.

UC3: không tạo tài khoản khách. Lịch sử mua chỉ lấy đơn đã thanh toán của đúng khách.
Giữ thao tác Xem lịch sử mua theo UC3.4; không tự query/chuyển luồng trước action đó vì panel Figma đã có bảng.

UC4: thêm hồ sơ + tài khoản liên kết trong cùng transaction. Hủy không tạo cả hai.
UC4.2 lấy/kiểm tra tài khoản tồn tại và vai trò Nhân viên trước khi hiển thị lựa chọn; trạng thái trùng thì thông báo và không ghi.
UC4.3 chỉ sửa họ tên/SĐT/email/chức vụ/ngày vào làm; không sửa mã, username, role, account status hoặc mật khẩu.
UC4.4 mặc định tài khoản Nhân viên đang hoạt động; keyword trống hợp lệ; filter gồm hoạt động/vô hiệu hóa/tất cả.
Danh sách mặc định trống vẫn còn tìm kiếm/filter. Không biến empty result thành lỗi hệ thống hoặc ngược lại.

UC5.1: phiếu có ít nhất một dòng, SP-size tồn tại, SL nguyên dương, giá nhập > 0; tính tiền rồi lưu Chờ xác nhận, chưa tăng tồn.
Dòng nhập có soDong theo RDM; không tự gộp dòng nhập theo quy tắc gộp của đơn bán.
UC5.2: chỉ Chờ xác nhận và dòng hợp lệ; sau Xác nhận mới tăng tồn → ghi lịch sử → đổi trạng thái/người/thời điểm, trong một transaction.
UC5.3: chỉ hủy phiếu Chờ xác nhận, giữ dòng hàng và tồn. Hủy hộp thoại khác với xác nhận hủy phiếu.
Phiếu đã xác nhận không xác nhận lại/hủy; mọi lần gọi lặp không được tăng tồn lần hai.

UC6.1: chọn/ghi nhận khách trước khi lưu; phải có khách và ít nhất một dòng. SP-size tồn tại, SP đang hiển thị, SL nguyên dương.
Gộp các dòng bán trùng SP-size bằng cộng số lượng. Lấy giá bán hiện tại ở server và lưu snapshot đơn giá tại lập đơn.
Lưu đơn Chờ thanh toán, không giảm tồn, không giữ chỗ. Không dùng UC6.1_ThieuTon.png để thêm rule chặn lập đơn do thiếu tồn.
Thêm KH mới đi qua UC3.1 rồi chọn KH đó; Hủy thêm KH trả về draft và chưa ghi nhận KH mới. Không tự chọn KH001 mẫu.

UC6.2: chỉ Nhân viên, đơn Chờ thanh toán và có dòng hàng. Cả tiền mặt/chuyển khoản đều cần phương thức, số tiền nhận hợp lệ >= tổng và xác nhận đã nhận tiền.
Checkbox là xác nhận trong request, không tự thêm cột/bảng nghiệp vụ. Chuyển khoản do nhân viên tự đối chiếu, không gọi ngân hàng.
Trình tự: kiểm tra điều kiện đơn → thông tin tiền nhận → kiểm tra đủ tồn TẤT CẢ dòng → giảm tồn → ghi lịch sử → ghi thanh toán/thời điểm → báo thành công.
Thiếu bất kỳ dòng nào: không giảm dòng nào, không ghi lịch sử xuất, không chuyển trạng thái. Tất cả thay đổi thành công phải atomic.
Kiểm tra trạng thái/tồn trong transaction và bảo vệ request đồng thời/double click để không bán âm kho hoặc ghi nhận hai lần.
Không xử lý tiền bằng float; không lấy giá bán mới để thay snapshot đơn đã lưu.

UC6.3: lọc ngày lập, khách, mã, trạng thái đúng đặc tả; mới nhất trước; không điều kiện thì lấy toàn bộ theo phạm vi/pagination được thống nhất.
UC6.4: chỉ hủy Chờ thanh toán; lưu người/thời điểm hủy, giữ dòng và tồn. Không hoàn kho, không hủy đơn Đã thanh toán.

UC7.1: bao gồm SP ẩn, tồn theo từng SP-size; tìm mã/tên, filter Tất cả/Sắp hết/Hết hàng.
Ngưỡng mặc định 5: tồn=0 Hết; 0<tồn<=ngưỡng Sắp hết; tồn>ngưỡng Còn hàng.
UC7.2: thực tế nguyên >=0, khác tồn cũ, lý do không trống; đặt tồn bằng thực tế, không cộng thêm thực tế vào tồn cũ.
Lưu → kiểm tra → cập nhật → ghi trước/sau/lý do/người/thời gian → kết quả. Không tự thêm bước xác nhận bắt buộc theo UC7.2_XacNhan.png.
Hủy, input sai hoặc không thay đổi thì không ghi lịch sử điều chỉnh.

UC8: chỉ Quản lý. UC8.1/2/4 lọc theo thời điểm thanh toán của đơn Đã thanh toán và dùng giá snapshot.
Không tính đơn chờ/hủy; không lọc theo ngày lập thay ngày thanh toán. Kiểm tra đủ khoảng ngày và đầu<=cuối trước query.
UC8.2 gộp theo SP-size, mặc định SL giảm dần; cho chọn tăng/giảm. UC8.4 xếp theo tổng giá trị mua giảm dần.
UC8.3 không lọc ngày; tổng hợp tồn hiện tại kể cả SP ẩn, mỗi cặp SP-size là một mặt hàng.
Không có cảnh báo vẫn hiển thị tổng hợp; không có dữ liệu thì tổng hợp 0 và bảng trống theo UC.

## 7. Hợp đồng giao diện Figma

Dùng PNG gốc trong sources/Figma_Export và Figma URL khi công cụ đọc được. Bảo toàn phong cách Mộc,
sidebar/header theo vai trò, typography, màu, spacing, bảng, biểu mẫu, dialog, empty/error/success states.
Ứng dụng là desktop web tại quầy, ưu tiên 1440×900 và 1366×768, tiếng Việt có dấu.

127 PNG là các trạng thái tham chiếu, không phải yêu cầu tạo 127 route hoặc 127 trang hardcode.
Cài component/template dùng lại và dữ liệu động. Nút, form, filter, link phải thao tác thật và nối đúng bản ghi/role/context.
Không dùng ảnh chụp cả màn hình làm giao diện, không clickmap trên ảnh, không trả dữ liệu mẫu thay database thật.
Giữ context đơn hàng, khách, các dòng và tiền khi mở/đóng dialog, đổi phương thức hoặc gặp lỗi.
Không tự sinh thêm Kim tiền khi chọn Trầu bà; thêm cùng SP-size phải cộng SL và giữ các dòng khác.

Ràng buộc UC/SD thắng ở các điểm Figma lệch đã nêu trong AUDIT.md. Sửa tối thiểu UI cần thiết để làm đúng flow,
ghi rõ frame và lý do; không yêu cầu sửa Figma trước mới được code các hành vi đã rõ.
Thêm nút/action Tìm kiếm khi SD yêu cầu nhưng ảnh thiếu; không tự thay thành truy vấn/ghi dữ liệu liên tục.
Dấu * trong ảnh và placeholder tìm kiếm không tự trở thành UNIQUE/regex/required mới trong CSDL.

Figma live hiện bị quota; ZIP đã đủ tham chiếu hình thức. Không tìm cách vượt quota hoặc tuyên bố prototype đã được kiểm thử bằng ảnh.
Nếu có design context xuất React/Tailwind, thích nghi sang FastAPI + Jinja2 + CSS/JS hiện tại, không tự đổi stack.

## 8. Skill bắt buộc dùng theo đúng công việc

Đọc AGENTS.md và agents/README.md tại APP_ROOT; mở SKILL.md liên quan trước khi thực hiện phần tương ứng:
- agents/skills/python_project_structure/SKILL.md — tổ chức module.
- agents/skills/python_design_patterns/SKILL.md — SRP, DI, chọn abstraction vừa đủ.
- agents/skills/architecture_patterns/SKILL.md — chiều phụ thuộc và ranh giới domain/hạ tầng.
- agents/skills/python_testing_patterns/SKILL.md — unit/integration test có tình huống nghiệp vụ.
- agents/skills/python_error_handling/SKILL.md — lỗi nghiệp vụ, transaction/rollback, phản hồi.
- agents/skills/python_code_style/SKILL.md — typing, naming, format, docstring.
- agents/skills/python_performance_optimization/SKILL.md — chỉ khi có số đo chỉ ra vấn đề.

Skill không được mở rộng nghiệp vụ hoặc ép áp dụng toàn bộ pattern. Không tự cài thêm framework/tool chỉ vì ví dụ trong skill.

## 9. Kiểm thử và tiêu chí hoàn thành

Lập test có nguồn cho mọi main flow/alternative quan trọng trong 27 UC, với dữ liệu chuẩn bị, thao tác và trạng thái trước/sau.
Tối thiểu phải chứng minh:
- Auth, tài khoản vô hiệu hóa, server-side quyền theo từng UC; manager không thể lập/thanh toán đơn bằng request giả.
- Schema đúng từng cột/type/PK/FK ghép/UQ/nullable/default và invariant; migration/SQL khôi phục khớp ORM.
- Sản phẩm và kích cỡ đi xuyên DTO → domain → lưu → đọc lại → UI; ẩn không xóa hoặc mất chứng từ.
- Tạo NV + account atomic; username trùng không sinh hồ sơ dở dang; Hủy không ghi dữ liệu.
- Phiếu chờ không tăng tồn; xác nhận tăng đúng một lần và đúng lịch sử; phiếu hủy không đổi kho.
- Đơn mới không giảm/giữ chỗ tồn; gộp đúng cặp SP-size và giá snapshot.
- Một dòng thiếu tồn chặn toàn bộ thanh toán; callback/request lặp hoặc đồng thời không trừ hai lần/âm kho.
- Hủy đơn chờ không hoàn kho; trạng thái terminal không cho thao tác sai.
- Kiểm đếm 17 → 16 phải ra 16, lịch sử trước/sau đúng; thực tế=hiện tại không ghi lịch sử.
- Đổi giá SP sau khi lưu đơn không làm đổi đơn/chi tiết/doanh thu lịch sử.
- Báo cáo theo ngày thanh toán, có giao dịch ở biên ngày; đơn chờ/hủy không vào số liệu; tồn theo kích cỡ kể cả SP ẩn.
- UI empty/validation/Hủy giữ đúng dữ liệu/context, thông điệp và điểm quay về; lọc và chi tiết đúng bản ghi.

Mỗi test phải có expected result từ nguồn; không chỉ mirror implementation hoặc chỉnh test để hợp thức hóa code sai.
Chạy trong database tạm, không phá dữ liệu local. Không ép một bộ seed chứa các nhánh thay thế mâu thuẫn của cùng DH001/PN001.

Chạy các check của AGENTS.md tại APP_ROOT bằng .venv hiện có: Ruff check, Ruff format --check, mypy, pytest.
Kiểm thử UI thật trên hai kích thước desktop bằng ảnh và thao tác. Phân biệt test đã chạy, code mới đọc và kiểm tra chưa làm.
27 test baseline không đủ để tuyên bố đã hoàn tất UC1–UC8; phải bổ sung coverage theo traceability.

## 10. Cách bắt đầu và bàn giao

Bắt đầu bằng bản audit ngắn có dẫn nguồn và các bảng SCHEMA_MAP, METHOD_MAP, TRACEABILITY, FIELD_MAP, CONFLICTS.
CONFLICTS ghi nguồn A/B, ảnh hưởng, quyết định đã có hoặc câu hỏi còn thiếu; không tự gắn nhãn “đã chốt”.
Chốt mapping/storage và các điểm nghiệp vụ còn thiếu trước phần code phụ thuộc; không hỏi lại những quy tắc đã nêu rõ trong prompt này.
Triển khai theo UC thành từng lát hoàn chỉnh: dữ liệu → nghiệp vụ → HTTP/DTO → giao diện → test → cập nhật truy vết.
Giữ KISS; biện pháp kỹ thuật bảo toàn dữ liệu/quyền truy cập không được biến thành chức năng kinh doanh mới.

Không tự commit/push, sửa bìa/báo cáo placeholder, đổi tên nhóm, ghi đè .env, đóng gói .venv hoặc xóa dữ liệu.
Không bắt mọi file nghiệp vụ phải có method trùng tên SD nếu đã có mapping trách nhiệm rõ; cũng không bỏ phương thức chỉ vì chưa có nút UI.

Khi bàn giao: nêu UC/nhánh đã thực hiện, file/symbol liên quan, cột/ràng buộc đã khớp, ảnh UI, lệnh test và kết quả.
Liệt kê riêng phần BLOCKED/MISSING/NOT_VERIFIED. Chỉ đánh dấu hoàn thành khi toàn bộ hợp đồng trong phạm vi đã có implementation và bằng chứng.

