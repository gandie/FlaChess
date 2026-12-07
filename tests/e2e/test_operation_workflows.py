from __future__ import annotations

import json
import re
from time import perf_counter
from uuid import uuid4

import pytest
from playwright.sync_api import Locator, Page, Response, expect

from conftest import E2eRecords
from test_crud_workflows import create_player

pytestmark = pytest.mark.e2e
AVATAR = (
    "data:image/png;base64,"
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AA"
    "QUBAScY42YAAAAASUVORK5CYII="
)


def create_draft_tournament(
    app_page: Page,
    e2e_records: E2eRecords,
    name: str,
) -> int:
    app_page.get_by_test_id("primary-navigation").get_by_role(
        "link",
        name="Tournaments",
    ).click()
    form = app_page.get_by_test_id("tournament-create-form")
    form.get_by_label("Tournament name").fill(name)
    form.get_by_label("Opening phase").select_option("swiss")
    with app_page.expect_response(
        lambda response: (
            response.request.method == "POST"
            and response.url.endswith("/api/tournaments")
        ),
    ) as response_info:
        form.get_by_role("button", name="Create draft").click()
    assert response_info.value.ok, (
        f"Tournament creation failed: {response_info.value.status} "
        f"{response_info.value.text()}"
    )
    return e2e_records.track_tournament(int(response_info.value.json()["id"]))


def configure_section(
    app_page: Page,
    player_names: list[str],
    planned_rounds: int,
) -> None:
    for player_name in player_names:
        with app_page.expect_response(
            lambda response: (
                response.request.method == "POST" and "/participants" in response.url
            ),
        ) as response_info:
            app_page.get_by_role(
                "button",
                name=f"Add {player_name} to the tournament",
            ).click()
        assert response_info.value.ok, (
            f"Participant registration failed: {response_info.value.status} "
            f"{response_info.value.text()}"
        )
        expect(
            app_page.get_by_role(
                "button",
                name=f"Remove {player_name} from the tournament",
            ),
        ).to_be_visible()
    phase = app_page.locator(".phase-card")
    phase.locator("summary").filter(has_text="Add another section").click()
    creator = phase.locator("details").filter(
        has=app_page.locator("summary", has_text="Add another section"),
    )
    creator.get_by_label("Section name").fill("Main section")
    creator.get_by_label("Planned rounds").fill(str(planned_rounds))
    with app_page.expect_response(
        lambda response: (
            response.request.method == "POST"
            and response.url.endswith("/api/tournament-sections")
        ),
    ) as response_info:
        creator.get_by_role("button", name="Add section").click()
    assert response_info.value.ok, (
        f"Section creation failed: {response_info.value.status} "
        f"{response_info.value.text()}"
    )
    section = phase.locator(".section-card").filter(
        has=app_page.get_by_role("heading", name="1. Main section"),
    )
    section.locator("summary").filter(
        has_text="Section roster and assignments",
    ).click()
    with app_page.expect_response(
        lambda response: (
            response.request.method == "POST"
            and response.url.endswith("/api/section-participants")
        ),
    ) as response_info:
        section.get_by_role(
            "button",
            name=f"Add all {len(player_names)} available players to Main section",
        ).click()
    assert response_info.value.ok, (
        f"Section assignment failed: {response_info.value.status} "
        f"{response_info.value.text()}"
    )
    expect(section).to_contain_text(
        "Every registered player is already assigned to this section.",
    )


