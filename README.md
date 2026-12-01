<div align="center">
  <img src="app/static/fla_chess_icon.png" alt="Fla Chess king on a chessboard" width="140">

  # Fla Chess

  **Run the tournament. Keep your eyes on the board.**

  A self-hosted tournament desk for blitz chess: registrations, pairings,
  live standings, and the final ceremony in one focused operator workspace.

  [See the walkthrough](#from-first-move-to-final-table) ·
  [Get started](docs/GETTING_STARTED.md) ·
  [Explore the data model](docs/DATA.md)
</div>

---

## The tournament room, without the spreadsheet

Fla Chess gives a single operator the complete path from an empty draft to a
finished tournament. It is deliberately local, direct, and calm enough to use
while the clock is running.

<p align="center">
  <img src="app/static/sc_main_screen.png" alt="Fla Chess tournament control room" width="100%">
</p>

### One desk. Every round.

<table>
  <tr>
    <td width="33%" valign="top">
      <strong>Set the field</strong><br>
      Build reusable player records with personal avatars, create tournaments,
      assign sections, seed players, and define the route through the event.
    </td>
    <td width="33%" valign="top">
      <strong>Run the games</strong><br>
      Create Swiss, round-robin, or knockout pairings, review the plan, record
      results, handle byes, and keep the next round moving.
    </td>
    <td width="33%" valign="top">
      <strong>Tell the story</strong><br>
      Show live pairings and standings on a public board, revisit earlier
      rounds, and finish with preserved champions and podiums.
    </td>
  </tr>
</table>

## From first move to final table

### 01 — Open the catalog

Create a draft, see what is active, and return to completed events without
hiding structure behind a wall of forms. The creation form can optionally add
phase 1 with a selected format, so a common tournament setup starts one step
ahead.

<p align="center">
  <img src="app/static/sc_tournament_list.png" alt="Tournament catalog and draft creation form" width="100%">
</p>

### 02 — Shape the tournament

Draft workspaces connect player registration, phases, sections, seeds,
planned rounds, and ordered tie-break rules. Fla Chess keeps activation
blocked until the tournament is ready. Available players can be registered to
the tournament or assigned to a section in one action while individual Add and
Remove controls remain available.

### 03 — Play the round

The operation view puts the active round and incomplete results first.
Pairing previews stay separate from commitment, so an operator can inspect
named pairings, colors, byes, warnings, and format policy before writing a new
round.

### 04 — Close with a ceremony

Finished sections retain their final standings. The read-only player display
opens in its own tab, refreshes every 30 seconds, and turns those preserved
results into champions, podiums, and browsable history. Manual refresh remains
available, and automatic refresh can be paused while viewers study the tables.

<p align="center">
  <img src="app/static/sc_tournament_ending.png" alt="Fla Chess finished tournament ceremony" width="100%">
</p>

## Designed for a live room

- **Player avatars** stored as normalized 200×200 Base64 PNGs and shown
  throughout rosters, games, standings, and ceremonies.
- **Role-aware navigation**: PUBLIC visitors see the player registry and
  tournament displays, while OPERATOR gets setup, pairings, results, and
  closeout controls.
- **Transactional pairing generation** with preview, revalidation, and
  conflict recovery.
- **Swiss, round-robin, and knockout support** through the same operation flow.
- **Authoritative standings and tie-breaks** recomputed after result changes.
- **A read-only tournament display** for a shared screen in the playing room.
- **No frontend build step**: browser-native JavaScript and CSS served by FastAPI.
- **Local persistence** in PostgreSQL, with migrations managed by Alembic.

## Start the board

The shortest local path is Docker Compose:

```powershell
Copy-Item .env.example .env
docker compose up --build
```

Then open [https://localhost](https://localhost). Caddy serves the application
through automatic local HTTPS and redirects HTTP to HTTPS. The generated local
certificate is private to this Caddy instance, so the browser may require a
one-time trust decision. For a public deployment, point `CADDY_SITE_ADDRESS`
at a DNS name that resolves to the host; Caddy will obtain and renew a
publicly trusted certificate automatically.

For host-based development, database tools, migrations, API behavior, and
operator workflows, follow the
**[getting-started guide](docs/GETTING_STARTED.md)**.

## Choose your next document

| I want to… | Start here |
| --- | --- |
| Install and run Fla Chess | [Getting started](docs/GETTING_STARTED.md) |
| Understand the project shape | [Design](docs/DESIGN.md) |
| Work with tournaments and persisted data | [Data model](docs/DATA.md) |
| Trace pairing automation | [Automation](docs/AUTOMATION.md) |
| Understand ranking rules | [Tie-breaks](docs/TIE_BREAKS.md) |
| Run browser-level application tests | [End-to-end testing](docs/E2E_TESTING.md) |
| Reuse server-side CRUD patterns | [CRUD helpers](docs/CRUD_HELPERS.md) |
| Study how AgentOps Bootstrap shaped this project | [Case study](docs/AGENTOPS_BOOTSTRAP_CASE_STUDY.md) |
| Follow repository task history | [Workflow](docs/workflow/README.md) |

## Built with

**Caddy** · **FastAPI** · **PostgreSQL** · **SQLAlchemy** · **Alembic** ·
**browser-native JavaScript**

> Fla Chess uses one shared operator credential. Its signed session protects
> API mutations and SQLAdmin; read-only API access and player creation remain
> public. Review the
> [deployment security guidance](docs/GETTING_STARTED.md#public-deployment-security)
> before exposing the service beyond a trusted local environment.
