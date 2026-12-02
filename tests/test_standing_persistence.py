import unittest
from decimal import Decimal
from types import SimpleNamespace
from typing import AsyncIterator, Callable
from unittest.mock import AsyncMock, Mock, patch

from authentication import authenticate_operator
from fastapi.testclient import TestClient

from app.database import get_session
from app.main import app
from app.models import (
    Game,
    ParticipationType,
    RoundParticipant,
    SectionParticipant,
    SectionStanding,
    SectionTiebreak,
    TournamentRound,
    TournamentSection,
)
from app.standings.persistence import (
    load_snapshot_inputs,
    replace_snapshot,
    round_games,
    round_records,
    section_rounds,
    snapshot_rows,
    validate_through_round,
)
from app.standings.types import (
    CalculatedStanding,
    StandingComputationError,
    StandingInputNotFoundError,
)
from app.tournament_standings import recompute_section_standings


class ScalarRows:
    def __init__(self, rows: list[object]) -> None:
        self.rows = rows

    def all(self) -> list[object]:
        return self.rows


def session_override(
    session: object,
) -> Callable[[], AsyncIterator[object]]:
    async def override() -> AsyncIterator[object]:
        yield session

    return override


def standing_rule() -> SectionTiebreak:
    return SectionTiebreak(
        id=7,
        section_id=9,
        code="buchholz",
        sequence=1,
        is_active=True,
    )


def snapshot_fixture() -> tuple[
    SectionParticipant,
    TournamentRound,
    Game,
    RoundParticipant,
    SectionTiebreak,
]:
    participant = SectionParticipant(id=5, participant_id=2, section_id=9)
    round_ = TournamentRound(id=4, section_id=9, number=2)
    game = Game(
        round_id=4,
        white_participant_id=5,
        black_participant_id=6,
    )
    record = RoundParticipant(
        round_id=4,
        participant_id=6,
        participation_type=ParticipationType.BYE,
        score_awarded=Decimal("1"),
    )
    return participant, round_, game, record, standing_rule()


