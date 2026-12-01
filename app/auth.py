from __future__ import annotations

import os
import secrets
import time
from dataclasses import dataclass
from typing import Any

from itsdangerous import BadData, SignatureExpired, URLSafeTimedSerializer
from sqladmin.authentication import AuthenticationBackend
from starlette.datastructures import Headers
from starlette.requests import Request
from starlette.responses import JSONResponse, RedirectResponse, Response
from starlette.status import HTTP_401_UNAUTHORIZED
from starlette.types import ASGIApp, Receive, Scope, Send

OPERATOR_COOKIE_NAME = "fla_chess_operator"
OPERATOR_SESSION_MAX_AGE = 14 * 24 * 60 * 60
PUBLIC_MUTATION_ROUTES = frozenset(
    {
        ("POST", "/api/auth/login"),
        ("POST", "/api/players"),
    }
)
_MUTATION_METHODS = frozenset({"POST", "PUT", "PATCH", "DELETE"})
_SESSION_SALT = "fla-chess-operator-session"
_MINIMUM_SECRET_LENGTH = 32
_MAXIMUM_CLOCK_SKEW_SECONDS = 5


class OperatorConfigurationError(RuntimeError):
    pass


@dataclass(frozen=True)
class OperatorConfig:
    password: str
    session_secret: str
    secure_cookie: bool


def load_operator_config() -> OperatorConfig:
    password = os.getenv("OPERATOR_PASSWORD", "").strip()
    session_secret = os.getenv("OPERATOR_SESSION_SECRET", "").strip()
    secure_cookie = os.getenv("OPERATOR_SESSION_SECURE_COOKIE", "").strip().lower()

    if not password:
        raise OperatorConfigurationError("OPERATOR_PASSWORD must be configured")
    if len(session_secret) < _MINIMUM_SECRET_LENGTH:
        raise OperatorConfigurationError(
            "OPERATOR_SESSION_SECRET must contain at least 32 characters"
        )
    if secure_cookie not in {"true", "false"}:
        raise OperatorConfigurationError(
            "OPERATOR_SESSION_SECURE_COOKIE must be 'true' or 'false'"
        )

    return OperatorConfig(
        password=password,
        session_secret=session_secret,
        secure_cookie=secure_cookie == "true",
    )


def create_operator_session(config: OperatorConfig) -> str:
    serializer = URLSafeTimedSerializer(config.session_secret, salt=_SESSION_SALT)
    return serializer.dumps("OPERATOR")


def is_operator_session(config: OperatorConfig, token: str) -> bool:
    serializer = URLSafeTimedSerializer(config.session_secret, salt=_SESSION_SALT)
    try:
        role = serializer.loads(token, max_age=OPERATOR_SESSION_MAX_AGE)
    except SignatureExpired as error:
        future_skew = (
            error.date_signed.timestamp() - time.time()
            if error.date_signed is not None
            else 0
        )
        if future_skew <= 0 or future_skew > _MAXIMUM_CLOCK_SKEW_SECONDS:
            return False
        try:
            role = serializer.loads(token)
        except BadData:
            return False
    except BadData:
        return False
    return isinstance(role, str) and role == "OPERATOR"


class SQLAdminOperatorAuthentication(AuthenticationBackend):
    def __init__(self, config: OperatorConfig) -> None:
        self.config = config
        self.middlewares: list[Any] = []

    async def login(self, request: Request) -> Response | bool:
        form = await request.form()
        password = form.get("password")
        if not isinstance(password, str) or not secrets.compare_digest(
            password,
            self.config.password,
        ):
            return False

        response = RedirectResponse(
            request.url_for("admin:index"),
            status_code=302,
        )
        set_operator_cookie(response, self.config)
        return response

    async def logout(self, request: Request) -> Response:
        response = RedirectResponse(
            request.url_for("admin:login"),
            status_code=302,
        )
        clear_operator_cookie(response)
        return response

    async def authenticate(self, request: Request) -> bool:
        return bool(getattr(request.state, "operator_authenticated", False))

    async def get_user_id(self, request: Request) -> str | None:
        if await self.authenticate(request):
            return "OPERATOR"
        return None


def set_operator_cookie(response: Response, config: OperatorConfig) -> None:
    response.set_cookie(
        OPERATOR_COOKIE_NAME,
        create_operator_session(config),
        max_age=OPERATOR_SESSION_MAX_AGE,
        httponly=True,
        secure=config.secure_cookie,
        samesite="lax",
        path="/",
    )


def clear_operator_cookie(response: Response) -> None:
    response.delete_cookie(OPERATOR_COOKIE_NAME, path="/")


class OperatorSessionMiddleware:
    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(
        self,
        scope: Scope,
        receive: Receive,
        send: Send,
    ) -> None:
        if scope["type"] == "http":
            self._set_operator_state(scope)
            if self._operator_required(scope):
                response = JSONResponse(
                    {"detail": "Operator authentication required"},
                    status_code=HTTP_401_UNAUTHORIZED,
                )
                await response(scope, receive, send)
                return
        await self.app(scope, receive, send)

    @staticmethod
    def _operator_required(scope: Scope) -> bool:
        path = scope.get("path")
        method = scope.get("method")
        if not isinstance(path, str) or not isinstance(method, str):
            return False
        if not path.startswith("/api/") or method not in _MUTATION_METHODS:
            return False
        if (method, path.rstrip("/")) in PUBLIC_MUTATION_ROUTES:
            return False
        return not scope.get("state", {}).get("operator_authenticated", False)

    @staticmethod
    def _set_operator_state(scope: Scope) -> None:
        config = getattr(scope["app"].state, "operator_config", None)
        token = Headers(scope=scope).get("cookie")
        authenticated = False
        if isinstance(config, OperatorConfig) and token:
            for part in token.split(";"):
                name, separator, value = part.strip().partition("=")
                if separator and name == OPERATOR_COOKIE_NAME:
                    authenticated = is_operator_session(config, value)
                    break

        state: dict[str, Any] = scope.setdefault("state", {})
        state["operator_authenticated"] = authenticated
