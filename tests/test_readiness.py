from __future__ import annotations

from unittest import TestCase
from unittest.mock import patch

from fastapi.testclient import TestClient
from sqlalchemy.exc import SQLAlchemyError

from app.main import app


class UnavailableConnection:
    async def __aenter__(self) -> None:
        raise SQLAlchemyError("database unavailable")

    async def __aexit__(self, *args: object) -> None:
        return None


class UnavailableEngine:
    def connect(self) -> UnavailableConnection:
        return UnavailableConnection()


class ReadinessResult:
    def __init__(self, revisions: tuple[str, ...]) -> None:
        self.revisions = revisions

    def scalars(self) -> ReadinessResult:
        return self

    def all(self) -> tuple[str, ...]:
        return self.revisions


class ReadinessConnection:
    def __init__(
        self,
        revisions: tuple[str, ...],
        migration_query_fails: bool = False,
    ) -> None:
        self.revisions = revisions
        self.migration_query_fails = migration_query_fails

    async def __aenter__(self) -> ReadinessConnection:
        return self

    async def __aexit__(self, *args: object) -> None:
        return None

    async def execute(self, statement: object) -> ReadinessResult:
        if "FROM alembic_version" in str(statement):
            if self.migration_query_fails:
                raise SQLAlchemyError("migration table unavailable")
            return ReadinessResult(self.revisions)
        return ReadinessResult(())


class ReadinessEngine:
    def __init__(
        self,
        revisions: tuple[str, ...],
        migration_query_fails: bool = False,
    ) -> None:
        self.connection = ReadinessConnection(revisions, migration_query_fails)

    def connect(self) -> ReadinessConnection:
        return self.connection


class ReadinessTests(TestCase):
    def setUp(self) -> None:
        self.client = TestClient(app)

    def test_reports_unconfigured_database(self) -> None:
        with patch.object(app.state, "database_engine", None, create=True):
            response = self.client.get("/api/ready")

        self.assertEqual(response.status_code, 503)
        self.assertEqual(
            response.json(),
            {
                "status": "not_ready",
                "database": "unconfigured",
                "migrations": "unknown",
            },
        )

    def test_reports_unavailable_database(self) -> None:
        with patch.object(
            app.state,
            "database_engine",
            UnavailableEngine(),
            create=True,
        ):
            response = self.client.get("/api/ready")

        self.assertEqual(response.status_code, 503)
        self.assertEqual(
            response.json(),
            {
                "status": "not_ready",
                "database": "unavailable",
                "migrations": "unknown",
            },
        )

    def test_reports_unavailable_migration_state(self) -> None:
        engine = ReadinessEngine((), migration_query_fails=True)
        with patch.object(app.state, "database_engine", engine, create=True):
            response = self.client.get("/api/ready")

        self.assertEqual(response.status_code, 503)
        self.assertEqual(
            response.json(),
            {
                "status": "not_ready",
                "database": "ok",
                "migrations": "unavailable",
            },
        )

    def test_reports_outdated_migrations(self) -> None:
        engine = ReadinessEngine(("old-head",))
        with (
            patch.object(app.state, "database_engine", engine, create=True),
            patch(
                "app.readiness.get_expected_migration_heads",
                return_value=frozenset({"current-head"}),
            ),
        ):
            response = self.client.get("/api/ready")

        self.assertEqual(response.status_code, 503)
        self.assertEqual(
            response.json(),
            {
                "status": "not_ready",
                "database": "ok",
                "migrations": "outdated",
            },
        )

    def test_reports_current_database(self) -> None:
        engine = ReadinessEngine(("current-head",))
        with (
            patch.object(app.state, "database_engine", engine, create=True),
            patch(
                "app.readiness.get_expected_migration_heads",
                return_value=frozenset({"current-head"}),
            ),
        ):
            response = self.client.get("/api/ready")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(),
            {
                "status": "ok",
                "database": "ok",
                "migrations": "ok",
            },
        )
