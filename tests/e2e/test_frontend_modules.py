from __future__ import annotations

from pathlib import Path

import pytest
from playwright.sync_api import Page, expect

pytestmark = pytest.mark.e2e


def test_all_frontend_modules_are_valid_browser_esm(app_page: Page) -> None:
    static_directory = Path(__file__).parents[2] / "app" / "static"
    modules = sorted(path.name for path in static_directory.glob("*.js"))

    imported = app_page.evaluate(
        """async (names) => {
          const results = await Promise.all(
            names.map(async (name) => {
              await import(`/static/${name}?frontend-module-test`);
              return name;
            }),
          );
          return results.sort();
        }""",
        modules,
    )

    assert imported == modules


def test_api_request_normalizes_http_and_network_failures(app_page: Page) -> None:
    result = app_page.evaluate(
        """async () => {
          const { apiRequest, ApiError } = await import("/static/api.js");
          const originalFetch = window.fetch;
          const outcomes = [];

          try {
            window.fetch = async () => new Response(
              JSON.stringify({ detail: [{ msg: "Player name is required" }] }),
              {
                status: 422,
                headers: { "content-type": "application/json" },
              },
            );
            try {
              await apiRequest("/api/frontend-test/validation");
            } catch (error) {
              outcomes.push({
                apiError: error instanceof ApiError,
                message: error.message,
                status: error.status,
                kind: error.kind,
                detail: error.detail,
              });
            }

            window.fetch = async () => new Response("<html>Failure</html>", {
              status: 502,
              headers: { "content-type": "text/html" },
            });
            try {
              await apiRequest("/api/frontend-test/unexpected");
            } catch (error) {
              outcomes.push({
                message: error.message,
                status: error.status,
                kind: error.kind,
              });
            }

            window.fetch = async () => new Response(
              JSON.stringify({ detail: "Operator authentication required" }),
              {
                status: 401,
                headers: { "content-type": "application/json" },
              },
            );
            try {
              await apiRequest("/api/frontend-test/protected");
            } catch (error) {
              outcomes.push({
                message: error.message,
                status: error.status,
                kind: error.kind,
              });
            }

            const failure = new TypeError("connection failed");
            window.fetch = async () => {
              throw failure;
            };
            try {
              await apiRequest("/api/frontend-test/network");
            } catch (error) {
              outcomes.push({
                message: error.message,
                status: error.status,
                kind: error.kind,
                detailMatches: error.detail === failure,
              });
            }
          } finally {
            window.fetch = originalFetch;
          }

          return outcomes;
        }""",
    )

    assert result == [
        {
            "apiError": True,
            "message": "The request contains invalid or incomplete data.",
            "status": 422,
            "kind": "validation",
            "detail": [{"msg": "Player name is required"}],
        },
        {
            "message": "The server returned an unexpected response.",
            "status": 502,
            "kind": "unexpected-response",
        },
        {
            "message": "Operator sign-in is required.",
            "status": 401,
            "kind": "authentication",
        },
        {
            "message": "The application server is unavailable.",
            "status": 0,
            "kind": "network",
            "detailMatches": True,
        },
    ]


def test_router_matches_params_and_discards_stale_routes(app_page: Page) -> None:
    expect(app_page).to_have_title("Overview | Fla Chess")
    result = app_page.evaluate(
        """async () => {
          const { createRouter } = await import("/static/router.js");
          const events = [];
          let releaseSlow;
          const slowGate = new Promise((resolve) => {
            releaseSlow = resolve;
          });
          const router = createRouter({
            routes: new Map([
              ["/quality/:id", ({ params, signal }) => ({
                title: `Quality ${params.id}`,
                element: document.createElement("section"),
                activate() {
                  events.push({
                    activated: params.id,
                    aborted: signal.aborted,
                  });
                },
              })],
              ["/quality-slow", async ({ signal }) => {
                events.push({ slowStarted: true });
                await slowGate;
                signal.throwIfAborted();
                return {
                  title: "Slow",
                  element: document.createElement("section"),
                };
              }],
            ]),
            notFound() {
              return {
                title: "Not found",
                element: document.createElement("section"),
              };
            },
            mount(element) {
              events.push({ mounted: document.title, element: element.tagName });
            },
            onLoading() {
              events.push({ loading: true });
            },
            onError(error) {
              events.push({ error: error.name });
            },
            onNavigate(path) {
              events.push({ navigate: path });
            },
          });

          router.start();
          window.location.hash = "#/quality/17";
          await new Promise((resolve) => setTimeout(resolve, 0));
          window.location.hash = "#/quality-slow";
          await new Promise((resolve) => setTimeout(resolve, 0));
          window.location.hash = "#/quality/23";
          await new Promise((resolve) => setTimeout(resolve, 0));
          releaseSlow();
          await Promise.resolve();

          return {
            events,
            title: document.title,
            mounted: events.filter((event) => event.mounted),
            slowErrors: events.filter((event) => event.error),
          };
        }""",
    )

    assert {"activated": "17", "aborted": False} in result["events"]
    assert {"activated": "23", "aborted": False} in result["events"]
    assert {"slowStarted": True} in result["events"]
    assert result["title"] == "Quality 23 | Fla Chess"
    assert result["mounted"][-1]["element"] == "SECTION"
    assert result["slowErrors"] == []


def test_shared_rendering_helpers_manage_dom_and_pending_state(app_page: Page) -> None:
    result = app_page.evaluate(
        """async () => {
          const { ApiError } = await import("/static/api.js");
          const {
            element,
            errorSummary,
            pendingAction,
            playerInitials,
            table,
          } = await import("/static/render.js");

          const playerTable = table({
            caption: "Players",
            columns: [{ key: "name", label: "Name" }],
            rows: [{ name: "<script>not markup</script>" }],
          });
          const button = element("button", { text: "Save" });
          let release;
          const operation = pendingAction(button, () => new Promise((resolve) => {
            release = resolve;
          }));
          const pending = {
            disabled: button.disabled,
            busy: button.getAttribute("aria-busy"),
            text: button.textContent,
          };
          release("saved");
          const operationResult = await operation;

          return {
            initials: playerInitials("  Ada   Lovelace  Byron "),
            tableText: playerTable.querySelector("td").textContent,
            injectedScriptCount: playerTable.querySelectorAll("script").length,
            pending,
            restored: {
              disabled: button.disabled,
              busy: button.getAttribute("aria-busy"),
              text: button.textContent,
              operationResult,
            },
            apiSummary: errorSummary(
              new ApiError("Validation failed", {
                status: 422,
                kind: "validation",
                detail: [{ msg: "Name required" }],
              }),
            ),
          };
        }""",
    )

    assert result == {
        "initials": "AL",
        "tableText": "<script>not markup</script>",
        "injectedScriptCount": 0,
        "pending": {
            "disabled": True,
            "busy": "true",
            "text": "Working\u2026",
        },
        "restored": {
            "disabled": False,
            "busy": None,
            "text": "Save",
            "operationResult": "saved",
        },
        "apiSummary": "Validation failed Name required (HTTP 422)",
    }
