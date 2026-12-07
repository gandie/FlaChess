from __future__ import annotations

import os
from uuid import uuid4

import pytest
from playwright.sync_api import Page, expect

pytestmark = pytest.mark.e2e


def operator_password() -> str:
    return os.getenv("OPERATOR_PASSWORD", "development-only-change-me")


def test_operator_shell_navigation_and_health(
    app_page: Page,
    base_url: str,
) -> None:
    expect(app_page).to_have_title("Overview | Fla Chess")
    expect(app_page.get_by_test_id("app-shell")).to_be_visible()
    expect(app_page.get_by_test_id("brand")).to_have_text("Fla Chess")
    expect(app_page.get_by_test_id("page-title")).to_have_text("The room is live.")
    expect(app_page.get_by_test_id("command-deck")).to_have_attribute(
        "data-state",
        "ready",
    )

    navigation = app_page.get_by_test_id("primary-navigation")
    overview_link = navigation.get_by_role("link", name="Overview")
    expect(overview_link).to_have_attribute("aria-current", "page")
    navigation.get_by_role("link", name="System").click()

    expect(app_page.get_by_test_id("page-title")).to_have_text("System")
    expect(app_page.get_by_test_id("health-result")).to_contain_text(
        "API is healthy.",
    )
    expect(app_page.get_by_test_id("connection-status")).to_have_text("API healthy")

    app_page.get_by_test_id("error-check").click()
    expect(app_page.get_by_test_id("error-result")).to_contain_text(
        "requested resource was not found",
    )
    expect(
        navigation.get_by_role("link", name="System"),
    ).to_have_attribute("aria-current", "page")

    assert app_page.request.get(f"{base_url}/api/health").ok

    navigation.get_by_role("link", name="Manual").click()
    expect(app_page.get_by_test_id("page-title")).to_have_text("Manual")
    expect(
        app_page.get_by_role("heading", name="Tie-break calculations")
    ).to_be_visible()
    app_page.get_by_role("link", name="Event-day preflight", exact=True).click()
    expect(app_page.locator("#event-day-preflight")).to_be_focused()
    app_page.get_by_role("link", name="Number of wins", exact=True).click()
    expect(app_page.locator("#number_of_wins")).to_be_focused()

    navigation.get_by_role("link", name="Tournaments").click()
    form = app_page.get_by_test_id("tournament-create-form")
    expect(form).to_be_visible()
    app_page.get_by_role(
        "link",
        name="Read the event-day preflight →",
    ).click()
    expect(app_page).to_have_url(
        f"{base_url}/#/manual/event-day-preflight",
    )
    expect(
        app_page.get_by_role("heading", name="Event-day operator preflight"),
    ).to_be_visible()
    expect(app_page.locator("#event-day-preflight")).to_be_focused()


def test_system_operator_access_flow(app_page: Page, base_url: str) -> None:
    logout = app_page.request.post(f"{base_url}/api/auth/logout")
    assert logout.ok
    app_page.goto(f"{base_url}/#/system", wait_until="domcontentloaded")

    card = app_page.get_by_test_id("operator-access-card")
    expect(card).to_contain_text("Public access")
    login_form = app_page.get_by_test_id("operator-login-form")
    login_form.get_by_label("Operator password").fill(operator_password())
    with app_page.expect_response(
        lambda response: response.url.endswith("/api/auth/login"),
    ):
        login_form.get_by_role("button", name="Sign in as operator").click()

    expect(card).to_contain_text("Operator access")
    expect(app_page.get_by_test_id("open-sqladmin")).to_have_attribute(
        "href",
        "/admin",
    )
    app_page.get_by_test_id("operator-sign-out").click()
    expect(card).to_contain_text("Public access")
    expect(app_page.get_by_test_id("operator-login-form")).to_be_visible()


