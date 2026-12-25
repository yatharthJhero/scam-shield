"""A small in-memory rate limiter.

It is enough because the free hosting plan runs ONE process. With several processes each
would count separately, and the counters would have to move to a shared store like Redis.
"""

import time
from collections import deque
from collections.abc import Callable
from threading import Lock

from fastapi import Request

from app.core.config import get_settings
from app.core.errors import ApiError

_WINDOW_SECONDS = 60.0
_MAX_KEYS = 10_000


class RateLimiter:
    def __init__(self, clock: Callable[[], float] = time.monotonic) -> None:
        self._hits: dict[str, deque[float]] = {}
        self._lock = Lock()
        self._clock = clock

    def allow(self, key: str, limit: int) -> bool:
        now = self._clock()
        with self._lock:
            if len(self._hits) > _MAX_KEYS:
                self._forget_idle(now)
            hits = self._hits.setdefault(key, deque())
            while hits and hits[0] <= now - _WINDOW_SECONDS:
                hits.popleft()
            if len(hits) >= limit:
                return False
            hits.append(now)
            return True

    def _forget_idle(self, now: float) -> None:
        for key in [k for k, v in self._hits.items() if not v or v[-1] <= now - _WINDOW_SECONDS]:
            del self._hits[key]

    def reset(self) -> None:
        with self._lock:
            self._hits.clear()


limiter = RateLimiter()


def client_ip(request: Request) -> str:
    """The caller's address. X-Forwarded-For can be faked, so count only trusted proxies."""
    hops = get_settings().trusted_proxy_hops
    forwarded = [p.strip() for p in request.headers.get("x-forwarded-for", "").split(",") if p.strip()]
    if hops > 0 and len(forwarded) >= hops:
        return forwarded[-hops]
    return request.client.host if request.client else "unknown"


def _check(allowed: bool) -> None:
    if not allowed:
        raise ApiError(429, "too_many_requests", "Too many requests. Please wait a minute and try again.")


def limit_analyze(request: Request) -> None:
    settings = get_settings()
    _check(limiter.allow(f"analyze:{client_ip(request)}", settings.analyze_per_minute))
    _check(limiter.allow("analyze:everyone", settings.global_analyze_per_minute))


def limit_login(request: Request) -> None:
    settings = get_settings()
    _check(limiter.allow(f"login:{client_ip(request)}", settings.login_per_minute))
    # Checking a password is slow on purpose, so many addresses together could keep the CPU busy.
    _check(limiter.allow("login:everyone", settings.global_login_per_minute))


def limit_stats(request: Request) -> None:
    _check(limiter.allow(f"stats:{client_ip(request)}", get_settings().stats_per_minute))
