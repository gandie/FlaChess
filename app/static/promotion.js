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

function drawUrlBlock(context, value, x, y, maxWidth, lineHeight) {
  const lines = [];
  let line = "";
  for (const character of value) {
    const candidate = `${line}${character}`;
    if (line && context.measureText(candidate).width > maxWidth) {
      lines.push(line);
      line = character;
    } else {
      line = candidate;
    }
  }
  lines.push(line);
  lines.slice(0, 2).forEach((valueLine, index) => {
    context.fillText(valueLine, x, y + index * lineHeight);
  });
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

function drawChessFrame(context) {
  const boardWidth = 210;
  const square = 52.5;
  for (let row = 0; row < Math.ceil(HEIGHT / square); row += 1) {
    for (let column = 0; column < 4; column += 1) {
      const inHeader = row * square < 520;
      context.fillStyle =
        (row + column) % 2 === 0
          ? inHeader
            ? "rgba(248, 247, 243, 0.045)"
            : "rgba(25, 28, 32, 0.045)"
          : "rgba(214, 165, 75, 0.018)";
      context.fillRect(
        column * square,
        row * square,
        square,
        square,
      );
    }
  }

  context.fillStyle = COLORS.brass;
  context.fillRect(0, 0, WIDTH, 14);
  context.fillRect(boardWidth, 0, 4, HEIGHT);
  context.fillRect(WIDTH - 48, 0, 48, HEIGHT);
  context.fillStyle = COLORS.scorecard;
  for (let y = 0; y < HEIGHT; y += 58) {
    context.fillRect(WIDTH - 36, y + 10, 24, 28);
  }
}

function drawEventDetails(
  context,
  tournament,
  venueContact,
) {
  const x = 280;
  const width = 700;
  context.fillStyle = COLORS.graphite;
  context.font = '700 22px "Cascadia Mono", Consolas, monospace';
  context.fillText("DATE & TIME", x, 600);
  context.fillStyle = COLORS.charcoal;
  context.font = '700 38px "Palatino Linotype", Georgia, serif';
  const dateBottom = drawTextBlock(
    context,
    dateRange(tournament),
    x,
    652,
    width,
    46,
    2,
  );

  let y = dateBottom + 42;
  if (tournament.time_control) {
    context.fillStyle = COLORS.graphite;
    context.font = '700 22px "Cascadia Mono", Consolas, monospace';
    context.fillText("TIME CONTROL", x, y);
    context.fillStyle = COLORS.charcoal;
    context.font = '700 34px "Aptos", "Segoe UI", sans-serif';
    context.fillText(tournament.time_control, x, y + 44);
    y += 105;
  }

  if (venueContact.trim()) {
    context.fillStyle = COLORS.graphite;
    context.font = '700 22px "Cascadia Mono", Consolas, monospace';
    context.fillText("VENUE / CONTACT", x, y);
    context.fillStyle = COLORS.charcoal;
    context.font = '700 34px "Aptos", "Segoe UI", sans-serif';
    y = drawTextBlock(context, venueContact, x, y + 48, width, 42, 2) + 25;
  }

  if (tournament.description) {
    context.fillStyle = COLORS.silver;
    context.font = '400 29px "Aptos", "Segoe UI", sans-serif';
    drawTextBlock(context, tournament.description, x, y + 28, width, 38, 3);
  }
}

async function renderFlyer(
  canvas,
  tournament,
  venueContact,
  includeDisplayQr,
) {
  const [icon, qr] = await Promise.all([
    loadImage("/static/fla_chess_icon.png"),
    includeDisplayQr
      ? loadImage(`/api/tournaments/${tournament.id}/promotion-qr`)
      : Promise.resolve(null),
  ]);
  await document.fonts.ready;

  const context = canvas.getContext("2d");
  if (!context) {
    throw new Error("The flyer preview is not available in this browser.");
  }

  context.fillStyle = COLORS.scorecard;
  context.fillRect(0, 0, WIDTH, HEIGHT);
  context.fillStyle = COLORS.charcoal;
  context.fillRect(0, 0, WIDTH, 520);
  context.fillStyle = COLORS.scorecard;
  context.fillRect(0, 520, WIDTH, HEIGHT - 520);
  drawChessFrame(context);

  context.drawImage(icon, 280, 70, 104, 104);
  context.fillStyle = COLORS.porcelain;
  context.font = '700 25px "Cascadia Mono", Consolas, monospace';
  context.fillText("FLA CHESS", 418, 108);
  context.fillStyle = COLORS.brass;
  context.font = '700 20px "Cascadia Mono", Consolas, monospace';
  context.fillText("OPEN TOURNAMENT", 418, 145);

  context.fillStyle = COLORS.porcelain;
  context.font = '700 72px "Palatino Linotype", Georgia, serif';
  drawTextBlock(context, tournament.name, 280, 260, 700, 80, 3);
  drawEventDetails(context, tournament, venueContact);

  const footerY = 1080;
  context.fillStyle = COLORS.charcoal;
  context.fillRect(280, footerY, 700, 210);
  context.fillStyle = COLORS.brass;
  context.fillRect(280, footerY, 700, 10);

  if (includeDisplayQr && qr) {
    context.fillStyle = COLORS.porcelain;
    context.fillRect(302, footerY + 30, 160, 160);
    context.drawImage(qr, 312, footerY + 40, 140, 140);
    context.fillStyle = COLORS.brass;
    context.font = '700 20px "Cascadia Mono", Consolas, monospace';
    context.fillText("FOLLOW THE EVENT", 500, footerY + 58);
    context.fillStyle = COLORS.porcelain;
    context.font = '700 20px "Cascadia Mono", Consolas, monospace';
    drawUrlBlock(
      context,
      displayUrl(tournament),
      500,
      footerY + 108,
      450,
      28,
    );
    context.fillStyle = COLORS.scorecard;
    context.font = '400 21px "Aptos", "Segoe UI", sans-serif';
    context.fillText(
      "Scan for pairings, results, and standings.",
      500,
      footerY + 180,
    );
  } else {
    context.fillStyle = COLORS.brass;
    context.font = '700 22px "Cascadia Mono", Consolas, monospace';
    context.fillText("TAKE YOUR PLACE AT THE BOARD", 322, footerY + 66);
    context.fillStyle = COLORS.porcelain;
    context.font = '700 62px "Palatino Linotype", Georgia, serif';
    context.fillText("Your move.", 322, footerY + 142);
    context.font = '400 24px "Aptos", "Segoe UI", sans-serif';
    context.fillStyle = COLORS.scorecard;
    context.fillText("Meet us over the board.", 322, footerY + 184);
  }
}

export function tournamentFlyerCard(tournament, signal) {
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
  const includeQr = element("input", {
    attributes: {
      id: `tournament_${tournament.id}_flyer_qr`,
      type: "checkbox",
    },
  });
  includeQr.checked = true;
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
      await renderFlyer(
        canvas,
        tournament,
        venue.value,
        includeQr.checked,
      );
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
  includeQr.addEventListener("change", () => void updatePreview(), { signal });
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
    element("label", {
      className: "tournament-flyer-qr-option",
      text: "Include public tournament display QR",
      attributes: { for: includeQr.id },
    }),
    element("p", {
      className: "field-help",
      text: "Turn this off when the display is private, temporary, or may become unavailable.",
    }),
    element("div", { className: "tournament-flyer-actions" }),
    canvas,
    result,
  );
  card
    .querySelector(".tournament-flyer-qr-option")
    .prepend(includeQr);
  card.querySelector(".tournament-flyer-actions").append(update, download);
  void updatePreview();
  return card;
}
