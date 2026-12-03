"""Kiểm tra ảnh sản phẩm và lưu theo nội dung cho UC2.1/2.3."""

import base64
import binascii
import hashlib
import os
from io import BytesIO
from pathlib import Path
from tempfile import NamedTemporaryFile

from PIL import Image

from ooad.domain.errors import InvalidData


def decode_picture(encoded: str) -> tuple[str, bytes]:
    try:
        raw = base64.b64decode(encoded, validate=True)
        if not raw or len(raw) > 2 * 1024 * 1024:
            raise InvalidData("Ảnh vượt giới hạn 2 MiB hoặc không có dữ liệu.")
        with Image.open(BytesIO(raw), formats=["PNG", "JPEG"]) as picture:
            if picture.width * picture.height > 16_000_000:
                raise InvalidData("Kích thước ảnh quá lớn.")
            extension = "png" if picture.format == "PNG" else "jpg"
            picture.verify()
        with Image.open(BytesIO(raw), formats=["PNG", "JPEG"]) as picture:
            picture.load()
    except (OSError, ValueError, SyntaxError, Image.DecompressionBombError, binascii.Error) as exc:
        raise InvalidData("Hãy chọn một ảnh PNG hoặc JPEG hợp lệ.") from exc
    return hashlib.sha256(raw).hexdigest() + "." + extension, raw


def store_picture(directory: Path, filename: str, raw: bytes) -> Path | None:
    """Tệp đã tồn tại dùng chung. Tệp mới chỉ xuất hiện sau khi ghi xong."""
    directory.mkdir(parents=True, exist_ok=True)
    dest = directory / filename
    if dest.is_file():
        return None
    with NamedTemporaryFile(dir=directory, delete=False) as temp:
        staged = Path(temp.name)
    try:
        staged.write_bytes(raw)
        os.replace(staged, dest)
    finally:
        staged.unlink(missing_ok=True)
    return dest
