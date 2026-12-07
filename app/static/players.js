import { api } from "./api.js";
import { getOperatorRole } from "./auth.js";
import {
  badge,
  confirmAction,
  element,
  emptyState,
  errorSummary,
  field,
  page,
  pendingAction,
  playerAvatar,
  playerIdentity,
  status,
  table,
} from "./render.js";

function readFileAsDataUrl(file) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.addEventListener("load", () => resolve(reader.result), { once: true });
    reader.addEventListener("error", () => reject(reader.error), { once: true });
    reader.readAsDataURL(file);
  });
}

function playerForm({ player, onSave }) {
  const form = element("form", {
    className: "form-stack",
    attributes: {
      "data-testid": player ? "player-edit-form" : "player-create-form",
    },
  });
  const name = field({
    id: "player_name",
    label: "Player name",
    value: player?.name ?? "",
  });
  name.control.required = true;
  name.control.maxLength = 255;
  const avatar = field({
    id: "player_avatar",
    label: "Avatar",
    type: "file",
    help: "Choose a PNG, JPEG, or WebP up to 5 MB. We will center and resize it automatically.",
  });
  avatar.control.accept = "image/png,image/jpeg,image/webp";
  const preview = element("div", { className: "avatar-preview" });
  let selectedAvatar = player?.avatar ?? null;
  let removeAvatar = false;
  const remove = element("button", {
    className: "button button-secondary button-small",
    text: "Remove avatar",
    attributes: { type: "button" },
  });
  remove.hidden = !selectedAvatar;
  const updatePreview = () => {
    preview.replaceChildren(
      playerAvatar({
        name: name.control.value.trim() || "New player",
        avatar: selectedAvatar,
      }),
      element("span", {
        className: "muted",
        text: selectedAvatar
          ? "Avatar ready to save"
          : "No avatar yet. Your initials will be shown.",
      }),
    );
    remove.hidden = !selectedAvatar;
  };
  updatePreview();
  name.control.addEventListener("input", updatePreview);
  avatar.control.addEventListener("change", async () => {
    const file = avatar.control.files?.[0];
    if (!file) {
      return;
    }
    if (file.size > 5 * 1024 * 1024) {
      avatar.control.value = "";
      selectedAvatar = player?.avatar ?? null;
      removeAvatar = false;
      updatePreview();
      result.replaceChildren(
        status("Avatar image must be 5 MB or smaller.", "error"),
      );
      return;
    }
    try {
      selectedAvatar = await readFileAsDataUrl(file);
      removeAvatar = false;
      updatePreview();
      result.replaceChildren();
    } catch {
      result.replaceChildren(status("The selected avatar could not be read.", "error"));
    }
  });
  remove.addEventListener("click", () => {
    avatar.control.value = "";
    selectedAvatar = null;
    removeAvatar = true;
    updatePreview();
  });
  const submit = element("button", {
    className: "button",
    text: player ? "Save player" : "Create player",
    attributes: { type: "submit" },
  });
  const result = element("div", { className: "result-slot" });
  result.dataset.testid = player ? "player-edit-result" : "player-create-result";
  const avatarArea = element("div", { className: "avatar-editor" });
  avatarArea.append(
    element("p", {
      className: "helper-copy",
      text: "Fla Chess does not find photos on this laptop. Upload an image to this player profile.",
    }),
    avatar.wrapper,
    element("p", {
      className: "muted",
      text: "Initials will be shown until an avatar is uploaded.",
    }),
    preview,
    remove,
  );
  form.append(name.wrapper, avatarArea, submit, result);
  form.addEventListener("submit", (event) => {
    event.preventDefault();
    void pendingAction(submit, async () => {
      result.replaceChildren(status(player ? "Saving player\u2026" : "Creating player\u2026"));
      try {
        const values = { name: name.control.value.trim() };
        const file = avatar.control.files?.[0];
        if (file) {
          if (file.size > 5 * 1024 * 1024) {
            throw new Error("Avatar image must be 5 MB or smaller.");
          }
          values.avatar = await readFileAsDataUrl(file);
        } else if (removeAvatar) {
          values.avatar = null;
        }
        if (player) {
          await onSave(`/api/players/${player.id}`, values, "patch");
        } else {
          await onSave("/api/players", values, "post");
        }
      } catch (error) {
        if (error?.name !== "AbortError") {
          result.replaceChildren(
            status(
              error instanceof Error && error.message === "Avatar image must be 5 MB or smaller."
                ? error.message
                : errorSummary(error),
              "error",
            ),
          );
        }
      }
    });
  });
  return form;
}