def test_public_frontend_only_exposes_registry_and_tournament_displays(
    app_page: Page,
    base_url: str,
    e2e_records,
) -> None:
    tournament_name = f"E2E Public Display {uuid4().hex[:8]}"
    tournament_id = e2e_records.track_tournament(
        int(
            e2e_records.request.post(
                f"{base_url}/api/tournaments",
                data={"name": tournament_name},
            ).json()["id"]
        )
    )

    logout = app_page.request.post(f"{base_url}/api/auth/logout")
    assert logout.ok
    app_page.goto(f"{base_url}/#/", wait_until="domcontentloaded")
    app_page.reload(wait_until="domcontentloaded")

    navigation = app_page.get_by_test_id("primary-navigation")
    expect(app_page.get_by_test_id("page-title")).to_have_text("Follow every move.")
    expect(navigation.get_by_role("link", name="Manual")).to_be_hidden()
    expect(
        app_page.get_by_test_id("launch-grid").locator(".launch-card")
    ).to_have_count(2)

    navigation.get_by_role("link", name="Players").click()
    expect(app_page.get_by_test_id("player-create-form")).to_be_visible()
    expect(app_page.get_by_role("button", name="Edit")).to_have_count(0)

    navigation.get_by_role("link", name="Tournaments").click()
    expect(app_page.get_by_test_id("tournament-create-form")).to_have_count(0)
    tournament_row = app_page.get_by_role("row").filter(has_text=tournament_name)
    expect(tournament_row).to_be_visible()
    expect(tournament_row.get_by_role("link", name=tournament_name)).to_have_attribute(
        "href",
        f"#/display/tournaments/{tournament_id}",
    )

    app_page.goto(
        f"{base_url}/#/tournaments/{tournament_id}",
        wait_until="domcontentloaded",
    )
    expect(app_page).to_have_title("Player tournament display | Fla Chess")
    expect(app_page.get_by_test_id("display-page")).to_be_visible()
    expect(app_page.get_by_role("button", name="Activate tournament")).to_have_count(0)
    expect(app_page.get_by_role("button", name="Create draft")).to_have_count(0)


def test_public_role_cannot_bypass_api_or_admin_boundary(
    app_page: Page,
    base_url: str,
) -> None:
    player_name = f"E2E Public Player {uuid4().hex[:8]}"
    player_id: int | None = None
    password = operator_password()
    logout = app_page.request.post(f"{base_url}/api/auth/logout")
    assert logout.ok

    try:
        assert app_page.request.get(f"{base_url}/").ok
        assert app_page.request.get(f"{base_url}/api/tournament-summaries").ok
        assert app_page.request.get(f"{base_url}/api/player-summaries").ok

        created = app_page.request.post(
            f"{base_url}/api/players",
            data={"name": player_name},
        )
        assert created.ok
        players = app_page.request.get(
            f"{base_url}/api/player-summaries",
        ).json()
        player_id = int(
            next(player["id"] for player in players if player["name"] == player_name)
        )

        blocked_update = app_page.request.patch(
            f"{base_url}/api/players/{player_id}",
            data={"name": f"{player_name} changed"},
        )
        assert blocked_update.status == 401
        blocked_delete = app_page.request.delete(
            f"{base_url}/api/players/{player_id}",
        )
        assert blocked_delete.status == 401
        blocked_tournament = app_page.request.post(
            f"{base_url}/api/tournaments",
            data={"name": f"{player_name} tournament"},
        )
        assert blocked_tournament.status == 401

        admin = app_page.request.get(
            f"{base_url}/admin/",
            max_redirects=0,
        )
        assert admin.status == 302
        assert admin.headers["location"].endswith("/admin/login")

        login = app_page.request.post(
            f"{base_url}/api/auth/login",
            data={"password": password},
        )
        assert login.ok
        assert app_page.request.get(f"{base_url}/admin/").ok
        operator_delete = app_page.request.delete(
            f"{base_url}/api/players/{player_id}",
        )
        assert operator_delete.ok
        player_id = None
    finally:
        if player_id is not None:
            app_page.request.post(
                f"{base_url}/api/auth/login",
                data={"password": password},
            )
            app_page.request.delete(f"{base_url}/api/players/{player_id}")


