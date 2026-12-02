from __future__ import annotations

import math
import os
from collections import deque
from dataclasses import dataclass
from time import monotonic

from starlette.requests import Request
from starlette.responses import JSONResponse, Response
from starlette.status import HTTP_429_TOO_MANY_REQUESTS
from starlette.types import ASGIApp, Receive, Scope, Send

DEFAULT_PLAYER_CREATION_RATE_LIMIT = 5
DEFAULT_PLAYER_CREATION_RATE_WINDOW_SECONDS = 60


class RateLimitConfigurationError(RuntimeError):
    pass


@dataclass(frozen=True)
class PlayerCreationRateLimit:
    request_limit: int
    window_seconds: int


def load_player_creation_rate_limit() -> PlayerCreationRateLimit:
    request_limit = _positive_integer(
        "PLAYER_CREATION_RATE_LIMIT",
        DEFAULT_PLAYER_CREATION_RATE_LIMIT,
    )
    window_seconds = _positive_integer(
        "PLAYER_CREATION_RATE_WINDOW_SECONDS",
        DEFAULT_PLAYER_CREATION_RATE_WINDOW_SECONDS,
    )
    return PlayerCreationRateLimit(request_limit, window_seconds)


def _positive_integer(name: str, default: int) -> int:
    raw_value = os.getenv(name, str(default)).strip()
    try:
        value = int(raw_value)
    except ValueError as error:
        raise RateLimitConfigurationError(
            f"{name} must be a positive integer"
        ) from error
    if value <= 0:
        raise RateLimitConfigurationError(f"{name} must be a positive integer")
    return value


class PlayerCreationRateLimitMiddleware:
    def __init__(self, app: ASGIApp) -> None:
        self.app = app
        self._requests: dict[str, deque[float]] = {}
        self._next_cleanup = 0.0

    async def __call__(
        self,
        scope: Scope,
        receive: Receive,
        send: Send,
    ) -> None:
        if not self._is_player_creation(scope):
            await self.app(scope, receive, send)
            return

        config = self._configuration(scope)
        response = self._limit_response(scope, config)
        if response is not None:
            await response(scope, receive, send)
            return
        await self.app(scope, receive, send)

    @staticmethod
    def _is_player_creation(scope: Scope) -> bool:
        return (
            scope["type"] == "http"
            and scope.get("method") == "POST"
            and scope.get("path", "").rstrip("/") == "/api/players"
            and not scope.get("state", {}).get("operator_authenticated", False)
        )

    @staticmethod
    def _configuration(scope: Scope) -> PlayerCreationRateLimit:
        configured = getattr(
            scope["app"].state,
            "player_creation_rate_limit",
            None,
        )
        if isinstance(configured, PlayerCreationRateLimit):
            return configured
        return PlayerCreationRateLimit(
            DEFAULT_PLAYER_CREATION_RATE_LIMIT,
            DEFAULT_PLAYER_CREATION_RATE_WINDOW_SECONDS,
        )

    def _limit_response(
        self,
        scope: Scope,
        config: PlayerCreationRateLimit,
    ) -> Response | None:
        request = Request(scope)
        client_address = request.client.host if request.client else "unknown"
        now = monotonic()
        self._purge_stale(now, config.window_seconds)
        timestamps = self._requests.setdefault(client_address, deque())
        cutoff = now - config.window_seconds
        while timestamps and timestamps[0] <= cutoff:
            timestamps.popleft()

        if len(timestamps) < config.request_limit:
            timestamps.append(now)
            return None

        retry_after = max(
            1,
            math.ceil(config.window_seconds - (now - timestamps[0])),
        )
        return JSONResponse(
            {"detail": "Your KungFu is weak."},
            status_code=HTTP_429_TOO_MANY_REQUESTS,
            headers={"Retry-After": str(retry_after)},
        )

    def _purge_stale(self, now: float, window_seconds: int) -> None:
        if now < self._next_cleanup:
            return
        cutoff = now - window_seconds
        stale_addresses = [
            address
            for address, timestamps in self._requests.items()
            if not timestamps or timestamps[-1] <= cutoff
        ]
        for address in stale_addresses:
            del self._requests[address]
        self._next_cleanup = now + window_seconds
