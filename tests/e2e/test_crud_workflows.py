from __future__ import annotations

import base64
from uuid import uuid4

import pytest
from playwright.sync_api import Page, expect

from conftest import E2eRecords


pytestmark = pytest.mark.e2e

AVATAR = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII=",
)


def create_player(records: E2eRecords, name: str) -> int:
    response = records.request.post(
        f"{records.base_url}/api/players",
        data={"name": name},
    )
    assert response.ok
    players = records.request.get(
        f"{records.base_url}/api/player-summaries",
    ).json()
    player_id = int(next(player["id"] for player in players if player["name"] == name))
    return records.track_player(player_id)


def create_tournament(
    records: E2eRecords,
    name: str,
    opening_phase: str = "swiss",
) -> int:
    page = records.request
    response = page.post(
        f"{records.base_url}/api/tournaments",
        data={"name": name, "description": None, "time_control": None},
    )
    assert response.ok
    tournament_id = records.track_tournament(int(response.json()["id"]))
    if opening_phase:
        phase = page.post(
            f"{records.base_url}/api/tournament-phases",
            data={
                "tournament_id": tournament_id,
                "sequence": 1,
                "format": opening_phase,
            },
        )
        assert phase.ok
    return tournament_id


def test_player_create_edit_avatar_and_delete(
    app_page: Page,
    base_url: str,
    e2e_records: E2eRecords,
) -> None:
    suffix = uuid4().hex[:8]
    original_name = f"E2E CRUD Player {suffix}"
    updated_name = f"{original_name} Updated"

    app_page.get_by_test_id("primary-navigation").get_by_role(
        "link",
        name="Players",
    ).click()
    create_form = app_page.get_by_test_id("player-create-form")
    create_form.get_by_label("Player name").fill(original_name)
    create_form.get_by_label("Avatar").set_input_files(
        {
            "name": "avatar.png",
            "mimeType": "image/png",
            "buffer": AVATAR,
        },
    )
    expect(create_form).to_contain_text("Avatar ready to save")
    with app_page.expect_response(
        lambda response: (
            response.request.method == "POST"
            and response.url.endswith("/api/players")
        ),
    ) as response_info:
        create_form.get_by_role("button", name="Create player").click()
    assert response_info.value.ok
    players = app_page.request.get(f"{base_url}/api/player-summaries").json()
    player_id = e2e_records.track_player(
        int(
            next(
                player["id"]
                for player in players
                if player["name"] == original_name
            ),
        ),
    )

    player_row = app_page.get_by_test_id("player-directory").get_by_role(
        "row",
    ).filter(has_text=original_name)
    expect(player_row).to_be_visible()
    expect(player_row.locator("img")).to_be_visible()
    player_row.get_by_role("button", name="Edit").click()

    edit_form = app_page.get_by_test_id("player-edit-form")
    edit_form.get_by_label("Player name").fill(updated_name)
    with app_page.expect_response(
        lambda response: (
            response.request.method == "PATCH"
            and response.url.endswith(f"/api/players/{player_id}")
        ),
    ):
        edit_form.get_by_role("button", name="Save player").click()
    expect(
        app_page.get_by_test_id("player-directory").get_by_role("row").filter(
            has_text=updated_name,
        ),
    ).to_be_visible()

    deleted = app_page.request.delete(f"{base_url}/api/players/{player_id}")
    assert deleted.ok
    e2e_records.player_ids.remove(player_id)
    assert not app_page.request.get(f"{base_url}/api/players/{player_id}").ok


def test_tournament_create_edit_and_delete(
    app_page: Page,
    base_url: str,
    e2e_records: E2eRecords,
) -> None:
    suffix = uuid4().hex[:8]
    original_name = f"E2E CRUD Tournament {suffix}"
    updated_name = f"{original_name} Updated"

    app_page.get_by_test_id("primary-navigation").get_by_role(
        "link",
        name="Tournaments",
    ).click()
    create_form = app_page.get_by_test_id("tournament-create-form")
    create_form.get_by_label("Tournament name").fill(original_name)
    create_form.get_by_label("Time control").fill("5 min + 3 sec")
    with app_page.expect_response(
        lambda response: (
            response.request.method == "POST"
            and response.url.endswith("/api/tournaments")
        ),
    ) as response_info:
        create_form.get_by_role("button", name="Create draft").click()
    assert response_info.value.ok
    tournament_id = e2e_records.track_tournament(
        int(response_info.value.json()["id"]),
    )

    expect(app_page.get_by_test_id("page-title")).to_have_text(original_name)
    expect(app_page.get_by_test_id("tournament-overview-page")).to_contain_text(
        "Draft",
    )
    expect(app_page.get_by_test_id("tournament-overview-page")).to_contain_text(
        "No phases",
    )
    app_page.locator("summary").filter(
        has_text="Edit tournament metadata",
    ).click()
    edit_card = app_page.locator(".tournament-summary-card")
    edit_card.get_by_label("Tournament name").fill(updated_name)
    edit_card.get_by_label("Description").fill("Edited by the E2E operator journey.")
    edit_card.get_by_label("Starts").fill("2026-12-01T18:00")
    edit_card.get_by_label("Ends").fill("2026-12-01T22:00")
    with app_page.expect_response(
        lambda response: (
            response.request.method == "PATCH"
            and response.url.endswith(f"/api/tournaments/{tournament_id}")
        ),
    ):
        edit_card.get_by_role("button", name="Save metadata").click()
    expect(app_page.get_by_test_id("page-title")).to_have_text(updated_name)
    expect(edit_card.get_by_label("Description")).to_have_value(
        "Edited by the E2E operator journey.",
    )

    deleted = app_page.request.delete(
        f"{base_url}/api/tournaments/{tournament_id}",
    )
    assert deleted.ok
    e2e_records.tournament_ids.remove(tournament_id)
    assert not app_page.request.get(
        f"{base_url}/api/tournaments/{tournament_id}",
    ).ok
