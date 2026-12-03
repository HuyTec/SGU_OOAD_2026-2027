"""UC1, UC3 và UC4."""

from ooad.domain.errors import Conflict, Forbidden, InvalidData, NotFound, Unauthenticated
from ooad.domain.passwords import hash_password, verify_password
from ooad.domain.people_port import People
from ooad.domain.records import Account, Actor, Customer, Profile, Staff


class PeopleService:
    def __init__(self, repo: People) -> None:
        self.repo = repo

    def authenticate(self, username: str, password: str) -> Account | None:
        account = self.repo.account_by_name(username)
        return account if account and verify_password(password, account.password_hash) else None

    def login(self, username: str, password: str) -> Actor:
        account = self.authenticate(username, password)
        if account is None:
            raise Unauthenticated("Tên đăng nhập hoặc mật khẩu không chính xác.")
        if account.actor.status != "DangHoatDong":
            raise Forbidden("Tài khoản đã ngưng hoạt động.")
        return account.actor

    def current(self, account_id: int) -> Actor:
        actor = self.repo.actor(account_id)
        if not actor or actor.status != "DangHoatDong":
            raise Unauthenticated("Phiên đăng nhập không còn hiệu lực.")
        return actor

    def staff(self, employee_id: int) -> Staff:
        row = self.repo.staff(employee_id)
        if row is None:
            raise NotFound("Không tìm thấy hồ sơ có tài khoản Nhân viên.")
        return row

    def list_staff(self, status: str | None, keyword: str) -> list[Staff]:
        if status not in {"DangHoatDong", "VoHieuHoa", None}:
            raise InvalidData("Trạng thái tài khoản không hợp lệ.")
        return self.repo.list_staff(status, keyword)

    def create_staff(self, profile: Profile, username: str, password: str) -> Staff:
        if self.repo.username_exists(username):
            raise Conflict("Tên đăng nhập đã tồn tại.")
        return self.repo.create_staff(profile, username, hash_password(password), "NhanVien")

    def update_staff(self, employee_id: int, profile: Profile) -> Staff:
        if self.staff(employee_id).profile == profile:
            raise Conflict("Thông tin nhân viên không có thay đổi.")
        return self.repo.update_staff(employee_id, profile)

    def status(self, employee_id: int, wanted: str) -> Staff:
        if self.staff(employee_id).status == wanted:
            raise Conflict("Trạng thái đã chọn trùng trạng thái hiện tại.")
        return self.repo.set_status(employee_id, wanted)

    def customer(self, customer_id: int) -> Customer:
        c = self.repo.customer(customer_id)
        if not c:
            raise NotFound("Không tìm thấy khách hàng.")
        return c

    def customers(self, keyword: str = "") -> list[Customer]:
        return self.repo.customers(keyword)

    def save_customer(self, data: Customer) -> Customer:
        if data.id:
            self.customer(data.id)
        if self.repo.duplicate(data):
            raise Conflict("Hồ sơ khách hàng đã tồn tại.")
        return self.repo.save_customer(data)
