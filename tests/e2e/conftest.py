import os
from collections.abc import Iterator
from dataclasses import dataclass

import pytest
from playwright.sync_api import APIRequestContext, Page


@dataclass
class E2eRecords:
    request: APIRequestContext
    base_url: str
    player_ids: list[int]
    tournament_ids: list[int]

    def track_player(self, player_id: int) -> int:
        self.player_ids.append(player_id)
        return player_id

    def track_tournament(self, tournament_id: int) -> int:
        self.tournament_ids.append(tournament_id)
        return tournament_id

    def cleanup(self) -> None:
        for tournament_id in reversed(self.tournament_ids):
            response = self.request.delete(
                f"{self.base_url}/api/tournaments/{tournament_id}",
            )
            assert response.ok, (
                f"Could not clean tournament {tournament_id}: "
                f"{response.status} {response.text()}"
            )
        for player_id in reversed(self.player_ids):
            response = self.request.delete(
                f"{self.base_url}/api/players/{player_id}",
            )
            assert response.ok, (
                f"Could not clean player {player_id}: "
                f"{response.status} {response.text()}"
            )


@pytest.fixture(scope="session")
def base_url() -> str:
    return os.getenv("E2E_BASE_URL", "http://127.0.0.1:8000").rstrip("/")


@pytest.fixture
def app_page(page: Page, base_url: str) -> Iterator[Page]:
    errors: list[str] = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on("dialog", lambda dialog: dialog.accept())
    login = page.request.post(
        f"{base_url}/api/auth/login",
        data={
            "password": os.getenv(
                "OPERATOR_PASSWORD",
                "development-only-change-me",
            ),
        },
    )
    assert login.ok, f"Operator login failed: {login.status} {login.text()}"
    page.goto(base_url, wait_until="domcontentloaded")
    yield page
    assert not errors, f"Uncaught browser errors: {errors}"


@pytest.fixture
def e2e_records(app_page: Page, base_url: str) -> Iterator[E2eRecords]:
    records = E2eRecords(app_page.request, base_url, [], [])
    yield records
    records.cleanup()
