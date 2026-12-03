"""Các giá trị trạng thái theo class diagram UC1–UC8."""

from enum import StrEnum


class AccountRole(StrEnum):
    """Vai trò truy cập hệ thống, độc lập với chức vụ nhân viên."""

    MANAGER = "QuanLy"
    EMPLOYEE = "NhanVien"


class AccountStatus(StrEnum):
    """Trạng thái cho phép đăng nhập của tài khoản."""

    ACTIVE = "DangHoatDong"
    DISABLED = "VoHieuHoa"


class ReceiptStatus(StrEnum):
    """Trạng thái phiếu nhập hàng."""

    PENDING = "ChoXacNhan"
    CONFIRMED = "DaXacNhan"
    CANCELLED = "DaHuy"


class OrderStatus(StrEnum):
    """Trạng thái đơn hàng, không thêm luồng giao hàng."""

    PENDING = "ChoThanhToan"
    PAID = "DaThanhToan"
    CANCELLED = "DaHuy"


class PaymentMethod(StrEnum):
    """Phương thức thanh toán đã chốt."""

    CASH = "TienMat"
    BANK_TRANSFER = "ChuyenKhoan"


class MovementType(StrEnum):
    """Nguồn phát sinh biến động tồn kho."""

    RECEIPT = "NHAP"
    SALE = "BAN"
    ADJUSTMENT = "DIEU_CHINH"
