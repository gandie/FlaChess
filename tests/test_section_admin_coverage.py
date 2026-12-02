import unittest
from types import SimpleNamespace

from starlette.requests import Request

from app.admin import SectionParticipantAdmin
from app.models import SectionParticipant
from test_tournament_structure_routes import StructureSession


class SectionParticipantAdminCoverageTests(unittest.IsolatedAsyncioTestCase):
    async def test_admin_rejects_missing_membership_inputs(self) -> None:
        with self.assertRaisesRegex(ValueError, "required"):
            await SectionParticipantAdmin.on_model_change(
                admin_view([]),
                {"section": 3},
                SectionParticipant(),
                True,
                Request({"type": "http"}),
            )

    async def test_admin_accepts_existing_membership_for_same_tournament(
        self,
    ) -> None:
        membership = SectionParticipant(id=7, participant_id=2, section_id=3)

        await SectionParticipantAdmin.on_model_change(
            admin_view([1, 1, None]),
            {"seed_position": ""},
            membership,
            False,
            Request({"type": "http"}),
        )

    async def test_admin_rejects_deleted_membership_entities(self) -> None:
        for tournament_ids in ([None, 1, None], [1, None, None]):
            with self.subTest(tournament_ids=tournament_ids):
                with self.assertRaisesRegex(ValueError, "no longer exists"):
                    await SectionParticipantAdmin.on_model_change(
                        admin_view(tournament_ids),
                        {"participant": 2, "section": 3},
                        SectionParticipant(),
                        True,
                        Request({"type": "http"}),
                    )


def admin_view(tournament_ids: list[int | None]) -> SimpleNamespace:
    return SimpleNamespace(
        session_maker=lambda values=tournament_ids: StructureSession(values),
    )
