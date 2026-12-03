"""Application factory và nơi ghép các thành phần website."""

import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import sessionmaker

from ooad.controllers import people, product_controller, trading, web_controller
from ooad.core.config import Settings
from ooad.core.database import build_engine
from ooad.core.error_handlers import register_error_handlers
from ooad.core.sessions import Sessions


def create_app(settings: Settings | None = None) -> FastAPI:
    """Tạo app độc lập để chạy server hoặc test với cấu hình riêng."""
    settings = settings or Settings()
    logging.basicConfig(level=settings.log_level)
    engine = build_engine(settings.database_url)

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        try:
            yield
        finally:
            engine.dispose()

    app = FastAPI(title=settings.app_name, debug=settings.debug, lifespan=lifespan)
    app.state.session_factory = sessionmaker(engine, expire_on_commit=False)
    app.state.sessions = Sessions()
    app.state.image_dir = settings.image_dir
    register_error_handlers(app)
    app.include_router(people.router)
    app.include_router(trading.router)
    app.include_router(product_controller.router)
    app.include_router(web_controller.router)
    app.mount(
        "/static", StaticFiles(directory=Path(__file__).parent / "ui" / "static"), name="static"
    )

    @app.get("/health", tags=["health"])
    def health() -> dict[str, str]:
        """Liveness: xác nhận process đang đáp ứng HTTP, không kiểm tra DB."""
        return {"status": "ok"}

    return app
