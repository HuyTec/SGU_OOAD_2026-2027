"""UC1, UC3 và UC4."""

from fastapi import APIRouter, Request, Response
from sqlalchemy import event

from ooad.dependencies import DB, Manager, PeopleDep, TradeDep, User, sessions
from ooad.domain.records import Actor, Customer, Staff
from ooad.dto.store import (
    AccountState,
    CustomerInput,
    DocumentOut,
    Login,
    NewStaff,
    StaffInput,
    StatusInput,
)

router = APIRouter(prefix="/api/v1")


@router.post("/login")
def login(data: Login, request: Request, response: Response, people: PeopleDep) -> Actor:
    actor = people.login(data.username.strip(), data.password)
    registry = sessions(request)
    registry.close(request.cookies.get("moc_session", ""))
    response.set_cookie(
        "moc_session",
        registry.issue(actor.account_id, actor.employee_id),
        httponly=True,
        samesite="strict",
        secure=request.url.scheme == "https",
        max_age=43200,
    )
    return actor


@router.post("/logout", status_code=204)
def logout(request: Request, response: Response) -> None:
    sessions(request).close(request.cookies.get("moc_session", ""))
    response.delete_cookie("moc_session")


@router.get("/me")
def current(actor: User) -> Actor:
    return actor


@router.get("/customers")
def customers(actor: User, people: PeopleDep, q: str = "") -> list[Customer]:
    return people.customers(q)


@router.post("/customers", status_code=201)
def new_customer(data: CustomerInput, actor: User, people: PeopleDep) -> Customer:
    return people.save_customer(Customer(**data.model_dump()))


@router.get("/customers/{id}")
def customer(id: int, actor: User, people: PeopleDep) -> Customer:
    return people.customer(id)


@router.put("/customers/{id}")
def update_customer(id: int, data: CustomerInput, actor: Manager, people: PeopleDep) -> Customer:
    return people.save_customer(Customer(**data.model_dump(), id=id))


@router.get("/customers/{id}/history")
def history(id: int, actor: User, service: TradeDep) -> list[DocumentOut]:
    return [DocumentOut.model_validate(d) for d in service.history(id)]


@router.get("/employees")
def employees(
    actor: Manager,
    people: PeopleDep,
    q: str = "",
    status: AccountState | None = "DangHoatDong",
    all_states: bool = False,
) -> list[Staff]:
    return people.list_staff(None if all_states else status, q)


@router.post("/employees", status_code=201)
def new_employee(data: NewStaff, actor: Manager, people: PeopleDep) -> Staff:
    return people.create_staff(data.profile(), data.username, data.password)


@router.get("/employees/{id}")
def employee(id: int, actor: Manager, people: PeopleDep) -> Staff:
    return people.staff(id)


@router.put("/employees/{id}")
def edit_employee(id: int, data: StaffInput, actor: Manager, people: PeopleDep) -> Staff:
    return people.update_staff(id, data.profile())


@router.put("/employees/{id}/status")
def update_account(
    id: int, data: StatusInput, request: Request, actor: Manager, people: PeopleDep, session: DB
) -> Staff:
    result = people.status(id, data.status)
    if data.status == "VoHieuHoa":
        registry = sessions(request)
        event.listen(session, "after_commit", lambda _: registry.revoke_staff(id), once=True)
    return result
