"""Đọc cấu hình từ biến môi trường và .env."""

from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Cấu hình ứng dụng; biến môi trường có tiền tố OOAD_."""

    model_config = SettingsConfigDict(
        env_prefix="OOAD_", env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    app_name: str = "Quản lý cửa hàng cây cảnh"
    debug: bool = False
    database_url: str = "sqlite:///./ooad.db"
    image_dir: Path = Path("data/images")
    log_level: str = "INFO"
