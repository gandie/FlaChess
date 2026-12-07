from __future__ import annotations

from uuid import uuid4

import pytest
from playwright.sync_api import Page, expect

from conftest import E2eRecords
from test_crud_workflows import create_player, create_tournament

pytestmark = pytest.mark.e2e


def test_draft_setup_and_structure_controls_complete_a_full_cycle(
    app_page: Page,
    base_url: str,
    e2e_records: E2eRecords,
) -> None:
    suffix = uuid4().hex[:8]
    player_one = f"E2E Setup A {suffix}"
    player_two = f"E2E Setup B {suffix}"
    player_one_id = create_player(e2e_records, player_one)
    player_two_id = create_player(e2e_records, player_two)
    tournament_id = create_tournament(
        e2e_records,
        f"E2E Setup Tournament {suffix}",
        opening_phase="",
    )
    app_page.goto(
        f"{base_url}/#/tournaments/{tournament_id}",
        wait_until="domcontentloaded",
    )

    for player_name, player_id in (
        (player_one, player_one_id),
        (player_two, player_two_id),
    ):
        with app_page.expect_response(
            lambda response, expected_id=player_id: (
                response.request.method == "POST"
                and response.url.endswith(
                    f"/api/tournaments/{tournament_id}/participants",
                )
                and response.request.post_data_json
                and response.request.post_data_json["player_id"] == expected_id
            ),
        ):
            app_page.get_by_role(
                "button",
                name=f"Add {player_name} to the tournament",
            ).click()

    with app_page.expect_response(
        lambda response: (
            response.request.method == "DELETE"
            and "/api/tournaments/" in response.url
            and "/participants/" in response.url
        ),
    ):
        app_page.get_by_role(
            "button",
            name=f"Remove {player_two} from the tournament",
        ).click()
    with app_page.expect_response(
        lambda response: (
            response.request.method == "POST"
            and response.url.endswith(
                f"/api/tournaments/{tournament_id}/participants",
            )
            and response.request.post_data_json
            and response.request.post_data_json["player_id"] == player_two_id
        ),
    ):
        app_page.get_by_role(
            "button",
            name=f"Add {player_two} to the tournament",
        ).click()

    app_page.locator("summary").filter(has_text="Add another phase").click()
    phase_creator = app_page.locator("details").filter(
        has=app_page.locator("summary", has_text="Add another phase"),
    )
    phase_creator.get_by_label("Phase order").fill("1")
    phase_creator.get_by_label("Format").select_option("swiss")
    with app_page.expect_response(
        lambda response: (
            response.request.method == "POST"
            and response.url.endswith("/api/tournament-phases")
        ),
    ):
        phase_creator.get_by_role("button", name="Add phase").click()

    phase_card = app_page.locator(".phase-card").filter(
        has=app_page.get_by_role("heading", name="Phase 1: Swiss"),
    )
    app_page.locator("summary").filter(has_text="Edit phase").click()
    phase_card.get_by_label("Format").select_option("round_robin")
    with app_page.expect_response(
        lambda response: (
            response.request.method == "PATCH"
            and "/api/tournament-phases/" in response.url
        ),
    ):
        phase_card.get_by_role("button", name="Save phase").click()
    phase_card = app_page.locator(".phase-card").filter(
        has=app_page.get_by_role("heading", name="Phase 1: Round Robin"),
    )

    phase_card.locator("summary").filter(has_text="Add another section").click()
    section_creator = phase_card.locator("details").filter(
        has=app_page.locator("summary", has_text="Add another section"),
    )
    section_creator.get_by_label("Section name").fill("Open")
    section_creator.get_by_label("Planned rounds").fill("3")
    with app_page.expect_response(
        lambda response: (
            response.request.method == "POST"
            and response.url.endswith("/api/tournament-sections")
        ),
    ):
        section_creator.get_by_role("button", name="Add section").click()

    section_card = phase_card.locator(".section-card").filter(
        has=app_page.get_by_role("heading", name="1. Open"),
    )
    section_card.locator("summary").filter(
        has_text="Edit section details",
    ).click()
    section_card.get_by_label("Section name").fill("Open Masters")
    with app_page.expect_response(
        lambda response: (
            response.request.method == "PATCH"
            and "/api/tournament-sections/" in response.url
        ),
    ):
        section_card.get_by_role("button", name="Save section").click()
    section_card = phase_card.locator(".section-card").filter(
        has=app_page.get_by_role("heading", name="1. Open Masters"),
    )

    section_card.locator("summary").filter(
        has_text="Section roster and assignments",
    ).click()
    with app_page.expect_response(
        lambda response: (
            response.request.method == "POST"
            and response.url.endswith("/api/section-participants")
        ),
    ):
        section_card.get_by_role(
            "button",
            name="Add all 2 available players to Open Masters",
        ).click()

    member = section_card.locator(".member-row").filter(has_text=player_one)
    member.locator("summary").click()
    member.get_by_label("Rating", exact=True).fill("1800")
    member.get_by_label("Rating source").fill("local")
    with app_page.expect_response(
        lambda response: (
            response.request.method == "PATCH"
            and "/api/section-participants/" in response.url
        ),
    ):
        member.get_by_role("button", name="Save membership").click()
    app_page.reload(wait_until="domcontentloaded")
    phase_card = app_page.locator(".phase-card").filter(
        has=app_page.get_by_role("heading", name="Phase 1: Round Robin"),
    )
    section_card = phase_card.locator(".section-card").filter(
        has=app_page.get_by_role("heading", name="1. Open Masters"),
    )
    section_card.locator("summary").filter(
        has_text="Section roster and assignments",
    ).click()
    member = section_card.locator(".member-row").filter(has_text=player_one)
    member.locator("summary").click()
    with app_page.expect_response(
        lambda response: (
            response.request.method == "POST"
            and "/api/section-participants/" in response.url
            and response.url.endswith("/withdraw")
        ),
    ):
        member.get_by_role("button", name="Withdraw").click()
    member = section_card.locator(".member-row").filter(has_text=player_one)
    with app_page.expect_response(
        lambda response: (
            response.request.method == "POST" and response.url.endswith("/re-enter")
        ),
    ):
        member.get_by_role("button", name="Re-enter").click()

    section_card.locator("summary").filter(has_text="Tie-break rules").click()
    section_card.get_by_label("Supported code").select_option("number_of_wins")
    with app_page.expect_response(
        lambda response: (
            response.request.method == "POST"
            and response.url.endswith("/api/section-tiebreaks")
        ),
    ):
        section_card.get_by_role("button", name="Add tie-break").click()
    tie_break = section_card.locator(".tiebreak-row").filter(
        has_text="Number Of Wins",
    )
    tie_break.get_by_label("Status").select_option("false")
    with app_page.expect_response(
        lambda response: (
            response.request.method == "PATCH"
            and "/api/section-tiebreaks/" in response.url
        ),
    ):
        tie_break.get_by_role("button", name="Save order").click()
    tie_break = section_card.locator(".tiebreak-row").filter(
        has_text="Number Of Wins",
    )
    with app_page.expect_response(
        lambda response: (
            response.request.method == "DELETE"
            and "/api/section-tiebreaks/" in response.url
        ),
    ):
        tie_break.get_by_role("button", name="Remove", exact=True).click()

    member = section_card.locator(".member-row").filter(has_text=player_one)
    with app_page.expect_response(
        lambda response: (
            response.request.method == "DELETE"
            and "/api/section-participants/" in response.url
        ),
    ):
        member.get_by_role("button", name="Remove", exact=True).click()

    section_card.locator("summary").filter(
        has_text="Edit section details",
    ).click()
    confirmations: list[str] = []
    app_page.on("dialog", lambda dialog: confirmations.append(dialog.message))
    with app_page.expect_response(
        lambda response: (
            response.request.method == "DELETE"
            and "/api/tournament-sections/" in response.url
        ),
    ):
        section_card.get_by_role("button", name="Delete section").click()
    assert confirmations[-1] == (
        "Delete Open Masters? Phase 1 will remain empty and can be reused "
        "or deleted separately."
    )
    expect(app_page.get_by_test_id("tournament-overview-page")).to_contain_text(
        "No sections in this phase",
    )
    expect(phase_card).to_contain_text(
        "The phase was kept when its sections were removed.",
    )
    expect(
        phase_card.get_by_role("button", name="Delete empty phase"),
    ).to_be_visible()

    with app_page.expect_response(
        lambda response: (
            response.request.method == "DELETE"
            and "/api/tournament-phases/" in response.url
        ),
    ):
        phase_card.get_by_role("button", name="Delete empty phase").click()
    assert confirmations[-1] == (
        "Delete empty phase 1? This does not affect any other phase."
    )
    expect(app_page.get_by_test_id("tournament-overview-page")).to_contain_text(
        "No phases",
    )