export function playerDirectoryView() {
  const operator = getOperatorRole() === "OPERATOR";
  const root = page({
    eyebrow: "Player registry",
    title: "Players",
    description: operator
      ? "Maintain reusable player records for tournament registration."
      : "Browse the player registry and create a player profile.",
  });
  root.classList.add("catalog-page");
  root.dataset.testid = "players-page";
  const layout = element("div", { className: "catalog-layout" });
  const directoryCard = element("section", { className: "card" });
  directoryCard.append(element("h2", { text: "Player directory" }));
  const directoryResult = element("div", { className: "result-slot" });
  directoryResult.dataset.testid = "player-directory";
  directoryCard.append(directoryResult);

  const editorCard = element("section", { className: "card" });
  layout.append(directoryCard, editorCard);
  if (operator) {
    const shareCard = element("section", {
      className: "card player-registration-share",
      attributes: { "data-testid": "player-registration-share" },
    });
    const registrationUrl = `${window.location.origin}/#/players`;
    const qr = element("img", {
      className: "player-registration-qr",
      attributes: {
        src: "/api/player-registration-qr",
        alt: "QR code for the public player registration page",
        width: "320",
        height: "320",
      },
    });
    shareCard.append(
      badge("Phone registration", "accent"),
      element("h2", { text: "Let players join from their own devices" }),
      element("p", {
        className: "muted",
        text: "Players can create their profile and choose an avatar from their phone without an operator account.",
      }),
      element("div", { className: "player-registration-share-content" }),
    );
    shareCard.lastElementChild.append(
      qr,
      element("div", { className: "player-registration-share-copy" }),
    );
    shareCard.querySelector(".player-registration-share-copy").append(
      element("p", {
        text: "Scan this code, or share this address:",
      }),
      element("a", {
        className: "record-link player-registration-url",
        text: registrationUrl,
        attributes: { href: registrationUrl },
      }),
      element("p", {
        className: "muted",
        text: "The phone must be able to reach this Fla Chess address. If it shows localhost, open Fla Chess with the event's phone-reachable hostname instead.",
      }),
      element("a", {
        className: "button button-secondary button-small",
        text: "Download QR image",
        attributes: {
          href: "/api/player-registration-qr",
          download: "fla-chess-player-registration.png",
        },
      }),
    );
    layout.append(shareCard);
  }
  root.append(layout);
  let activeSignal;

  function showEditor(player = null) {
    if (!operator && player) {
      return;
    }
    editorCard.replaceChildren(
      badge(player ? "Edit player" : "Player creation", "accent"),
      element("h2", { text: player ? player.name : "New player" }),
    );
    const form = playerForm({
      player,
      onSave: async (path, values, method) => {
        await api[method](path, values, { signal: activeSignal });
        showEditor();
        await loadPlayers(activeSignal);
      },
    });
    editorCard.append(form);
    if (player) {
      const cancel = element("button", {
        className: "button button-secondary",
        text: "Cancel edit",
        attributes: { type: "button" },
      });
      cancel.addEventListener("click", () => showEditor(), {
        signal: activeSignal,
      });
      editorCard.append(cancel);
    }
  }

  async function loadPlayers(signal) {
    directoryResult.replaceChildren(status("Loading players\u2026"));
    try {
      const players = await api.get("/api/player-summaries", { signal });
      if (!players.length) {
        directoryResult.replaceChildren(
          emptyState("No players", "Create a player before registering entries."),
        );
        return;
      }
      const columns = [
        {
          key: "name",
          label: "Player",
          render: (name, player) =>
            playerIdentity({ name, avatar: player.avatar }),
        },
      ];
      if (operator) {
        columns.push({
          key: "id",
          label: "Action",
          render: (_id, player) => {
            const edit = element("button", {
              className: "button button-secondary button-small",
              text: "Edit",
              attributes: { type: "button" },
            });
            edit.addEventListener("click", () => showEditor(player), {
              signal,
            });
            return edit;
          },
        });
      }
      directoryResult.replaceChildren(
        table({
          caption: "Player directory",
          columns,
          rows: players,
        }),
      );
    } catch (error) {
      if (!signal.aborted && error?.name !== "AbortError") {
        directoryResult.replaceChildren(status(errorSummary(error), "error"));
      }
    }
  }

  showEditor();
  return {
    title: "Players",
    element: root,
    activate({ signal }) {
      activeSignal = signal;
      void loadPlayers(signal);
    },
  };
}

function registrationRoster(
  players,
  participants,
  onRegister,
  onRegisterAll,
  onUnregister,
  signal,
) {
  const roster = element("div", { className: "player-action-list" });
  const registered = new Map(
    participants.map((participant) => [participant.player_id, participant]),
  );
  const unregistered = players.filter((player) => !registered.has(player.id));
  const heading = element("div", { className: "list-heading" });
  const headingCopy = element("div");
  headingCopy.append(
    element("h3", { text: "Tournament roster" }),
    element("span", {
      className: "count-label",
      text: `${participants.length} of ${players.length} registered`,
    }),
  );
  heading.append(headingCopy);
  if (unregistered.length) {
    const addAll = element("button", {
      className: "button button-secondary button-small",
      text: `Add all ${unregistered.length}`,
      attributes: {
        type: "button",
        "aria-label": `Add all ${unregistered.length} available players to the tournament`,
      },
    });
    addAll.addEventListener(
      "click",
      () =>
        void pendingAction(addAll, () =>
          onRegisterAll(unregistered.map((player) => player.id)),
        ),
      { signal },
    );
    heading.append(addAll);
  }
  roster.append(heading);

  for (const player of players) {
    const participant = registered.get(player.id);
    const row = element("div", {
      className: `player-action-row${participant ? " is-registered" : ""}`,
    });
    const identity = playerIdentity({
      name: player.name,
      avatar: player.avatar,
    });
    const button = element("button", {
      className: `button button-small roster-action ${
        participant ? "button-danger" : "button-secondary"
      }`,
      text: participant ? "\u2212 Remove" : "+ Add",
      attributes: {
        type: "button",
        "data-player-id": player.id,
        "aria-label": participant
          ? `Remove ${player.name} from the tournament`
          : `Add ${player.name} to the tournament`,
      },
    });
    button.addEventListener(
      "click",
      () =>
        void pendingAction(button, () =>
          participant
            ? onUnregister(participant.registration_id, player.name, player.id)
            : onRegister(player.id),
        ),
      { signal },
    );
    row.append(identity, button);
    roster.append(row);
  }
  return roster;
}

