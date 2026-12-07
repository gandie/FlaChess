import { api, ApiError } from "./api.js";
import {
  getOperatorRole,
  loadOperatorSession,
  onOperatorRoleChange,
  signInOperator,
  signOutOperator,
} from "./auth.js";
import {
  badge,
  element,
  emptyState,
  errorSummary,
  field,
  page,
  pendingAction,
  status,
} from "./render.js";
import { createRouter } from "./router.js";
import {
  tournamentCatalogView,
  tournamentOverviewView,
} from "./tournaments.js";
import { playerDirectoryView } from "./players.js";
import { manualView } from "./manual.js";
import { sectionOperationView } from "./operations.js";
import { tournamentDisplayView } from "./display.js";

const view = document.querySelector("#app-view");
const connectionStatus = document.querySelector("#app-connection-status");

function overviewView() {
  const operator = getOperatorRole() === "OPERATOR";
  const root = page({
    eyebrow: operator ? "Tournament control" : "The tournament room",
    title: operator ? "The room is live." : "Follow every move.",
    description: operator
      ? "Set the board, run the round, record the result. Every tournament control stays one move away."
      : "Follow live pairings and standings, or add a player to the public registry.",
  });
  root.classList.add("overview-page");
  root.dataset.testid = "overview-page";

  const commandDeck = element("section", {
    className: "command-deck",
    attributes: {
      "aria-label": "Tournament command desk",
      "data-testid": "command-deck",
    },
  });
  const signal = element("div", { className: "command-signal" });
  signal.append(
    element("span", {
      className: "command-signal-label",
      text: operator ? "Operator status" : "Tournament status",
    }),
    element("strong", {
      className: "command-signal-value",
      text: "Checking the floor",
    }),
  );
  const commandCopy = element("div", { className: "command-copy" });
  commandCopy.append(
    badge(operator ? "Tournament desk" : "Public boards", "clock"),
    element("h2", {
      text: operator
        ? "Bring today’s tournament into focus."
        : "Find the board worth watching.",
    }),
    element("p", {
      className: "command-description",
      text: operator
        ? "Open an active event, or start with the tournament catalog and build the next one."
        : "Open a tournament display for current pairings, results, and standings.",
    }),
  );
  const commandActions = element("div", { className: "command-actions" });
  commandCopy.append(commandActions);
  commandDeck.append(signal, commandCopy);

  const launchGrid = element("div", {
    className: `launch-grid${operator ? "" : " public-launch-grid"}`,
    attributes: { "data-testid": "launch-grid" },
  });
  const tournamentLaunch = element("article", {
    className: "launch-card",
    attributes: { "data-testid": "tournament-launch-card" },
  });
  tournamentLaunch.append(
    element("span", { className: "launch-number", text: "01" }),
    element("h2", {
      text: operator ? "Tournament catalog" : "Tournament displays",
    }),
    element("p", {
      text: operator
        ? "Create drafts, continue live events, and close finished tournaments."
        : "Choose an event and follow its live boards or final standings.",
    }),
    element("a", {
      className: "text-link",
      text: operator ? "Open tournaments →" : "Choose a display →",
      attributes: { href: "#/tournaments" },
    }),
  );

  const playerLaunch = element("article", {
    className: "launch-card",
    attributes: { "data-testid": "player-launch-card" },
  });
  playerLaunch.append(
    element("span", { className: "launch-number", text: "02" }),
    element("h2", { text: "Player registry" }),
    element("p", {
      text: operator
        ? "Keep names ready before registration opens and the room gets busy."
        : "Browse the registry or create a player profile for this event.",
    }),
    element("a", {
      className: "text-link",
      text: operator ? "Manage players →" : "Open players →",
      attributes: { href: "#/players" },
    }),
  );

  const displayLaunch = element("article", {
    className: "launch-card",
    attributes: { "data-testid": "display-launch-card" },
  });
  displayLaunch.append(
    element("span", { className: "launch-number", text: "03" }),
    element("h2", { text: "Public boards" }),
    element("p", {
      text: "Open any tournament display for pairings, live results, and standings.",
    }),
    element("a", {
      className: "text-link",
      text: "Choose a tournament →",
      attributes: { href: "#/tournaments" },
    }),
  );

  launchGrid.append(tournamentLaunch, playerLaunch);
  if (operator) {
    launchGrid.append(displayLaunch);
  }
  root.append(commandDeck, launchGrid);

  async function loadCommandDeck(signal) {
    try {
      const tournaments = await api.get("/api/tournament-summaries", { signal });
      const active = tournaments.filter(
        (tournament) => tournament.lifecycle === "active",
      );
      const drafts = tournaments.filter(
        (tournament) => tournament.lifecycle === "draft",
      );
      const current = active[0] ?? drafts[0] ?? tournaments[0];
      const label = signal?.aborted ? "" : active.length ? `${active.length} live` : "Ready";
      if (signal?.aborted) {
        return;
      }
      signalStatus(label);
      if (!current) {
        commandCopy.querySelector("h2").textContent = operator
          ? "Your next event starts here."
          : "No tournament boards are available yet.";
        commandCopy.querySelector(".command-description").textContent = operator
          ? "Create the first tournament, add players, and set the opening round."
          : "Tournament pairings and standings will appear here once an event is published.";
      } else {
        const state = current.lifecycle === "active" ? "Live now" : "On the desk";
        commandCopy.querySelector("h2").textContent = `${current.name} · ${state}`;
        commandCopy.querySelector(".command-description").textContent =
          `${current.participant_count} players · ${current.phase_count} phase${
            current.phase_count === 1 ? "" : "s"
          } · ${current.section_count} section${
            current.section_count === 1 ? "" : "s"
          }`;
      }
      const open = element("a", {
        className: "button",
        text: operator
          ? current
            ? "Open tournament"
            : "Create tournament"
          : "Browse tournament displays",
        attributes: {
          href: operator && current
            ? `#/tournaments/${current.id}`
            : operator
              ? "#/tournaments"
              : current
                ? `#/display/tournaments/${current.id}`
                : "#/tournaments",
        },
      });
      commandActions.replaceChildren(open);
      if (operator && current) {
        commandActions.append(
          element("a", {
            className: "button button-light",
            text: "Open player display",
            attributes: {
              href: `#/display/tournaments/${current.id}`,
              target: "_blank",
              rel: "noopener noreferrer",
            },
          }),
        );
      }
    } catch (error) {
      if (signal?.aborted || error?.name === "AbortError") {
        return;
      }
      signalStatus("Offline");
      commandCopy.querySelector(".command-description").textContent =
        errorSummary(error);
      commandActions.replaceChildren(
        element("a", {
          className: "button",
          text: "Check system",
          attributes: { href: "#/system" },
        }),
      );
    }
  }

  function signalStatus(value) {
    signal.querySelector(".command-signal-value").textContent = value;
    commandDeck.dataset.state = value === "Offline" ? "offline" : "ready";
  }

  return {
    title: "Overview",
    element: root,
    activate({ signal }) {
      void loadCommandDeck(signal);
    },
  };
}

