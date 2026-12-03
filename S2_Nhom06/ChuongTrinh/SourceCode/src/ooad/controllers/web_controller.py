"""Trang giao diện Mộc dùng cùng quyền và API với các yêu cầu JSON."""

from pathlib import Path

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse, Response
from fastapi.templating import Jinja2Templates

from ooad.dependencies import PeopleDep, sessions
from ooad.domain.errors import Unauthenticated

router = APIRouter(include_in_schema=False)
templates = Jinja2Templates(directory=Path(__file__).parents[1] / "ui" / "templates")
SECTIONS = {
    "products": "Sản phẩm",
    "customers": "Khách hàng",
    "employees": "Nhân viên",
    "receipts": "Nhập hàng",
    "orders": "Bán hàng và đơn hàng",
    "inventory": "Tồn kho",
    "reports": "Thống kê và báo cáo",
}


@router.get("/login", response_class=HTMLResponse)
def login(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(request=request, name="login.html", context={})


@router.get("/", response_model=None)
def home(request: Request, people: PeopleDep) -> Response:
    return workspace(request, people, "products")


@router.get("/ui/{section}", response_model=None)
def workspace(request: Request, people: PeopleDep, section: str) -> Response:
    if section not in SECTIONS:
        raise HTTPException(404)
    account = sessions(request).resolve(request.cookies.get("moc_session", ""))
    if account is None:
        return RedirectResponse("/login", status_code=303)
    try:
        actor = people.current(account)
    except Unauthenticated:
        return RedirectResponse("/login", status_code=303)
    allowed = {
        k: v
        for k, v in SECTIONS.items()
        if actor.role == "QuanLy" or k not in {"employees", "inventory", "reports"}
    }
    if section not in allowed:
        raise HTTPException(403, "Bạn không có quyền mở chức năng này.")
    return templates.TemplateResponse(
        request=request,
        name="products.html",
        context={
            "section": section,
            "title": SECTIONS[section],
            "allowed": allowed,
            "actor": actor,
        },
        headers={"Cache-Control": "no-store"},
    )