def test_player_and_tournament_creation_workflow(
    app_page: Page,
    base_url: str,
) -> None:
    suffix = uuid4().hex[:8]
    player_name = f"E2E Player {suffix}"
    tournament_name = f"E2E Tournament {suffix}"
    player_id: int | None = None
    tournament_id: int | None = None

    try:
        navigation = app_page.get_by_test_id("primary-navigation")
        navigation.get_by_role("link", name="Players").click()
        expect(app_page.get_by_test_id("page-title")).to_have_text("Players")

        create_form = app_page.get_by_test_id("player-create-form")
        create_form.get_by_label("Player name").fill(player_name)
        with app_page.expect_response(
            lambda response: (
                response.request.method == "POST"
                and response.url.endswith("/api/players")
            ),
        ) as player_response_info:
            create_form.get_by_role("button", name="Create player").click()

        player_response = player_response_info.value
        assert player_response.ok
        players = app_page.request.get(
            f"{base_url}/api/player-summaries",
        ).json()
        player_id = next(
            int(player["id"]) for player in players if player["name"] == player_name
        )
        expect(
            app_page.get_by_test_id("player-directory")
            .get_by_role("row")
            .filter(has_text=player_name),
        ).to_be_visible()

        navigation.get_by_role("link", name="Tournaments").click()
        expect(app_page.get_by_test_id("page-title")).to_have_text("Tournaments")

        tournament_form = app_page.get_by_test_id("tournament-create-form")
        tournament_form.get_by_label("Tournament name").fill(tournament_name)
        tournament_form.get_by_label("Time control").fill("5 min + 3 sec")
        tournament_form.get_by_label("Opening phase").select_option("swiss")
        with app_page.expect_response(
            lambda response: (
                response.request.method == "POST"
                and response.url.endswith("/api/tournaments")
            ),
        ) as tournament_response_info:
            tournament_form.get_by_role("button", name="Create draft").click()

        tournament_response = tournament_response_info.value
        assert tournament_response.ok, (
            f"Tournament creation failed: {tournament_response.status} "
            f"{tournament_response.text()}"
        )
        tournament_id = int(tournament_response.json()["id"])
        expect(app_page.get_by_test_id("page-title")).to_have_text(tournament_name)
        expect(app_page.get_by_test_id("tournament-overview-page")).to_contain_text(
            "Draft",
        )
        expect(app_page.get_by_test_id("tournament-overview-page")).to_contain_text(
            "Swiss",
        )
    finally:
        if tournament_id is not None:
            app_page.request.delete(f"{base_url}/api/tournaments/{tournament_id}")
        if player_id is not None:
            app_page.request.delete(f"{base_url}/api/players/{player_id}")


def test_overview_visual_contract_is_responsive(app_page: Page) -> None:
    app_page.set_viewport_size({"width": 1440, "height": 900})
    command_deck = app_page.get_by_test_id("command-deck")
    cards = app_page.get_by_test_id("launch-grid").locator(".launch-card")
    expect(command_deck).to_be_visible()
    expect(cards).to_have_count(3)
    expect(cards.first).to_be_visible()

    desktop_boxes = [card.bounding_box() for card in cards.all()]
    assert all(box is not None for box in desktop_boxes)
    assert (
        max(box["y"] for box in desktop_boxes) - min(box["y"] for box in desktop_boxes)
        < 2
    )
    assert min(box["x"] for box in desktop_boxes) > 0
    assert max(box["x"] + box["width"] for box in desktop_boxes) <= 1440
    assert (
        command_deck.evaluate(
            "(node) => getComputedStyle(node).display",
        )
        == "grid"
    )
    assert command_deck.locator("h2").evaluate(
        "(node) => parseFloat(getComputedStyle(node).fontSize)",
    ) > cards.first.locator("p").evaluate(
        "(node) => parseFloat(getComputedStyle(node).fontSize)",
    )
    assert app_page.evaluate(
        "() => document.documentElement.scrollWidth <= document.documentElement.clientWidth",
    )

    app_page.set_viewport_size({"width": 390, "height": 844})
    expect(cards).to_have_count(3)
    mobile_boxes = [card.bounding_box() for card in cards.all()]
    assert all(box is not None for box in mobile_boxes)
    assert (
        max(box["x"] for box in mobile_boxes) - min(box["x"] for box in mobile_boxes)
        < 2
    )
    assert mobile_boxes[0]["y"] < mobile_boxes[1]["y"] < mobile_boxes[2]["y"]
    assert (
        app_page.get_by_test_id("primary-navigation").evaluate(
            "(node) => getComputedStyle(node).display",
        )
        == "grid"
    )
    assert all(box["x"] >= 0 and box["x"] + box["width"] <= 390 for box in mobile_boxes)
    assert app_page.evaluate(
        "() => document.documentElement.scrollWidth <= document.documentElement.clientWidth",
    )