function systemView() {
  const checkButton = element("button", {
    className: "button button-secondary",
    text: "Check again",
    attributes: { type: "button", "data-testid": "health-check" },
  });
  const root = page({
    eyebrow: "Connection",
    title: "System",
    description:
      "Verify the frontend can use the API without requiring a database connection.",
    actions: [checkButton],
  });

  const accessCard = operatorAccessCard();

  const healthCard = element("section", {
    className: "card",
    attributes: { "data-testid": "health-card" },
  });
  healthCard.append(
    element("h2", { text: "API health" }),
    element("p", {
      className: "muted",
      text: "This check calls /api/health, which is independent of PostgreSQL.",
    }),
  );
  const healthResult = element("div", {
    className: "result-slot",
    attributes: { "data-testid": "health-result" },
  });
  healthCard.append(healthResult);

  const errorButton = element("button", {
    className: "button button-secondary",
    text: "Test 404 handling",
    attributes: { type: "button", "data-testid": "error-check" },
  });
  const errorCard = element("section", {
    className: "card",
    attributes: { "data-testid": "error-card" },
  });
  errorCard.append(
    element("h2", { text: "Backend error handling" }),
    element("p", {
      className: "muted",
      text: "This safe smoke action requests a missing API path and displays the normalized error.",
    }),
    errorButton,
  );
  const errorResult = element("div", {
    className: "result-slot",
    attributes: { "data-testid": "error-result" },
  });
  errorCard.append(errorResult);
  root.append(accessCard, healthCard, errorCard);

  async function checkHealth(signal) {
    healthResult.replaceChildren(status("Checking API health\u2026"));
    connectionStatus.textContent = "Checking";
    try {
      const response = await api.get("/api/health", { signal });
      if (response?.status !== "ok") {
        throw new ApiError("The health response was not recognized.", {
          kind: "unexpected-response",
          detail: response,
        });
      }
      healthResult.replaceChildren(status("API is healthy.", "success"));
      connectionStatus.textContent = "API healthy";
    } catch (error) {
      if (signal?.aborted || error?.name === "AbortError") {
        return;
      }
      healthResult.replaceChildren(status(errorSummary(error), "error"));
      connectionStatus.textContent = "API unavailable";
    }
  }

  async function testErrorHandling(signal) {
    errorResult.replaceChildren(status("Requesting a missing API resource\u2026"));
    try {
      await api.get("/api/frontend-smoke/missing", { signal });
      errorResult.replaceChildren(
        status("The missing resource unexpectedly succeeded.", "warning"),
      );
    } catch (error) {
      if (signal?.aborted || error?.name === "AbortError") {
        return;
      }
      const tone = error instanceof ApiError && error.status === 404 ? "success" : "error";
      errorResult.replaceChildren(status(errorSummary(error), tone));
    }
  }

  return {
    title: "System",
    element: root,
    activate({ signal }) {
      checkButton.addEventListener(
        "click",
        () => void pendingAction(checkButton, () => checkHealth(signal)),
        { signal },
      );
      errorButton.addEventListener(
        "click",
        () => void pendingAction(errorButton, () => testErrorHandling(signal)),
        { signal },
      );
      void checkHealth(signal);
    },
  };
}

