# Kiến trúc skeleton

Ứng dụng dùng FastAPI và Jinja2 trong một process. Một module sản phẩm mẫu chạy xuyên
suốt các tầng để nhóm có thể triển khai tiếp các UC theo cùng quy ước.

```mermaid
flowchart LR
    UI[Jinja2 / JavaScript] --> C[Controller]
    API[HTTP client] --> C
    C --> DTO[DTO Pydantic]
    C --> S[ProductService]
    S --> P[ProductRepository Protocol]
    R[SQLAlchemyProductRepository] -. implements .-> P
    R --> ORM[ProductModel]
    ORM --> DB[(SQLite)]
```

`dependencies.py` tạo Repository và inject vào Service. Domain chỉ sử dụng thư viện
chuẩn Python. ORM model nằm riêng trong `models/` và repository chuyển đổi sang domain
entity trước khi trả kết quả. DTO và HTTP exception handler nằm ở biên giao tiếp.

## Luồng tạo sản phẩm mẫu

1. UI gửi JSON đến `POST /api/v1/products`.
2. DTO kiểm tra trường, độ dài, mã và giá tiền.
3. Controller gọi Service bằng dữ liệu đã parse.
4. Service tạo domain entity, kiểm tra mã đã tồn tại rồi gọi repository.
5. Repository lưu SQL và commit. Khóa chính bảo vệ cả trường hợp request đồng thời;
   nếu trùng mã, repository rollback rồi chuyển thành ngoại lệ nghiệp vụ cụ thể.
6. Controller trả response DTO, status 201 và Location. Ngoại lệ domain được ánh xạ
   sang 404/409/422 tại error handler.

UI và API dùng chung Service. Template tự escape dữ liệu; JavaScript hiển thị lỗi bằng
`textContent`. Endpoint ví dụ chưa có đăng nhập/phân quyền. Khi triển khai UC1 và UC2,
phải ghép quyền Quản lý trước khi coi thao tác ghi là chức năng hoàn chỉnh.

## Database và transaction

SQLite phục vụ local; cấu hình qua `OOAD_DATABASE_URL`. App không tự tạo bảng khi chạy.
Alembic quản lý schema; database test độc lập trong thư mục tạm của pytest.

Repository hiện commit cho thao tác tạo một sản phẩm. Khi triển khai thanh toán hoặc
nhập kho, cần một transaction ở cấp nghiệp vụ cho toàn bộ đơn/phiếu, thay đổi tồn và
lịch sử. Khi đó điều chỉnh ranh giới commit; không ghép nhiều repository tự commit
thành một nghiệp vụ tưởng là nguyên tử.

## Phạm vi tiếp theo

Triển khai UC1–UC8 từng module sau khi đối chiếu đặc tả. Skeleton chưa hiện thực các
entity còn lại, tồn theo kích cỡ, tài khoản, đơn hàng, phiếu nhập hoặc báo cáo. Thêm
ORM, DTO, repository, service, controller, migration và test khi bắt đầu module đó.