def measure_result_save(
    app_page: Page,
    game: Locator,
) -> dict[str, object]:
    responses = []

    def capture_response(response: Response) -> None:
        if (
            "/api/games/" in response.url
            or response.url.endswith("/operation")
            or "/standings" in response.url
        ):
            responses.append(response)

    app_page.on("response", capture_response)
    started_at = perf_counter()
    try:
        with (
            app_page.expect_response(
                lambda response: (
                    response.request.method == "PATCH" and "/api/games/" in response.url
                ),
            ),
            app_page.expect_response(
                lambda response: (
                    response.request.method == "POST"
                    and "/standings/recompute?through_round_id=" in response.url
                ),
            ),
        ):
            game.get_by_role("button", name="Save game result").click()
        expect(
            app_page.get_by_role("table", name="Standings through round 1"),
        ).to_be_visible()
    finally:
        app_page.remove_listener("response", capture_response)
    elapsed_ms = (perf_counter() - started_at) * 1_000
    requests = [
        (response.request.method, response.url.split("/api/", 1)[1])
        for response in responses
    ]
    assert [method for method, _ in requests] == ["PATCH", "POST"], requests
    return {
        "request_count": len(responses),
        "elapsed_ms": round(elapsed_ms, 1),
        "request_bytes": sum(
            len((response.request.post_data or "").encode()) for response in responses
        ),
        "response_bytes": sum(len(response.body()) for response in responses),
        "requests": [
            {
                "method": response.request.method,
                "path": response.url.split("/api/", 1)[1],
                "request_bytes": len(
                    (response.request.post_data or "").encode(),
                ),
                "response_bytes": len(response.body()),
            }
            for response in responses
        ],
    }


def test_automated_round_completes_tournament_circle_and_public_display(
    app_page: Page,
    base_url: str,
    e2e_records: E2eRecords,
) -> None:
    suffix = uuid4().hex[:8]
    player_names = [
        f"E2E Operation A {suffix}",
        f"E2E Operation B {suffix}",
    ]
    player_ids = [
        create_player(e2e_records, player_name) for player_name in player_names
    ]
    tournament_name = f"E2E Full Tournament {suffix}"
    tournament_id = create_draft_tournament(
        app_page,
        e2e_records,
        tournament_name,
    )
    configure_section(app_page, player_names, planned_rounds=1)

    with app_page.expect_response(
        lambda response: (
            response.request.method == "POST"
            and response.url.endswith(
                f"/api/tournaments/{tournament_id}/activate",
            )
        ),
    ):
        app_page.get_by_role("button", name="Activate tournament").click()
    expect(app_page.get_by_test_id("tournament-overview-page")).to_contain_text(
        "Active",
    )
    app_page.get_by_role("link", name="Open section operation").click()
    expect(app_page.get_by_test_id("page-title")).to_have_text("Section")
    with app_page.expect_response(
        lambda response: (
            response.request.method == "POST"
            and "/api/tournament-sections/" in response.url
            and response.url.endswith("/activate")
        ),
    ):
        app_page.get_by_role("button", name="Activate section").click()
    expect(app_page.get_by_role("button", name="Finish section")).to_be_visible()

    with app_page.expect_response(
        lambda response: (
            response.request.method == "GET"
            and response.url.endswith("/pairing/preview")
        ),
    ):
        app_page.get_by_role("button", name="Preview next round").click()
    expect(app_page.get_by_role("heading", name="Preview round 1")).to_be_visible()
    expect(
        app_page.get_by_role("table", name="Round 1 pairing preview")
    ).to_be_visible()
    with app_page.expect_response(
        lambda response: (
            response.request.method == "POST"
            and response.url.endswith("/pairing/confirm")
        ),
    ):
        app_page.get_by_role("button", name="Confirm generation").click()
    expect(app_page).to_have_url(
        re.compile(
            rf"{re.escape(base_url)}/#/tournaments/"
            rf"{tournament_id}/sections/\d+/rounds/\d+",
        ),
    )

    game = app_page.locator(".game-record")
    expect(game).to_have_attribute("data-result-state", "incomplete")
    game.get_by_label("Result", exact=True).select_option("1:0")
    game.get_by_label("Comment").fill("Decisive game from the E2E workflow.")
    without_avatars = measure_result_save(app_page, game)
    expect(app_page.locator(".game-record")).to_have_attribute(
        "data-result-state",
        "recorded",
    )
    expect(
        app_page.get_by_role("table", name="Standings through round 1"),
    ).to_be_visible()
    expect(
        app_page.get_by_role("table", name="Standings through round 1").get_by_role(
            "row",
        ),
    ).to_have_count(3)
    for player_id in player_ids:
        response = e2e_records.request.patch(
            f"{base_url}/api/players/{player_id}",
            data={"avatar": AVATAR},
        )
        assert response.ok, f"Avatar update failed: {response.status} {response.text()}"
    with_avatars = measure_result_save(app_page, app_page.locator(".game-record"))
    print(
        json.dumps(
            {
                "result_entry_without_avatars": without_avatars,
                "result_entry_with_avatars": with_avatars,
            },
            indent=2,
        ),
    )

    with app_page.expect_response(
        lambda response: (
            response.request.method == "POST"
            and "/api/tournament-sections/" in response.url
            and response.url.endswith("/finish")
        ),
    ):
        app_page.get_by_role("button", name="Finish section").click()
    expect(
        app_page.get_by_role("heading", name="Final standings through round 1"),
    ).to_be_visible()

    app_page.get_by_test_id("page").get_by_role(
        "link",
        name="Overview",
        exact=True,
    ).click()
    with app_page.expect_response(
        lambda response: (
            response.request.method == "POST"
            and response.url.endswith(
                f"/api/tournaments/{tournament_id}/finish",
            )
        ),
    ):
        app_page.get_by_role("button", name="Finish tournament").click()
    expect(app_page.get_by_test_id("tournament-overview-page")).to_contain_text(
        "Finished",
    )

    app_page.goto(
        f"{base_url}/#/display/tournaments/{tournament_id}",
        wait_until="domcontentloaded",
    )
    expect(app_page.get_by_test_id("page-title")).to_have_text(tournament_name)
    expect(app_page.get_by_text("Tournament complete", exact=True)).to_be_visible()
    expect(app_page.get_by_text("The boards are closed.", exact=True)).to_be_visible()
    expect(app_page.get_by_role("button", name="Auto-refresh on")).to_be_visible()
    expect(app_page.get_by_role("button", name="Refresh display")).to_be_visible()
    for player in player_names:
        expect(app_page.get_by_text(player, exact=True).first).to_be_visible()