function operatorAccessCard() {
  const card = element("section", {
    className: "card operator-access-card",
    attributes: { "data-testid": "operator-access-card" },
  });
  const result = element("div", {
    className: "result-slot compact",
    attributes: { "data-testid": "operator-access-result" },
  });

  function render(role) {
    card.replaceChildren();
    const operator = role === "OPERATOR";
    card.append(
      badge(operator ? "Operator access" : "Public access", operator ? "success" : "clock"),
      element("div", { className: "operator-access-heading" }),
      result,
    );
    const heading = card.querySelector(".operator-access-heading");
    heading.append(
      element("h2", {
        text: operator ? "You control the room." : "Enter the operator desk.",
      }),
      element("p", {
        className: "muted",
        text: operator
          ? "This browser is signed in for tournament operations and SQLAdmin."
          : "Public tournament reading and player creation stay available.",
      }),
    );

    if (operator) {
      const actions = element("div", { className: "action-group" });
      const adminLink = element("a", {
        className: "button",
        text: "Open SQLAdmin",
        attributes: {
          href: "/admin",
          "data-testid": "open-sqladmin",
        },
      });
      const signOutButton = element("button", {
        className: "button button-secondary",
        text: "Sign out",
        attributes: {
          type: "button",
          "data-testid": "operator-sign-out",
        },
      });
      signOutButton.addEventListener("click", () => {
        void pendingAction(signOutButton, async () => {
          result.replaceChildren(status("Signing out\u2026"));
          try {
            await signOutOperator();
            result.replaceChildren(status("Signed out.", "success"));
          } catch (error) {
            result.replaceChildren(status(errorSummary(error), "error"));
          }
        });
      });
      actions.append(adminLink, signOutButton);
      heading.append(actions);
      return;
    }

    const password = field({
      id: "operator-password",
      label: "Operator password",
      type: "password",
      help: "The shared password configured for this installation.",
    });
    const form = element("form", {
      className: "operator-login-form",
      attributes: { "data-testid": "operator-login-form" },
    });
    const signInButton = element("button", {
      className: "button",
      text: "Sign in as operator",
      attributes: { type: "submit" },
    });
    form.append(password.wrapper, signInButton);
    form.addEventListener("submit", (event) => {
      event.preventDefault();
      void pendingAction(signInButton, async () => {
        result.replaceChildren(status("Signing in\u2026"));
        try {
          await signInOperator(password.control.value);
          password.control.value = "";
          result.replaceChildren(status("Operator access granted.", "success"));
        } catch (error) {
          result.replaceChildren(status(errorSummary(error), "error"));
          password.control.focus();
        }
      });
    });
    heading.append(form);
  }

  onOperatorRoleChange(render, () => card.isConnected);
  queueMicrotask(() => {
    render(getOperatorRole());
    void loadOperatorSession().catch((error) => {
      result.replaceChildren(status(errorSummary(error), "error"));
    });
  });
  return card;
}

