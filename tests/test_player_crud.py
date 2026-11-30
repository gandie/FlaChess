import os
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.admin import TournamentParticipantAdmin
from app.main import app


class AvailableConnection:
    async def __aenter__(self) -> "AvailableConnection":
        return self

    async def __aexit__(self, *args: object) -> None:
        return None

    async def execute(self, statement: object) -> None:
        return None


class AvailableEngine:
    def connect(self) -> AvailableConnection:
        return AvailableConnection()

    async def dispose(self) -> None:
        return None


class EmptyScalars:
    def unique(self) -> "EmptyScalars":
        return self

    def all(self) -> list[object]:
        return []


class EmptyResult:
    def scalars(self) -> EmptyScalars:
        return EmptyScalars()


class EmptyAsyncSession:
    async def __aenter__(self) -> "EmptyAsyncSession":
        return self

    async def __aexit__(self, *args: object) -> None:
        return None

    async def execute(self, statement: object) -> EmptyResult:
        return EmptyResult()


class EmptyAsyncSessionMaker:
    class_ = AsyncSession

    def __call__(self) -> EmptyAsyncSession:
        return EmptyAsyncSession()


class PlayerCrudAdminTests(unittest.TestCase):
    def test_player_crud_routes_are_registered(self) -> None:
        paths = app.openapi()["paths"]

        self.assertIn("/api/players", paths)
        self.assertIn("/api/players/{id}", paths)
        self.assertIn("get", paths["/api/players"])
        self.assertIn("post", paths["/api/players"])
        self.assertIn("get", paths["/api/players/{id}"])
        self.assertIn("patch", paths["/api/players/{id}"])
        self.assertIn("delete", paths["/api/players/{id}"])

    def test_sqladmin_mount_is_added_when_database_is_available(self) -> None:
        engine = AvailableEngine()
        with (
            patch.dict(
                os.environ,
                {
                    "DATABASE_URL": "postgresql+asyncpg://user:password@localhost/db",
                    "OPERATOR_PASSWORD": "operator-password",
                    "OPERATOR_SESSION_SECRET": ("0123456789abcdef0123456789abcdef"),
                    "OPERATOR_SESSION_SECURE_COOKIE": "false",
                },
            ),
            patch("app.main.create_async_engine", return_value=engine),
            patch("app.main.async_sessionmaker", return_value=object()),
        ):
            with TestClient(app) as client:
                response = client.get("/api/health")
                anonymous_index = client.get("/admin/", follow_redirects=False)
                anonymous_delete = client.delete(
                    "/admin/player/delete",
                    follow_redirects=False,
                )
                login = client.post(
                    "/api/auth/login",
                    json={"password": "operator-password"},
                )
                operator_index = client.get("/admin/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(anonymous_index.status_code, 302)
        self.assertTrue(anonymous_index.headers["location"].endswith("/admin/login"))
        self.assertEqual(anonymous_delete.status_code, 302)
        self.assertTrue(anonymous_delete.headers["location"].endswith("/admin/login"))
        self.assertEqual(login.status_code, 200)
        self.assertEqual(operator_index.status_code, 200)
        mount_paths = {getattr(route, "path", None) for route in app.routes}
        self.assertIn("/admin", mount_paths)

    def test_sqladmin_login_uses_shared_operator_session(self) -> None:
        engine = AvailableEngine()
        with (
            patch.dict(
                os.environ,
                {
                    "DATABASE_URL": "postgresql+asyncpg://user:password@localhost/db",
                    "OPERATOR_PASSWORD": "operator-password",
                    "OPERATOR_SESSION_SECRET": ("0123456789abcdef0123456789abcdef"),
                    "OPERATOR_SESSION_SECURE_COOKIE": "false",
                },
            ),
            patch("app.main.create_async_engine", return_value=engine),
            patch("app.main.async_sessionmaker", return_value=object()),
        ):
            with TestClient(app) as client:
                login = client.post(
                    "/admin/login",
                    data={"username": "unused", "password": "operator-password"},
                    follow_redirects=False,
                )
                session = client.get("/api/auth/session")
                logout = client.get("/admin/logout", follow_redirects=False)
                session_after_logout = client.get("/api/auth/session")

        self.assertEqual(login.status_code, 302)
        self.assertEqual(session.json(), {"role": "OPERATOR"})
        self.assertEqual(logout.status_code, 302)
        self.assertEqual(session_after_logout.json(), {"role": "PUBLIC"})

    def test_tournament_participant_admin_uses_relationship_fields(self) -> None:
        admin = TournamentParticipantAdmin()
        admin.session_maker = EmptyAsyncSessionMaker()
        form_class = self.run_async(admin.scaffold_form())

        self.assertIn("tournament", form_class.__dict__)
        self.assertIn("player", form_class.__dict__)
        self.assertNotIn("tournament_id", form_class.__dict__)
        self.assertNotIn("player_id", form_class.__dict__)

    @staticmethod
    def run_async(operation: object) -> object:
        import asyncio

        return asyncio.run(operation)
