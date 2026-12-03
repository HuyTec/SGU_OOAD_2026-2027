"""Controller HTML dùng cùng ProductService với API."""

from pathlib import Path

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from ooad.dependencies import ProductServiceDep

router = APIRouter(include_in_schema=False)
templates = Jinja2Templates(directory=Path(__file__).parents[1] / "ui" / "templates")


@router.get("/", response_class=HTMLResponse)
def home(request: Request, service: ProductServiceDep) -> HTMLResponse:
    """Hiển thị danh sách mẫu; template không truy cập database."""
    return templates.TemplateResponse(
        request=request,
        name="products.html",
        context={"products": service.list_visible(), "app_name": request.app.title},
    )
