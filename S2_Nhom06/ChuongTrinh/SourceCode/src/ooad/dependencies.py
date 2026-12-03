"""Ghép các tầng và mở một giao dịch cho từng thao tác HTTP."""

from collections.abc import Iterator
from typing import Annotated, cast

from fastapi import Depends, Request
from sqlalchemy import text
from sqlalchemy.orm import Session, sessionmaker

from ooad.core.sessions import Sessions
from ooad.domain.errors import Forbidden, Unauthenticated
from ooad.domain.records import Actor
from ooad.repositories.ledger import LedgerRepository
from ooad.repositories.people import PeopleRepository
from ooad.repositories.sqlalchemy_product_repository import SqlAlchemyProductRepository
from ooad.services.people import PeopleService
from ooad.services.product_service import ProductService
from ooad.services.reports import ReportService
from ooad.services.trading import TradingService


def get_session(request: Request) -> Iterator[Session]:
    factory = cast(sessionmaker[Session], request.app.state.session_factory)
    with factory() as session, session.begin():
        reading = request.method in {"GET", "HEAD", "OPTIONS"}
        session.execute(text("BEGIN" if reading else "BEGIN IMMEDIATE"))
        yield session


DB = Annotated[Session, Depends(get_session, scope="function")]


def get_product_service(session: DB) -> ProductService:
    return ProductService(SqlAlchemyProductRepository(session))


def get_people(session: DB) -> PeopleService:
    return PeopleService(PeopleRepository(session))


def get_trade(session: DB) -> TradingService:
    return TradingService(
        LedgerRepository(session), PeopleRepository(session), SqlAlchemyProductRepository(session)
    )


def get_report(session: DB) -> ReportService:
    return ReportService(
        LedgerRepository(session), PeopleRepository(session), SqlAlchemyProductRepository(session)
    )


ProductServiceDep = Annotated[ProductService, Depends(get_product_service)]
PeopleDep = Annotated[PeopleService, Depends(get_people)]
TradeDep = Annotated[TradingService, Depends(get_trade)]
ReportDep = Annotated[ReportService, Depends(get_report)]


def sessions(request: Request) -> Sessions:
    return cast(Sessions, request.app.state.sessions)


def authenticated(request: Request, people: PeopleDep) -> Actor:
    account = sessions(request).resolve(request.cookies.get("moc_session", ""))
    if account is None:
        raise Unauthenticated("Vui lòng đăng nhập.")
    return people.current(account)


User = Annotated[Actor, Depends(authenticated)]


def manager(actor: User) -> Actor:
    if actor.role != "QuanLy":
        raise Forbidden("Chức năng dành cho Quản lý.")
    return actor


def staff(actor: User) -> Actor:
    if actor.role != "NhanVien":
        raise Forbidden("Chức năng dành cho Nhân viên.")
    return actor


Manager = Annotated[Actor, Depends(manager)]
Employee = Annotated[Actor, Depends(staff)]
