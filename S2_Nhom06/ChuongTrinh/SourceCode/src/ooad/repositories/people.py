"""Truy xuất tài khoản, hồ sơ nhân viên và khách hàng."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from ooad.domain.errors import NotFound
from ooad.domain.records import Account, Actor, Customer, Profile, Staff
from ooad.models import AccountModel, CustomerModel, EmployeeModel
from ooad.models.enums import AccountRole, AccountStatus


def _staff(account: AccountModel, profile: EmployeeModel | None = None) -> Staff:
    p = profile or account.employee
    return Staff(
        p.id,
        Profile(p.full_name, p.phone, p.email, p.position, p.hired_on),
        account.username,
        account.status.value,
    )


def _actor(account: AccountModel) -> Actor:
    return Actor(
        account.id,
        account.employee_id,
        account.employee.full_name,
        account.role.value,
        account.status.value,
    )


def _customer(row: CustomerModel) -> Customer:
    return Customer(row.full_name, row.phone, row.address, row.id)


class PeopleRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def username_exists(self, username: str) -> bool:
        return (
            self.session.scalar(select(AccountModel.id).where(AccountModel.username == username))
            is not None
        )

    def account_by_name(self, username: str) -> Account | None:
        row = self.session.scalar(select(AccountModel).where(AccountModel.username == username))
        return Account(_actor(row), row.password_hash) if row else None

    def actor(self, account_id: int) -> Actor | None:
        row = self.session.get(AccountModel, account_id)
        return _actor(row) if row else None

    def _staff_account(self, employee_id: int) -> AccountModel | None:
        return self.session.scalar(
            select(AccountModel).where(
                AccountModel.employee_id == employee_id, AccountModel.role == AccountRole.EMPLOYEE
            )
        )

    def staff(self, employee_id: int) -> Staff | None:
        row = self._staff_account(employee_id)
        return _staff(row) if row else None

    def accounts_by_role_status(self, role: AccountRole, status: str | None) -> list[AccountModel]:
        q = select(AccountModel).where(AccountModel.role == role)
        if status:
            q = q.where(AccountModel.status == AccountStatus(status))
        return list(self.session.scalars(q.order_by(AccountModel.employee_id)))

    def find_profiles(self, ids: set[int], keyword: str) -> list[EmployeeModel]:
        query = select(EmployeeModel).where(EmployeeModel.id.in_(ids)).order_by(EmployeeModel.id)
        key = keyword.strip().casefold()
        return [
            p
            for p in self.session.scalars(query)
            if not key
            or key in p.full_name.casefold()
            or key in f"nv{p.id:03d}"
            or key == str(p.id)
        ]

    def list_staff(self, status: str | None, keyword: str) -> list[Staff]:
        accounts = {
            a.employee_id: a for a in self.accounts_by_role_status(AccountRole.EMPLOYEE, status)
        }
        return [_staff(accounts[p.id], p) for p in self.find_profiles(set(accounts), keyword)]

    def create_profile(self, profile: Profile) -> EmployeeModel:
        employee = EmployeeModel(
            full_name=profile.full_name,
            phone=profile.phone,
            email=profile.email,
            position=profile.position,
            hired_on=profile.hired_on,
        )
        self.session.add(employee)
        self.session.flush()
        return employee

    def link_account(
        self, employee_id: int, username: str, encoded: str, role: str
    ) -> AccountModel:
        account = AccountModel(
            employee_id=employee_id,
            username=username,
            password_hash=encoded,
            role=AccountRole(role),
            status=AccountStatus.ACTIVE,
        )
        self.session.add(account)
        self.session.flush()
        return account

    def create_staff(self, profile: Profile, username: str, encoded: str, role: str) -> Staff:
        person = self.create_profile(profile)
        return _staff(self.link_account(person.id, username, encoded, role), person)

    def update_staff(self, employee_id: int, profile: Profile) -> Staff:
        row = self._staff_account(employee_id)
        if row is None:
            raise NotFound("Không tìm thấy hồ sơ nhân viên.")
        p = row.employee
        p.full_name = profile.full_name
        p.phone = profile.phone
        p.email = profile.email
        p.position = profile.position
        p.hired_on = profile.hired_on
        self.session.flush()
        return _staff(row)

    def set_status(self, employee_id: int, status: str) -> Staff:
        row = self._staff_account(employee_id)
        if row is None:
            raise NotFound("Không tìm thấy tài khoản Nhân viên.")
        if not self.change_account_status(row.id, status):
            raise NotFound("Không tìm thấy tài khoản Nhân viên.")
        return _staff(row)

    def change_account_status(self, account_id: int, status: str) -> bool:
        row = self.session.get(AccountModel, account_id)
        if row is None or row.role != AccountRole.EMPLOYEE:
            return False
        row.status = AccountStatus(status)
        self.session.flush()
        return row.status.value == status

    def customer(self, customer_id: int) -> Customer | None:
        row = self.session.get(CustomerModel, customer_id)
        return _customer(row) if row else None

    def customers(self, keyword: str) -> list[Customer]:
        key = keyword.strip().casefold()
        rows = (
            _customer(r)
            for r in self.session.scalars(select(CustomerModel).order_by(CustomerModel.id))
        )
        return [
            c
            for c in rows
            if not key
            or key in c.full_name.casefold()
            or key in c.phone.casefold()
            or key in f"kh{c.id:03d}"
            or key == str(c.id)
        ]

    def customers_by_ids(self, ids: set[int]) -> dict[int, Customer]:
        return {
            r.id: _customer(r)
            for r in self.session.scalars(select(CustomerModel).where(CustomerModel.id.in_(ids)))
        }

    def duplicate(self, customer: Customer) -> bool:
        return (
            self.session.scalar(
                select(CustomerModel.id)
                .where(
                    CustomerModel.full_name == customer.full_name,
                    CustomerModel.phone == customer.phone,
                    CustomerModel.address == customer.address,
                    CustomerModel.id != customer.id,
                )
                .limit(1)
            )
            is not None
        )

    def save_customer(self, customer: Customer) -> Customer:
        row = self.session.get(CustomerModel, customer.id) if customer.id else CustomerModel()
        if row is None:
            raise NotFound("Không tìm thấy khách hàng.")
        row.full_name = customer.full_name
        row.phone = customer.phone
        row.address = customer.address
        self.session.add(row)
        self.session.flush()
        return _customer(row)