class SectionStandingPersistenceTests(unittest.IsolatedAsyncioTestCase):
    async def test_validate_through_round_rejects_missing_inputs(self) -> None:
        section = TournamentSection(id=9, phase_id=2, name="Open", sequence=1)

        with self.assertRaisesRegex(StandingInputNotFoundError, "section not found"):
            await validate_through_round(
                9,
                None,
                SimpleNamespace(get=AsyncMock(return_value=None)),
            )
        with self.assertRaisesRegex(StandingInputNotFoundError, "round not found"):
            await validate_through_round(
                9,
                4,
                SimpleNamespace(get=AsyncMock(side_effect=[section, None])),
            )

    async def test_validate_through_round_rejects_foreign_round(self) -> None:
        section = TournamentSection(id=9, phase_id=2, name="Open", sequence=1)
        foreign = TournamentRound(id=4, section_id=10, number=1)
        session = SimpleNamespace(get=AsyncMock(side_effect=[section, foreign]))

        with self.assertRaisesRegex(StandingComputationError, "does not belong"):
            await validate_through_round(9, 4, session)

    async def test_validate_through_round_accepts_snapshot_scope(self) -> None:
        section = TournamentSection(id=9, phase_id=2, name="Open", sequence=1)
        round_ = TournamentRound(id=4, section_id=9, number=2)

        whole = await validate_through_round(
            9,
            None,
            SimpleNamespace(get=AsyncMock(return_value=section)),
        )
        scoped = await validate_through_round(
            9,
            4,
            SimpleNamespace(get=AsyncMock(side_effect=[section, round_])),
        )

        self.assertIsNone(whole)
        self.assertIs(scoped, round_)

    async def test_load_snapshot_inputs_composes_persistence_queries(self) -> None:
        participant, round_, game, record, rule = snapshot_fixture()
        session = SimpleNamespace(
            scalars=AsyncMock(
                side_effect=[ScalarRows([participant]), ScalarRows([rule])],
            ),
        )

        with (
            patch(
                "app.standings.persistence.section_rounds",
                new=AsyncMock(return_value=[round_]),
            ),
            patch(
                "app.standings.persistence.round_games",
                new=AsyncMock(return_value=[game]),
            ),
            patch(
                "app.standings.persistence.round_records",
                new=AsyncMock(return_value=[record]),
            ),
        ):
            inputs = await load_snapshot_inputs(9, round_, session)

        self.assertEqual(list(inputs.participants), [participant])
        self.assertEqual(list(inputs.rounds), [round_])
        self.assertEqual(list(inputs.games), [game])
        self.assertEqual(list(inputs.records), [record])
        self.assertEqual(list(inputs.rules), [rule])

    async def test_round_queries_handle_empty_and_populated_sets(self) -> None:
        _, round_, game, record, _ = snapshot_fixture()
        session = SimpleNamespace(
            scalars=AsyncMock(
                side_effect=[
                    ScalarRows([round_]),
                    ScalarRows([game]),
                    ScalarRows([record]),
                ],
            ),
        )

        self.assertEqual(await section_rounds(9, round_, session), [round_])
        self.assertEqual(await round_games([4], session), [game])
        self.assertEqual(await round_records([4], session), [record])
        self.assertEqual(await round_games([], session), [])
        self.assertEqual(await round_records([], session), [])

    async def test_replace_snapshot_targets_only_requested_scope(self) -> None:
        calculated = [self.calculated(5, Decimal("1"))]

        for through_round_id in (None, 4):
            with self.subTest(through_round_id=through_round_id):
                session = SimpleNamespace(
                    execute=AsyncMock(),
                    add_all=Mock(),
                    flush=AsyncMock(),
                )
                rows = await replace_snapshot(
                    9,
                    through_round_id,
                    calculated,
                    [standing_rule()],
                    session,
                )

                self.assertEqual(rows[0].through_round_id, through_round_id)
                self.assertEqual(rows[0].values[0].tiebreak_id, 7)
                session.execute.assert_awaited_once()
                session.add_all.assert_called_once_with(rows)
                session.flush.assert_awaited_once()

    @staticmethod
    def calculated(participant_id: int, points: Decimal) -> CalculatedStanding:
        return CalculatedStanding(
            participant_id=participant_id,
            rank=1,
            points=points,
            wins=1,
            draws=0,
            losses=0,
            values={7: Decimal("0.5")},
        )

    def test_snapshot_rows_copy_values_with_one_timestamp(self) -> None:
        calculated = [
            self.calculated(5, Decimal("1")),
            self.calculated(6, Decimal("0")),
        ]

        rows = snapshot_rows(9, 4, calculated, [standing_rule()])

        self.assertEqual([row.participant_id for row in rows], [5, 6])
        self.assertEqual(rows[0].computed_at, rows[1].computed_at)
        self.assertEqual(rows[1].values[0].value, Decimal("0.5"))

    async def test_recompute_orchestrates_snapshot_lifecycle(self) -> None:
        session = SimpleNamespace()
        round_ = TournamentRound(id=4, section_id=9, number=2)
        inputs = SimpleNamespace(
            participants=[object()],
            rounds=[round_],
            games=[],
            records=[],
            rules=[],
        )
        calculated = [Mock()]
        persisted = [SectionStanding(id=12)]

        with (
            patch(
                "app.tournament_standings.validate_through_round",
                new=AsyncMock(return_value=round_),
            ) as validate,
            patch(
                "app.tournament_standings.load_snapshot_inputs",
                new=AsyncMock(return_value=inputs),
            ) as load,
            patch(
                "app.tournament_standings.calculate_standings",
                return_value=calculated,
            ) as calculate,
            patch(
                "app.tournament_standings.replace_snapshot",
                new=AsyncMock(return_value=persisted),
            ) as replace,
        ):
            result = await recompute_section_standings(9, session, 4)

        self.assertEqual(result, persisted)
        validate.assert_awaited_once_with(9, 4, session)
        load.assert_awaited_once_with(9, round_, session)
        calculate.assert_called_once()
        replace.assert_awaited_once_with(9, 4, calculated, [], session)


class SectionStandingRecoveryRouteTests(unittest.TestCase):
    def setUp(self) -> None:
        self.client = TestClient(app)
        authenticate_operator(self.client)

    def tearDown(self) -> None:
        app.dependency_overrides.clear()

    def test_standing_read_validates_snapshot_scope(self) -> None:
        section = TournamentSection(id=9, phase_id=2, name="Open", sequence=1)
        cases = (
            ([None], "Tournament section not found", 404),
            ([section, None], "Tournament round not found", 404),
            (
                [section, TournamentRound(id=4, section_id=10, number=1)],
                "Through-round does not belong to the section",
                409,
            ),
        )
        for entities, detail, expected_status in cases:
            with self.subTest(detail=detail):
                session = SimpleNamespace(get=AsyncMock(side_effect=entities))
                app.dependency_overrides[get_session] = session_override(session)
                response = self.client.get(
                    "/api/tournament-sections/9/standings?through_round_id=4",
                )

                self.assertEqual(response.status_code, expected_status)
                self.assertEqual(response.json()["detail"], detail)

    def test_recompute_rolls_back_input_and_computation_failures(self) -> None:
        cases = (
            (StandingInputNotFoundError("Tournament section not found"), 404),
            (StandingComputationError("Cannot compute standings"), 409),
        )
        for error, expected_status in cases:
            with self.subTest(expected_status=expected_status):
                session = SimpleNamespace(
                    commit=AsyncMock(),
                    rollback=AsyncMock(),
                )
                app.dependency_overrides[get_session] = session_override(session)
                with patch(
                    "app.api.recompute_section_standings",
                    new=AsyncMock(side_effect=error),
                ):
                    response = self.client.post(
                        "/api/tournament-sections/9/standings/recompute",
                    )

                self.assertEqual(response.status_code, expected_status)
                session.commit.assert_not_awaited()
                session.rollback.assert_awaited_once()
