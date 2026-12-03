"""Lỗi nghiệp vụ được chuyển thành phản hồi HTTP ở tầng giao tiếp."""


class DomainError(Exception):
    """Lỗi có thể hiển thị tại giao diện."""


class InvalidData(DomainError):
    pass


class NotFound(DomainError):
    pass


class Conflict(DomainError):
    pass


class Unauthenticated(DomainError):
    pass


class Forbidden(DomainError):
    pass


class InvalidProductError(InvalidData):
    pass


class DuplicateProductError(Conflict):
    pass


class ProductNotFoundError(NotFound):
    pass
