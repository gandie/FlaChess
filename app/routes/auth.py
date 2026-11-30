import secrets
from typing import Literal

from fastapi import APIRouter, HTTPException, Request, Response, status
from pydantic import BaseModel, Field

from app.auth import (
    OPERATOR_COOKIE_NAME,
    OPERATOR_SESSION_MAX_AGE,
    OperatorConfig,
    create_operator_session,
)

router = APIRouter()


class OperatorLoginRequest(BaseModel):
    password: str = Field(min_length=1)


class OperatorSessionResponse(BaseModel):
    role: Literal["PUBLIC", "OPERATOR"]


@router.post("/auth/login", response_model=OperatorSessionResponse)
async def login(
    payload: OperatorLoginRequest,
    request: Request,
    response: Response,
) -> OperatorSessionResponse:
    config = _operator_config(request)
    if not secrets.compare_digest(payload.password, config.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid operator credentials",
        )

    response.set_cookie(
        OPERATOR_COOKIE_NAME,
        create_operator_session(config),
        max_age=OPERATOR_SESSION_MAX_AGE,
        httponly=True,
        secure=config.secure_cookie,
        samesite="lax",
        path="/",
    )
    return OperatorSessionResponse(role="OPERATOR")


@router.get("/auth/session", response_model=OperatorSessionResponse)
async def session_status(request: Request) -> OperatorSessionResponse:
    if request.state.operator_authenticated:
        return OperatorSessionResponse(role="OPERATOR")
    return OperatorSessionResponse(role="PUBLIC")


@router.post("/auth/logout", response_model=OperatorSessionResponse)
async def logout(
    request: Request,
    response: Response,
) -> OperatorSessionResponse:
    if not request.state.operator_authenticated:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Operator authentication required",
        )
    response.delete_cookie(OPERATOR_COOKIE_NAME, path="/")
    return OperatorSessionResponse(role="PUBLIC")


def _operator_config(request: Request) -> OperatorConfig:
    config = getattr(request.app.state, "operator_config", None)
    if not isinstance(config, OperatorConfig):
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Operator authentication is unavailable",
        )
    return config