function notFoundView() {
  const root = page({
    eyebrow: "Page not found",
    title: "That screen does not exist",
    description: "Choose one of the available workspace views.",
  });
  root.append(
    emptyState(
      "Unknown route",
      "The address may be incomplete or belong to a later frontend slice.",
    ),
  );
  return { title: "Not found", element: root };
}

const router = createRouter({
  routes: new Map([
    ["/", overviewView],
    ["/tournaments", () => tournamentCatalogView(router.navigate)],
    [
      "/tournaments/:id",
      ({ params }) =>
        getOperatorRole() === "OPERATOR"
          ? tournamentOverviewView({ tournamentId: params.id })
          : tournamentDisplayView({ tournamentId: params.id }),
    ],
    [
      "/display/tournaments/:id",
      ({ params }) => tournamentDisplayView({ tournamentId: params.id }),
    ],
    [
      "/tournaments/:tournamentId/sections/:sectionId",
      ({ params }) =>
        getOperatorRole() === "OPERATOR"
          ? sectionOperationView({
              tournamentId: params.tournamentId,
              sectionId: params.sectionId,
            })
          : tournamentDisplayView({
              tournamentId: params.tournamentId,
            }),
    ],
    [
      "/tournaments/:tournamentId/sections/:sectionId/rounds/:roundId",
      ({ params }) =>
        getOperatorRole() === "OPERATOR"
          ? sectionOperationView({
              tournamentId: params.tournamentId,
              sectionId: params.sectionId,
              roundId: params.roundId,
            })
          : tournamentDisplayView({
              tournamentId: params.tournamentId,
            }),
    ],
    ["/players", playerDirectoryView],
    ["/manual", manualView],
    ["/manual/event-day-preflight", manualView],
    ["/system", systemView],
  ]),
  notFound: notFoundView,
  mount(element) {
    view.replaceChildren(element);
    document.querySelector("#page-title")?.focus({ preventScroll: true });
    window.scrollTo(0, 0);
  },
  onLoading() {
    view.replaceChildren(
      element("section", {
        className: "loading-state",
        text: "Loading the application\u2026",
      }),
    );
  },
  onError(error) {
    view.replaceChildren(status(errorSummary(error), "error"));
  },
  onNavigate(path) {
    for (const link of document.querySelectorAll("[data-route-link]")) {
      const route = link.dataset.routeLink;
      const active =
        path === route || (route !== "/" && path.startsWith(`${route}/`));
      link.classList.toggle("active", active);
      if (active) {
        link.setAttribute("aria-current", "page");
      } else {
        link.removeAttribute("aria-current");
      }
    }
  },
});

function applyRoleToShell(role) {
  const operator = role === "OPERATOR";
  document.documentElement.dataset.accessRole = role;
  for (const item of document.querySelectorAll("[data-operator-only]")) {
    item.hidden = !operator;
  }
  document.querySelector("#app-footer-label").textContent = operator
    ? "Local tournament operations"
    : "Tournament boards and player registry";
}

let started = false;
onOperatorRoleChange((role) => {
  applyRoleToShell(role);
  if (started) {
    router.refresh();
  }
});

await loadOperatorSession().catch(() => "PUBLIC");
applyRoleToShell(getOperatorRole());
started = true;
router.start();
