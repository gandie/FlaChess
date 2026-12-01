import os
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

import pytest
from dotenv import load_dotenv
from playwright.sync_api import APIRequestContext, Page, Playwright

load_dotenv(Path(__file__).resolve().parents[2] / ".env", override=False)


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
    return os.getenv("E2E_BASE_URL", "https://localhost").rstrip("/")


@pytest.fixture(scope="session")
def browser_context_args(
    browser_context_args: dict[str, object],
    base_url: str,
) -> dict[str, object]:
    return {
        **browser_context_args,
        "ignore_https_errors": base_url.startswith("https://"),
    }


def operator_password() -> str:
    return os.getenv("OPERATOR_PASSWORD", "development-only-change-me")


@pytest.fixture
def operator_request(
    playwright: Playwright,
    base_url: str,
) -> Iterator[APIRequestContext]:
    request = playwright.request.new_context(
        base_url=base_url,
        ignore_https_errors=base_url.startswith("https://"),
    )
    login = request.post(
        "/api/auth/login",
        data={"password": operator_password()},
    )
    assert login.ok, f"Operator API login failed: {login.status} {login.text()}"
    session = request.get("/api/auth/session")
    assert session.ok
    assert session.json() == {"role": "OPERATOR"}
    yield request
    request.dispose()


@pytest.fixture
def app_page(page: Page, base_url: str) -> Iterator[Page]:
    errors: list[str] = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on("dialog", lambda dialog: dialog.accept())
    page.goto(base_url, wait_until="domcontentloaded")
    login = page.evaluate(
        """async ([url, password]) => {
          const response = await fetch(`${url}/api/auth/login`, {
            method: "POST",
            headers: { "content-type": "application/json" },
            body: JSON.stringify({ password }),
          });
          return {
            ok: response.ok,
            status: response.status,
            body: await response.text(),
          };
        }""",
        [base_url, operator_password()],
    )
    assert login["ok"], f"Operator browser login failed: {login}"
    session = page.evaluate(
        """async (url) => {
          const response = await fetch(`${url}/api/auth/session`);
          return { ok: response.ok, body: await response.json() };
        }""",
        base_url,
    )
    assert session == {"ok": True, "body": {"role": "OPERATOR"}}, session
    page.reload(wait_until="domcontentloaded")
    yield page
    assert not errors, f"Uncaught browser errors: {errors}"


@pytest.fixture
def e2e_records(
    operator_request: APIRequestContext,
    app_page: Page,
    base_url: str,
) -> Iterator[E2eRecords]:
    records = E2eRecords(operator_request, base_url, [], [])
    yield records
    records.cleanup()
