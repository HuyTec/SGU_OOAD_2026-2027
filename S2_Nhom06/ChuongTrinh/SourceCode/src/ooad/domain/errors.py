"""Ngoại lệ nghiệp vụ, độc lập với HTTP và cơ sở dữ liệu."""


class DomainError(Exception):
    """Lỗi nghiệp vụ có thông báo dành cho người dùng."""


class InvalidProductError(DomainError):
    """Thông tin sản phẩm không thỏa điều kiện nghiệp vụ."""


class DuplicateProductError(DomainError):
    """Mã sản phẩm đã được sử dụng."""


class ProductNotFoundError(DomainError):
    """Không tìm thấy sản phẩm được yêu cầu."""
