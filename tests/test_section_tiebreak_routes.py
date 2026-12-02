import unittest
from types import SimpleNamespace
from typing import AsyncIterator

from authentication import authenticate_operator
from fastapi.testclient import TestClient
from sqlalchemy.exc import IntegrityError
from starlette.requests import Request

from app.admin import SectionTiebreakAdmin
from app.database import get_session
from app.main import app
from app.models import SectionLifecycle, SectionTiebreak, TournamentSection


class TiebreakSession:
    def __init__(
        self,
        scalar_values: list[object] | None = None,
        record: SectionTiebreak | None = None,
        commit_error: IntegrityError | None = None,
    ) -> None:
        self.scalar_values = iter(scalar_values or [])
        self.record = record
        self.added: SectionTiebreak | None = None
        self.committed = False
        self.rolled_back = False
        self.deleted = False
        self.commit_error = commit_error

    async def scalar(self, statement: object) -> object:
        return next(self.scalar_values)

    async def execute(self, statement: object) -> SimpleNamespace:
        return SimpleNamespace(all=lambda: [])

    async def get(
        self,
        model: type[SectionTiebreak],
        id: int,
    ) -> SectionTiebreak | None:
        return self.record

    def add(self, tiebreak: SectionTiebreak) -> None:
        tiebreak.id = 9
        self.added = tiebreak

    async def delete(self, tiebreak: SectionTiebreak) -> None:
        self.deleted = True

    async def commit(self) -> None:
        if self.commit_error is not None:
            raise self.commit_error
        self.committed = True

    async def rollback(self) -> None:
        self.rolled_back = True

    async def __aenter__(self) -> "TiebreakSession":
        return self

    async def __aexit__(self, *args: object) -> None:
        return None


class SectionTiebreakRouteTests(unittest.TestCase):
    def setUp(self) -> None:
        self.client = TestClient(app)
        authenticate_operator(self.client)

    def tearDown(self) -> None:
        app.dependency_overrides.clear()

    def use_session(self, session: TiebreakSession) -> None:
        async def override_session() -> AsyncIterator[TiebreakSession]:
            yield session

        app.dependency_overrides[get_session] = override_session

    def test_tiebreak_and_section_action_routes_are_registered(self) -> None:
        paths = app.openapi()["paths"]

        for path in (
            "/api/section-tiebreaks",
            "/api/section-tiebreaks/{id}",
            "/api/tournament-sections/{id}/activate",
            "/api/tournament-sections/{id}/finish",
        ):
            self.assertIn(path, paths)
        self.assertIn("delete", paths["/api/section-tiebreaks/{id}"])
        self.assertIn("post", paths["/api/tournament-sections/{id}/activate"])

    def test_draft_section_accepts_configuration(self) -> None:
        session = TiebreakSession([SectionLifecycle.DRAFT])
        self.use_session(session)

        response = self.client.post(
            "/api/section-tiebreaks",
            json={"section_id": 4, "code": "buchholz", "sequence": 1},
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["id"], 9)
        self.assertTrue(session.committed)

    def test_active_section_rejects_configuration_create(self) -> None:
        session = TiebreakSession([SectionLifecycle.ACTIVE])
        self.use_session(session)

        response = self.client.post(
            "/api/section-tiebreaks",
            json={"section_id": 4, "code": "buchholz", "sequence": 1},
        )

        self.assertEqual(response.status_code, 409)
        self.assertIn("locked", response.json()["detail"])
        self.assertIsNone(session.added)

    def test_missing_section_rejects_tiebreak_create(self) -> None:
        session = TiebreakSession([None])
        self.use_session(session)

        response = self.client.post(
            "/api/section-tiebreaks",
            json={"section_id": 404, "code": "buchholz", "sequence": 1},
        )

        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json()["detail"], "Tournament section not found")
        self.assertIsNone(session.added)

    def test_constraint_failure_rolls_back_tiebreak_create(self) -> None:
        session = TiebreakSession(
            [SectionLifecycle.DRAFT],
            commit_error=IntegrityError("insert", {}, Exception("duplicate")),
        )
        self.use_session(session)

        response = self.client.post(
            "/api/section-tiebreaks",
            json={"section_id": 4, "code": "buchholz", "sequence": 1},
        )

        self.assertEqual(response.status_code, 409)
        self.assertIn("constraint", response.json()["detail"])
        self.assertTrue(session.rolled_back)

    def test_update_applies_values_after_validating_target_section(self) -> None:
        record = SectionTiebreak(
            id=7,
            section_id=4,
            code="buchholz",
            sequence=1,
            is_active=True,
        )
        session = TiebreakSession(
            [SectionLifecycle.DRAFT, SectionLifecycle.DRAFT],
            record,
        )
        self.use_session(session)

        response = self.client.patch(
            "/api/section-tiebreaks/7",
            json={"section_id": 5, "sequence": 2},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(record.section_id, 5)
        self.assertEqual(record.sequence, 2)
        self.assertTrue(session.committed)

    def test_update_rejects_missing_record_and_locked_target_section(self) -> None:
        session = TiebreakSession(record=None)
        self.use_session(session)

        missing = self.client.patch(
            "/api/section-tiebreaks/404",
            json={"sequence": 2},
        )

        self.assertEqual(missing.status_code, 404)

        record = SectionTiebreak(
            id=7,
            section_id=4,
            code="buchholz",
            sequence=1,
        )
        session = TiebreakSession(
            [SectionLifecycle.DRAFT, SectionLifecycle.ACTIVE],
            record,
        )
        self.use_session(session)

        locked = self.client.patch(
            "/api/section-tiebreaks/7",
            json={"section_id": 5},
        )

        self.assertEqual(locked.status_code, 409)
        self.assertEqual(record.section_id, 4)
        self.assertFalse(session.committed)

    def test_active_section_rejects_configuration_delete(self) -> None:
        record = SectionTiebreak(
            id=7,
            section_id=4,
            code="buchholz",
            sequence=1,
        )
        session = TiebreakSession([SectionLifecycle.ACTIVE], record)
        self.use_session(session)

        response = self.client.delete("/api/section-tiebreaks/7")

        self.assertEqual(response.status_code, 409)
        self.assertFalse(session.deleted)
        self.assertFalse(session.committed)

    def test_delete_rejects_missing_record_and_removes_draft_record(self) -> None:
        session = TiebreakSession(record=None)
        self.use_session(session)

        missing = self.client.delete("/api/section-tiebreaks/404")

        self.assertEqual(missing.status_code, 404)

        record = SectionTiebreak(
            id=7,
            section_id=4,
            code="buchholz",
            sequence=1,
        )
        session = TiebreakSession([SectionLifecycle.DRAFT], record)
        self.use_session(session)

        response = self.client.delete("/api/section-tiebreaks/7")

        self.assertEqual(response.status_code, 204)
        self.assertTrue(session.deleted)
        self.assertTrue(session.committed)

    def test_section_activation_locks_tiebreaks(self) -> None:
        section = TournamentSection(
            id=4,
            phase_id=2,
            name="Open",
            sequence=1,
            lifecycle=SectionLifecycle.DRAFT,
        )
        session = TiebreakSession([section])
        self.use_session(session)

        response = self.client.post("/api/tournament-sections/4/activate")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["lifecycle"], "active")
        self.assertIsNotNone(response.json()["tie_break_locked_at"])
        self.assertTrue(session.committed)


