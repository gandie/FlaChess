import { element, errorSummary, status } from "./render.js";

const WIDTH = 1080;
const HEIGHT = 1350;
const COLORS = {
  charcoal: "#191c20",
  graphite: "#222529",
  porcelain: "#f8f7f3",
  scorecard: "#e7e5df",
  brass: "#d6a54b",
  silver: "#6b7278",
};

function loadImage(path) {
  return new Promise((resolve, reject) => {
    const image = new Image();
    image.addEventListener("load", () => resolve(image), { once: true });
    image.addEventListener(
      "error",
      () => reject(new Error("The flyer image could not be loaded.")),
      { once: true },
    );
    image.src = path;
  });
}

function wrapText(context, text, maxWidth) {
  const words = text.trim().split(/\s+/).filter(Boolean);
  if (!words.length) {
    return [];
  }
  const lines = [];
  let line = words.shift();
  for (const word of words) {
    const candidate = `${line} ${word}`;
    if (context.measureText(candidate).width <= maxWidth) {
      line = candidate;
    } else {
      lines.push(line);
      line = word;
    }
  }
  lines.push(line);
  return lines;
}

function drawTextBlock(context, text, x, y, maxWidth, lineHeight, maxLines = 4) {
  const lines = wrapText(context, text, maxWidth).slice(0, maxLines);
  lines.forEach((line, index) => {
    context.fillText(line, x, y + index * lineHeight);
  });
  return y + lines.length * lineHeight;
}

function dateRange(tournament) {
  if (!tournament.starts_at) {
    return "DATE TO BE ANNOUNCED";
  }
  const starts = new Date(tournament.starts_at);
  const formatter = new Intl.DateTimeFormat(undefined, {
    dateStyle: "long",
    timeStyle: "short",
  });
  if (!tournament.ends_at) {
    return formatter.format(starts);
  }
  return `${formatter.format(starts)} — ${formatter.format(
    new Date(tournament.ends_at),
  )}`;
}

function formatLabel(format) {
  return {
    swiss: "Swiss",
    round_robin: "Round robin",
    knockout: "Knockout",
  }[format] ?? format;
}

function displayUrl(tournament) {
  return `${window.location.origin}/#/display/tournaments/${tournament.id}`;
}

function slug(value) {
  return value
    .toLowerCase()
    .normalize("NFKD")
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-|-$/g, "");
}

async function renderFlyer(canvas, tournament, workspace, venueContact) {
  const [icon, qr] = await Promise.all([
    loadImage("/static/fla_chess_icon.png"),
    loadImage(`/api/tournaments/${tournament.id}/promotion-qr`),
  ]);
  await document.fonts.ready;

  const context = canvas.getContext("2d");
  if (!context) {
    throw new Error("The flyer preview is not available in this browser.");
  }

  context.fillStyle = COLORS.scorecard;
  context.fillRect(0, 0, WIDTH, HEIGHT);
  context.fillStyle = COLORS.charcoal;
  context.fillRect(0, 0, WIDTH, 430);
  context.fillStyle = COLORS.brass;
  context.fillRect(0, 0, WIDTH, 18);

  context.drawImage(icon, 72, 70, 112, 112);
  context.fillStyle = COLORS.porcelain;
  context.font = '700 30px "Cascadia Mono", Consolas, monospace';
  context.fillText("FLA CHESS · TOURNAMENT", 220, 112);
  context.fillStyle = COLORS.brass;
  context.font = '700 23px "Cascadia Mono", Consolas, monospace';
  context.fillText("OPEN FOR PLAYERS", 220, 158);

  context.fillStyle = COLORS.porcelain;
  context.font = '700 74px "Palatino Linotype", Georgia, serif';
  drawTextBlock(context, tournament.name, 72, 250, 936, 86, 3);

  context.fillStyle = COLORS.graphite;
  context.font = '700 22px "Cascadia Mono", Consolas, monospace';
  context.fillText("DATE & TIME", 72, 500);
  context.fillStyle = COLORS.charcoal;
  context.font = '700 38px "Palatino Linotype", Georgia, serif';
  const dateBottom = drawTextBlock(
    context,
    dateRange(tournament),
    72,
    552,
    936,
    46,
    2,
  );

  let y = dateBottom + 42;
  if (tournament.time_control) {
    context.fillStyle = COLORS.graphite;
    context.font = '700 22px "Cascadia Mono", Consolas, monospace';
    context.fillText("TIME CONTROL", 72, y);
    context.fillStyle = COLORS.charcoal;
    context.font = '700 34px "Aptos", "Segoe UI", sans-serif';
    context.fillText(tournament.time_control, 72, y + 44);
    y += 105;
  }

  if (venueContact.trim()) {
    context.fillStyle = COLORS.graphite;
    context.font = '700 22px "Cascadia Mono", Consolas, monospace';
    context.fillText("VENUE / CONTACT", 72, y);
    context.fillStyle = COLORS.charcoal;
    context.font = '700 34px "Aptos", "Segoe UI", sans-serif';
    y = drawTextBlock(context, venueContact, 72, y + 48, 936, 42, 2) + 25;
  }

  if (tournament.description) {
    context.fillStyle = COLORS.silver;
    context.font = '400 29px "Aptos", "Segoe UI", sans-serif';
    y = drawTextBlock(context, tournament.description, 72, y + 28, 936, 38, 3);
  }

  const formats = [...new Set(workspace.phases.map((phase) => formatLabel(phase.format)))];
  if (formats.length) {
    context.fillStyle = COLORS.brass;
    context.font = '700 22px "Cascadia Mono", Consolas, monospace';
    context.fillText(formats.join(" · ").toUpperCase(), 72, 1040);
  }

  context.fillStyle = COLORS.porcelain;
  context.fillRect(72, 1080, 936, 210);
  context.drawImage(qr, 92, 1100, 170, 170);
  context.fillStyle = COLORS.graphite;
  context.font = '700 22px "Cascadia Mono", Consolas, monospace';
  context.fillText("FOLLOW THE EVENT", 300, 1132);
  context.fillStyle = COLORS.charcoal;
  context.font = '700 29px "Palatino Linotype", Georgia, serif';
  drawTextBlock(context, displayUrl(tournament), 300, 1182, 655, 36, 2);
  context.fillStyle = COLORS.silver;
  context.font = '400 23px "Aptos", "Segoe UI", sans-serif';
  context.fillText("Scan for pairings, results, and standings.", 300, 1252);
}

