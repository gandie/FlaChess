import logging
import os
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncEngine, async_sessionmaker, create_async_engine
from sqladmin import Admin

from app.admin import (
    GameAdmin,
    PlayerAdmin,
    RoundParticipantAdmin,
    SectionStandingAdmin,
    SectionStandingValueAdmin,
    SectionTiebreakAdmin,
    SectionParticipantAdmin,
    TournamentAdmin,
    TournamentParticipantAdmin,
    TournamentPhaseAdmin,
    TournamentRoundAdmin,
    TournamentSectionAdmin,
)
from app.api import router as api_router
from app.auth import (
    OperatorConfig,
    OperatorSessionMiddleware,
    SQLAdminOperatorAuthentication,
    load_operator_config,
)
from app.config import load_environment
from app.rate_limiting import (
    PlayerCreationRateLimitMiddleware,
    load_player_creation_rate_limit,
)
from app.runtime_errors import RuntimeErrorMiddleware
from app.web import STATIC_DIR, router as web_router

logger = logging.getLogger(__name__)


def mount_admin(
    app: FastAPI,
    engine: AsyncEngine,
    config: OperatorConfig,
) -> None:
    if getattr(app.state, "admin_mounted", False):
        return

    admin = Admin(
        app,
        engine=engine,
        authentication_backend=SQLAdminOperatorAuthentication(config),
    )
    admin.add_view(PlayerAdmin)
    admin.add_view(TournamentAdmin)
    admin.add_view(TournamentParticipantAdmin)
    admin.add_view(TournamentPhaseAdmin)
    admin.add_view(TournamentSectionAdmin)
    admin.add_view(SectionTiebreakAdmin)
    admin.add_view(SectionParticipantAdmin)
    admin.add_view(TournamentRoundAdmin)
    admin.add_view(RoundParticipantAdmin)
    admin.add_view(GameAdmin)
    admin.add_view(SectionStandingAdmin)
    admin.add_view(SectionStandingValueAdmin)
    app.mount("/admin", admin.app, name="admin")
    app.state.admin_mounted = True


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    load_environment()
    app.state.player_creation_rate_limit = load_player_creation_rate_limit()
    database_url = os.getenv("DATABASE_URL")
    engine: AsyncEngine | None = None
    app.state.session_factory = None
    app.state.database_engine = None
    app.state.operator_config = None

    if not database_url:
        logger.warning(
            "DATABASE_URL is not set; starting without a database connection"
        )
    else:
        app.state.operator_config = load_operator_config()
        engine = create_async_engine(database_url)
        app.state.database_engine = engine
        app.state.session_factory = async_sessionmaker(
            engine,
            expire_on_commit=False,
        )
        mount_admin(app, engine, app.state.operator_config)
        try:
            async with engine.connect() as connection:
                await connection.execute(text("SELECT 1"))
        except SQLAlchemyError as error:
            logger.warning(
                "PostgreSQL connection check failed; startup will continue (%s)",
                type(error).__name__,
            )

    try:
        yield
    finally:
        if engine is not None:
            await engine.dispose()


app = FastAPI(title="Fla Chess", lifespan=lifespan)
app.add_middleware(PlayerCreationRateLimitMiddleware)
app.add_middleware(RuntimeErrorMiddleware)
app.add_middleware(OperatorSessionMiddleware)
app.include_router(api_router, prefix="/api")
app.include_router(web_router)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