class SectionTiebreakAdminTests(unittest.IsolatedAsyncioTestCase):
    async def test_admin_rejects_changes_to_active_section(self) -> None:
        session = TiebreakSession([SectionLifecycle.ACTIVE])
        view = SimpleNamespace(session_maker=lambda: session)

        with self.assertRaisesRegex(ValueError, "locked"):
            await SectionTiebreakAdmin.on_model_change(
                view,
                {"section": 4},
                SectionTiebreak(),
                True,
                Request({"type": "http"}),
            )

    async def test_admin_validates_existing_and_changed_sections_before_delete(
        self,
    ) -> None:
        current = SectionTiebreak(id=7, section_id=4)
        session = TiebreakSession(
            [SectionLifecycle.DRAFT, SectionLifecycle.DRAFT],
        )
        view = SimpleNamespace(session_maker=lambda: session)

        await SectionTiebreakAdmin.on_model_change(
            view,
            {"section": 5},
            current,
            False,
            Request({"type": "http"}),
        )

        delete_session = TiebreakSession([SectionLifecycle.DRAFT])
        delete_view = SimpleNamespace(session_maker=lambda: delete_session)
        await SectionTiebreakAdmin.on_model_delete(
            delete_view,
            current,
            Request({"type": "http"}),
        )

    async def test_admin_rejects_missing_section_on_change_and_delete(self) -> None:
        view = SimpleNamespace(session_maker=lambda: TiebreakSession())
        request = Request({"type": "http"})

        with self.assertRaisesRegex(ValueError, "Section is required"):
            await SectionTiebreakAdmin.on_model_change(
                view,
                {},
                SectionTiebreak(),
                True,
                request,
            )
        with self.assertRaisesRegex(ValueError, "Section is required"):
            await SectionTiebreakAdmin.on_model_delete(
                view,
                SectionTiebreak(),
                request,
            )


if __name__ == "__main__":
    unittest.main()
