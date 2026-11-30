from pathlib import Path
from typing import Literal

from alembic.config import Config
from alembic.script import ScriptDirectory
from pydantic import BaseModel
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncConnection, AsyncEngine


class DatabaseReadiness(BaseModel):
    status: Literal["ok", "not_ready"]
    database: Literal["ok", "unconfigured", "unavailable"]
    migrations: Literal["ok", "unknown", "outdated", "unavailable"]


def get_expected_migration_heads() -> frozenset[str]:
    repository_root = Path(__file__).resolve().parents[1]
    config = Config(str(repository_root / "alembic.ini"))
    return frozenset(ScriptDirectory.from_config(config).get_heads())


async def get_current_migration_heads(
    connection: AsyncConnection,
) -> frozenset[str] | None:
    try:
        result = await connection.execute(
            text("SELECT version_num FROM alembic_version")
        )
    except SQLAlchemyError:
        return None
    return frozenset(str(revision) for revision in result.scalars().all())


async def check_database_readiness(
    engine: AsyncEngine | None,
) -> DatabaseReadiness:
    if engine is None:
        return DatabaseReadiness(
            status="not_ready",
            database="unconfigured",
            migrations="unknown",
        )

    try:
        async with engine.connect() as connection:
            try:
                await connection.execute(text("SELECT 1"))
            except SQLAlchemyError:
                return DatabaseReadiness(
                    status="not_ready",
                    database="unavailable",
                    migrations="unknown",
                )

            current_heads = await get_current_migration_heads(connection)
            if current_heads is None:
                return DatabaseReadiness(
                    status="not_ready",
                    database="ok",
                    migrations="unavailable",
                )
    except SQLAlchemyError:
        return DatabaseReadiness(
            status="not_ready",
            database="unavailable",
            migrations="unknown",
        )

    if current_heads != get_expected_migration_heads():
        return DatabaseReadiness(
            status="not_ready",
            database="ok",
            migrations="outdated",
        )

    return DatabaseReadiness(
        status="ok",
        database="ok",
        migrations="ok",
    )
