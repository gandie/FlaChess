import logging
from uuid import uuid4

from starlette.responses import PlainTextResponse
from starlette.types import ASGIApp, Message, Receive, Scope, Send

logger = logging.getLogger(__name__)

REQUEST_ID_HEADER = b"x-request-id"
INTERNAL_SERVER_ERROR = "Internal Server Error"


def _route_template(scope: Scope) -> str:
    path = getattr(scope.get("route"), "path", None)
    return path if isinstance(path, str) else "unresolved"


class RuntimeErrorMiddleware:
    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(
        self,
        scope: Scope,
        receive: Receive,
        send: Send,
    ) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        request_id = uuid4().hex
        state = scope.setdefault("state", {})
        state["request_id"] = request_id
        response_started = False

        async def send_with_request_id(message: Message) -> None:
            nonlocal response_started
            if message["type"] == "http.response.start":
                response_started = True
                headers = message.setdefault("headers", [])
                headers[:] = [
                    (name, value)
                    for name, value in headers
                    if name.lower() != REQUEST_ID_HEADER
                ]
                headers.append((REQUEST_ID_HEADER, request_id.encode("ascii")))
            await send(message)

        try:
            await self.app(scope, receive, send_with_request_id)
        except Exception as error:
            logger.error(
                "Unhandled request failure",
                extra={
                    "event": "unhandled_request_failure",
                    "exception_type": type(error).__name__,
                    "request_id": request_id,
                    "request_method": scope.get("method", "UNKNOWN"),
                    "request_route": _route_template(scope),
                    "request_status": 500,
                },
            )
            if response_started:
                raise

            response = PlainTextResponse(
                INTERNAL_SERVER_ERROR,
                status_code=500,
            )
            await response(scope, receive, send_with_request_id)