def seed_manual_operation(
    records: E2eRecords,
    tournament_name: str,
    player_names: list[str],
) -> tuple[int, int]:
    player_ids = [create_player(records, name) for name in player_names]
    tournament = records.request.post(
        f"{records.base_url}/api/tournaments",
        data={"name": tournament_name},
    )
    assert tournament.ok
    tournament_id = records.track_tournament(int(tournament.json()["id"]))
    phase = records.request.post(
        f"{records.base_url}/api/tournament-phases",
        data={
            "tournament_id": tournament_id,
            "sequence": 1,
            "format": "round_robin",
        },
    )
    assert phase.ok
    for player_id in player_ids:
        registration = records.request.post(
            f"{records.base_url}/api/tournaments/{tournament_id}/participants",
            data={"player_id": player_id},
        )
        assert registration.ok
    workspace = records.request.get(
        f"{records.base_url}/api/tournaments/{tournament_id}/workspace",
    ).json()
    phase_id = int(workspace["phases"][0]["id"])
    section = records.request.post(
        f"{records.base_url}/api/tournament-sections",
        data={"phase_id": phase_id, "name": "Manual", "sequence": 1},
    )
    assert section.ok
    workspace = records.request.get(
        f"{records.base_url}/api/tournaments/{tournament_id}/workspace",
    ).json()
    section_id = int(workspace["phases"][0]["sections"][0]["id"])
    registrations = records.request.get(
        f"{records.base_url}/api/tournaments/{tournament_id}/participants",
    ).json()
    for index, registration in enumerate(registrations, start=1):
        membership = records.request.post(
            f"{records.base_url}/api/section-participants",
            data={
                "participant_id": registration["registration_id"],
                "section_id": section_id,
                "seed_position": index,
            },
        )
        assert membership.ok
    assert records.request.post(
        f"{records.base_url}/api/tournaments/{tournament_id}/activate",
        data={},
    ).ok
    assert records.request.post(
        f"{records.base_url}/api/tournament-sections/{section_id}/activate",
        data={},
    ).ok
    return tournament_id, section_id


