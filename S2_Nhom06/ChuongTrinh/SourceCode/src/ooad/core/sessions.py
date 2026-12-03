"""Phiên opaque tại quầy, được xóa khi đăng xuất hoặc khởi động lại."""

from secrets import token_urlsafe
from threading import Lock
from time import monotonic


class Sessions:
    def __init__(self) -> None:
        self._entries: dict[str, tuple[int, int, float]] = {}
        self._lock = Lock()

    def issue(self, account_id: int, employee_id: int) -> str:
        token = token_urlsafe(32)
        now = monotonic()
        with self._lock:
            self._entries = {k: v for k, v in self._entries.items() if v[2] > now}
            self._entries[token] = (account_id, employee_id, now + 43200)
        return token

    def resolve(self, token: str) -> int | None:
        with self._lock:
            entry = self._entries.get(token)
            if entry and entry[2] > monotonic():
                return entry[0]
            self._entries.pop(token, None)
            return None

    def close(self, token: str) -> None:
        with self._lock:
            self._entries.pop(token, None)

    def revoke_staff(self, employee_id: int) -> None:
        with self._lock:
            self._entries = {k: v for k, v in self._entries.items() if v[1] != employee_id}
