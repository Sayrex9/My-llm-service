import time
from typing import Any, Optional, Dict, Tuple


class TTLCache:
    def __init__(self, ttl_seconds: int):
        self.ttl_seconds = ttl_seconds
        self._store: Dict[str, Tuple[Any, float]] = {}

    def _is_expired(self, ts: float) -> bool:
        return (time.time() - ts) > self.ttl_seconds

    def get(self, key: str) -> Optional[Any]:
        if key not in self._store:
            return None
        value, ts = self._store[key]
        if self._is_expired(ts):
            del self._store[key]
            return None
        return value

    def set(self, key: str, value: Any) -> None:
        self._store[key] = (value, time.time())

    def clear_expired(self) -> None:
        now = time.time()
        expired = [
            k for k, (_, ts) in self._store.items()
            if (now - ts) > self.ttl_seconds]
        for k in expired:
            del self._store[k]
