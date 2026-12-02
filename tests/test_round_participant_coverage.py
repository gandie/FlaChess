import unittest
from decimal import Decimal
from types import SimpleNamespace
from typing import AsyncIterator

from authentication import authenticate_operator
from fastapi.testclient import TestClient
from sqlalchemy.exc import IntegrityError
from starlette.requests import Request

from app.admin import GameAdmin, RoundParticipantAdmin
from app.database import get_session
from app.main import app
from app.models import Game, ParticipationType, RoundParticipant
from test_tournament_round_routes import RoundSession


class RoundParticipantRecoveryTests(unittest.TestCase):
    def setUp(self) -> None:
        self.client = TestClient(app)
        authenticate_operator(self.client)

    def tearDown(self) -> None:
        app.dependency_overrides.clear()

    @staticmethod
    def use_session(session: RoundSession) -> None:
        async def override_session() -> AsyncIterator[RoundSession]:
            yield session

        app.dependency_overrides[get_session] = override_session

    def test_create_reports_missing_round_and_participant(self) -> None:
        cases = (
            ([None, 4], "Tournament round not found"),
            ([4, None], "Section participant not found"),
        )
        for section_ids, detail in cases:
            with self.subTest(detail=detail):
                session = RoundSession(section_ids)
                self.use_session(session)

                response = self.client.post(
                    "/api/round-participants",
                    json={
                        "round_id": 8,
                        "participant_id": 9,
                        "participation_type": "bye",
                        "score_awarded": 1,
                    },
                )

                self.assertEqual(response.status_code, 404)
                self.assertEqual(response.json()["detail"], detail)
                self.assertIsNone(session.added)

    def test_create_rolls_back_constraint_failure(self) -> None:
        session = RoundSession(
            [4, 4],
            commit_error=IntegrityError("insert", {}, Exception("duplicate")),
        )
        self.use_session(session)

        response = self.client.post(
            "/api/round-participants",
            json={
                "round_id": 8,
                "participant_id": 9,
                "participation_type": "bye",
                "score_awarded": 1,
            },
        )

        self.assertEqual(response.status_code, 409)
        self.assertIn("constraint", response.json()["detail"])
        self.assertTrue(session.rolled_back)

    def test_update_applies_non_paired_award(self) -> None:
        record = self.participant_record()
        session = RoundSession([4, 4], record)
        self.use_session(session)

        response = self.client.patch(
            "/api/round-participants/11",
            json={"participation_type": "bye", "score_awarded": 1},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(record.participation_type, ParticipationType.BYE)
        self.assertEqual(record.score_awarded, Decimal("1"))
        self.assertTrue(session.committed)

    def test_update_rejects_missing_record_and_paired_score(self) -> None:
        session = RoundSession([])
        self.use_session(session)
        missing = self.client.patch(
            "/api/round-participants/404",
            json={"score_awarded": 1},
        )
        self.assertEqual(missing.status_code, 404)

        session = RoundSession([4, 4], self.participant_record())
        self.use_session(session)
        invalid = self.client.patch(
            "/api/round-participants/11",
            json={"score_awarded": 1},
        )
        self.assertEqual(invalid.status_code, 422)
        self.assertFalse(session.committed)

    @staticmethod
    def participant_record() -> RoundParticipant:
        return RoundParticipant(
            id=11,
            round_id=8,
            participant_id=9,
            participation_type=ParticipationType.PAIRED,
        )


class TournamentRoundAdminRecoveryTests(unittest.IsolatedAsyncioTestCase):
    async def test_admin_rejects_missing_game_inputs_and_same_participant(
        self,
    ) -> None:
        view = SimpleNamespace(session_maker=lambda: RoundSession([]))
        request = Request({"type": "http"})

        with self.assertRaisesRegex(ValueError, "Round and both"):
            await GameAdmin.on_model_change(
                view,
                {"round": 8},
                Game(),
                True,
                request,
            )
        with self.assertRaisesRegex(ValueError, "must be different"):
            await GameAdmin.on_model_change(
                view,
                {
                    "round": 8,
                    "white_participant": 9,
                    "black_participant": 9,
                },
                Game(),
                True,
                request,
            )

    async def test_admin_rejects_missing_game_entities(self) -> None:
        cases = (
            ([None, 4, 4], "Round no longer exists"),
            ([4, None, 4], "participant no longer exists"),
        )
        for section_ids, message in cases:
            with self.subTest(message=message):
                view = admin_view(section_ids)
                with self.assertRaisesRegex(ValueError, message):
                    await GameAdmin.on_model_change(
                        view,
                        {
                            "round": 8,
                            "white_participant": 9,
                            "black_participant": 10,
                        },
                        Game(),
                        True,
                        Request({"type": "http"}),
                    )

    async def test_admin_accepts_matching_round_member(self) -> None:
        await RoundParticipantAdmin.on_model_change(
            admin_view([4, 4]),
            {
                "round": 8,
                "participant": 9,
                "participation_type": ParticipationType.PAIRED,
                "score_awarded": None,
            },
            RoundParticipant(),
            True,
            Request({"type": "http"}),
        )

    async def test_admin_rejects_missing_round_participation_inputs(self) -> None:
        with self.assertRaisesRegex(ValueError, "required"):
            await RoundParticipantAdmin.on_model_change(
                admin_view([]),
                {"round": 8},
                RoundParticipant(),
                True,
                Request({"type": "http"}),
            )

    async def test_admin_rejects_deleted_or_foreign_entities(self) -> None:
        for section_ids, message in (
            ([None, 4], "no longer exists"),
            ([4, 5], "round's section"),
        ):
            with self.subTest(message=message):
                with self.assertRaisesRegex(ValueError, message):
                    await RoundParticipantAdmin.on_model_change(
                        admin_view(section_ids),
                        {"round": 8, "participant": 9},
                        RoundParticipant(),
                        True,
                        Request({"type": "http"}),
                    )


def admin_view(section_ids: list[int | None]) -> SimpleNamespace:
    return SimpleNamespace(
        session_maker=lambda values=section_ids: RoundSession(values),
    )