def test_manual_round_pairing_and_participation_controls(
    app_page: Page,
    base_url: str,
    e2e_records: E2eRecords,
) -> None:
    suffix = uuid4().hex[:8]
    players = [
        f"E2E Manual A {suffix}",
        f"E2E Manual B {suffix}",
        f"E2E Manual C {suffix}",
    ]
    tournament_id, section_id = seed_manual_operation(
        e2e_records,
        f"E2E Manual Tournament {suffix}",
        players,
    )
    app_page.goto(
        (f"{base_url}/#/tournaments/{tournament_id}" f"/sections/{section_id}"),
        wait_until="domcontentloaded",
    )
    expect(
        app_page.get_by_role("button", name="Preview next round"),
    ).to_have_count(0)

    app_page.get_by_label("Round number").fill("1")
    with app_page.expect_response(
        lambda response: (
            response.request.method == "POST"
            and response.url.endswith("/api/tournament-rounds")
        ),
    ):
        app_page.get_by_role("button", name="Create round").click()
    expect(app_page.get_by_role("heading", name="Round 1", exact=True)).to_be_visible()

    app_page.locator("summary").filter(has_text="Add a manual pairing").click()
    pairing = app_page.locator("details").filter(
        has=app_page.locator("summary", has_text="Add a manual pairing"),
    )
    pairing.get_by_label("White").select_option(label=players[0])
    pairing.get_by_label("Black").select_option(label=players[1])
    pairing.get_by_label("Result", exact=True).select_option("0.5:0.5")
    pairing.get_by_label("Comment").fill("Manual draw")
    with app_page.expect_response(
        lambda response: (
            response.request.method == "POST" and response.url.endswith("/api/games")
        ),
    ):
        pairing.get_by_role("button", name="Add pairing").click()
    expect(app_page.locator(".game-record")).to_have_attribute(
        "data-result-state",
        "recorded",
    )

    app_page.locator("summary").filter(
        has_text="Add a bye, unplayed round, or absence",
    ).click()
    participation = app_page.locator("details").filter(
        has=app_page.locator(
            "summary",
            has_text="Add a bye, unplayed round, or absence",
        ),
    )
    participation.get_by_label("Section member").select_option(label=players[2])
    participation.get_by_label("Participation").select_option("bye")
    participation.get_by_label("Awarded score").select_option("1")
    participation.get_by_label("Comment").fill("Full-point bye")
    with app_page.expect_response(
        lambda response: (
            response.request.method == "POST"
            and response.url.endswith("/api/round-participants")
        ),
    ):
        participation.get_by_role("button", name="Record participation").click()
    participation_record = app_page.locator(".operation-record").filter(
        has_text=players[2],
    )
    expect(participation_record.get_by_label("Comment")).to_have_value(
        "Full-point bye",
    )
    participation_record.get_by_label("Awarded score").select_option("0.5")
    with app_page.expect_response(
        lambda response: (
            response.request.method == "PATCH"
            and "/api/round-participants/" in response.url
        ),
    ):
        participation_record.get_by_role(
            "button",
            name="Save participation",
        ).click()
    participation_record = app_page.locator(".operation-record").filter(
        has_text=players[2],
    )
    expect(participation_record.get_by_label("Awarded score")).to_have_value(
        "0.5",
    )
    expect(
        app_page.get_by_role("table", name="Standings through round 1"),
    ).to_be_visible()