export function tournamentFlyerCard(tournament, workspace, signal) {
  const card = element("section", {
    className: "card tournament-flyer-card",
    attributes: { "data-testid": "tournament-flyer-card" },
  });
  const venue = element("input", {
    attributes: {
      id: `tournament_${tournament.id}_flyer_venue`,
      maxlength: "140",
      placeholder: "Venue · organizer · registration contact",
    },
  });
  const canvas = element("canvas", {
    className: "tournament-flyer-preview",
    attributes: {
      width: String(WIDTH),
      height: String(HEIGHT),
      "aria-label": `Promotion flyer preview for ${tournament.name}`,
    },
  });
  const result = element("div", { className: "result-slot compact" });
  const update = element("button", {
    className: "button button-secondary button-small",
    text: "Update flyer preview",
    attributes: { type: "button" },
  });
  const download = element("button", {
    className: "button button-small",
    text: "Download flyer PNG",
    attributes: { type: "button", disabled: "disabled" },
  });

  async function updatePreview() {
    result.replaceChildren(status("Preparing flyer\u2026"));
    download.disabled = true;
    try {
      await renderFlyer(canvas, tournament, workspace, venue.value);
      result.replaceChildren(
        status("Flyer ready to download.", "success"),
      );
      download.disabled = false;
    } catch (error) {
      if (!signal.aborted) {
        result.replaceChildren(status(errorSummary(error), "error"));
      }
    }
  }

  update.addEventListener("click", () => void updatePreview(), { signal });
  download.addEventListener(
    "click",
    () => {
      canvas.toBlob((blob) => {
        if (!blob) {
          result.replaceChildren(
            status("The flyer image could not be created.", "error"),
          );
          return;
        }
        const link = document.createElement("a");
        link.href = URL.createObjectURL(blob);
        link.download = `${slug(tournament.name) || "tournament"}-flyer.png`;
        link.click();
        URL.revokeObjectURL(link.href);
      }, "image/png");
    },
    { signal },
  );

  card.append(
    element("span", { className: "tournament-next-label", text: "Promotion" }),
    element("h2", { text: "Create an event flyer" }),
    element("p", {
      className: "muted",
      text: "Build a shareable PNG from this draft. The venue/contact line stays only in this browser view.",
    }),
    element("label", {
      text: "Venue / contact line",
      attributes: { for: venue.id },
    }),
    venue,
    element("p", {
      className: "field-help",
      text: "Optional. Add an address, organizer, phone, or registration contact.",
    }),
    element("div", { className: "tournament-flyer-actions" }),
    canvas,
    result,
  );
  card.querySelector(".tournament-flyer-actions").append(update, download);
  void updatePreview();
  return card;
}
