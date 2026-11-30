import secrets
from typing import Literal

from fastapi import APIRouter, HTTPException, Request, Response, status
from pydantic import BaseModel, Field

from app.auth import (
    OperatorConfig,
    clear_operator_cookie,
    set_operator_cookie,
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

    set_operator_cookie(response, config)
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
    clear_operator_cookie(response)
    return OperatorSessionResponse(role="PUBLIC")


def _operator_config(request: Request) -> OperatorConfig:
    config = getattr(request.app.state, "operator_config", None)
    if not isinstance(config, OperatorConfig):
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Operator authentication is unavailable",
        )
    return config