export function tournamentRegistrationCard(tournament, signal, onChange = null) {
  const card = element("section", { className: "card" });
  card.append(
    badge(
      tournament.lifecycle === "draft" ? "Draft registration" : "Participant roster",
      tournament.lifecycle === "draft" ? "accent" : "neutral",
    ),
    element("h2", { text: "Registered players" }),
  );
  const actionArea = element("div", { className: "registration-actions" });
  const result = element("div", { className: "result-slot" });
  card.append(actionArea, result);

  async function pendingRegistration(operation) {
    actionArea.inert = true;
    actionArea.setAttribute("aria-busy", "true");
    try {
      return await operation();
    } finally {
      actionArea.inert = false;
      actionArea.removeAttribute("aria-busy");
    }
  }

  async function loadRegistration() {
    result.replaceChildren(status("Loading registrations\u2026"));
    try {
      const requests = [
        api.get(`/api/tournaments/${tournament.id}/participants`, { signal }),
      ];
      if (tournament.lifecycle === "draft") {
        requests.push(api.get("/api/player-summaries", { signal }));
      }
      const [participants, players = []] = await Promise.all(requests);
      actionArea.replaceChildren();
      if (tournament.lifecycle === "draft") {
        if (!players.length) {
          actionArea.append(
            element("p", {
              className: "muted",
              text: "Create a player in the player directory before registration.",
            }),
          );
        } else {
          actionArea.append(
            registrationRoster(
              players,
              participants,
              registerPlayer,
              registerAllPlayers,
              unregisterPlayer,
              signal,
            ),
          );
        }
        result.replaceChildren(
          participants.length
            ? element("p", {
                className: "helper-copy",
                text: "Add and remove players directly. Changes are saved immediately.",
              })
            : emptyState("No registered players", "Select Add next to a player above."),
        );
        return;
      }
      if (!participants.length) {
        result.replaceChildren(
          emptyState("No registered players", "The tournament roster is empty."),
        );
        return;
      }
      result.replaceChildren(
        table({
          caption: "Registered players",
          columns: [
            {
              key: "player_name",
              label: "Player",
              render: (name, participant) =>
                playerIdentity({
                  name,
                  avatar: participant.player_avatar,
                }),
            },
          ],
          rows: participants,
        }),
      );
    } catch (error) {
      if (!signal.aborted && error?.name !== "AbortError") {
        result.replaceChildren(status(errorSummary(error), "error"));
      }
    }
  }

  async function registerPlayer(playerId) {
    await pendingRegistration(async () => {
      try {
        await api.post(
          `/api/tournaments/${tournament.id}/participants`,
          { player_id: playerId },
          { signal },
        );
        await onChange?.({ focusPlayerId: playerId });
      } catch (error) {
        if (!signal.aborted && error?.name !== "AbortError") {
          result.replaceChildren(status(errorSummary(error), "error"));
        }
      }
    });
  }

  async function registerAllPlayers(playerIds) {
    await pendingRegistration(async () => {
      try {
        for (const playerId of playerIds) {
          await api.post(
            `/api/tournaments/${tournament.id}/participants`,
            { player_id: playerId },
            { signal },
          );
        }
        await onChange?.();
      } catch (error) {
        if (!signal.aborted && error?.name !== "AbortError") {
          await loadRegistration();
          result.replaceChildren(
            status(
              `${errorSummary(error)} Some earlier players may already be registered.`,
              "error",
            ),
          );
        }
      }
    });
  }

  async function unregisterPlayer(registrationId, playerName, playerId) {
    if (!confirmAction(`Unregister ${playerName} from ${tournament.name}?`)) {
      return;
    }
    await pendingRegistration(async () => {
      try {
        await api.delete(
          `/api/tournaments/${tournament.id}/participants/${registrationId}`,
          { signal },
        );
        await onChange?.({ focusPlayerId: playerId });
      } catch (error) {
        if (!signal.aborted && error?.name !== "AbortError") {
          result.replaceChildren(status(errorSummary(error), "error"));
        }
      }
    });
  }

  void loadRegistration();
  return card;
}
