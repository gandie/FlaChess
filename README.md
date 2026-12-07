<div align="center">
  <img src="app/static/fla_chess_icon.png" alt="Fla Chess king on a chessboard" width="140">

  # Fla Chess

  **Run the tournament. Keep your eyes on the board.**

  A self-hosted event-room system for over-the-board chess: player
  registration, pairings, live results, public displays, promotion, and the
  final ceremony in one focused operator workspace. Built for live
  events—and improved by what real tournament operation reveals.

  [See the walkthrough](#from-first-move-to-final-table) ·
  [Get started](docs/GETTING_STARTED.md) ·
  [Explore the data model](docs/DATA.md)
</div>

---

## The tournament room, without the spreadsheet

Fla Chess gives a single organizer or arbiter the complete event-room path from
an empty draft to a finished tournament. It is deliberately local, direct, and
calm enough to use while the clock is running.

It is strongest for clubs, schools, local opens, and other in-person events
where the operator wants to own the deployment and keep registration, promotion,
pairings, results, and the spectator display in one place.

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
  <img src="app/static/sc_tournament_create.png" alt="Tournament creation form with an optional opening phase" width="400">
</p>

### 02 — Shape the tournament

Draft workspaces connect player registration, phases, sections, seeds,
planned rounds, and ordered tie-break rules. Fla Chess keeps activation
blocked until the tournament is ready. Available players can be registered to
the tournament or assigned to a section in one action while individual Add and
Remove controls remain available.

<p align="center">
  <img src="app/static/sc_tournament_setup.png" alt="Swiss phase setup with a section roster and four assigned players" width="85%">
</p>

### 03 — Play the round

The operation view puts the active round and incomplete results first.
Pairing previews stay separate from commitment, so an operator can inspect
named pairings, colors, byes, warnings, and format policy before writing a new
round.

<p align="center">
  <img src="app/static/sc_pairing_preview.png" alt="Section operation showing a Swiss pairing preview before confirmation" width="100%">
</p>

### 04 — Close with a ceremony

Finished sections retain their final standings. The read-only player display
opens in its own tab, refreshes every 30 seconds, and turns those preserved
results into champions, podiums, and browsable history. Manual refresh remains
available, and automatic refresh can be paused while viewers study the tables.

<p align="center">
  <img src="app/static/sc_tournament_ending.png" alt="Fla Chess finished tournament ceremony" width="100%">
</p>

## A tournament platform that learns from tournaments

Fla Chess is not only tested in isolation. Feedback from live tournament
operation is captured, separated into confirmed observations and hypotheses,
and turned into prioritized, independently completed tasks. Each cycle records
what was measured, what changed, what was deliberately deferred, and the
validation evidence before being archived.

That feedback loop has already delivered faster result entry, cacheable avatar
delivery, clearer empty-phase cleanup, an event-day operator preflight, and
phone-based player registration with an in-process QR code. It is a permanent
part of the system, not an occasional retrospective. See the
[feedback archive](docs/workflow/archive/README.md) for the evidence trail.

## Designed for a live room

- **Complete tournament operations** from draft setup through pairings,
  results, standings, closeout, and final ceremony.
- **Swiss, round-robin, knockout, and manual pairings** through one consistent
  operation flow, with preview and confirmation before generated rounds.
- **Fast, measured result entry** that updates the changed game and standings
  without reloading unrelated section data.
- **Phone-friendly registration**: players can create profiles and choose
  avatars from their own devices, with operator-visible QR sharing.
- **Player avatars with clear fallbacks**: normalized uploads, cacheable image
  URLs, initials before upload, and consistent display throughout the event.
- **Role-aware navigation**: PUBLIC visitors see the player registry and
  tournament displays, while OPERATOR gets setup, pairings, results, and
  closeout controls.
- **Transactional pairing and standings** with preview, revalidation, conflict
  recovery, persisted snapshots, and supported tie-break explanations.
- **A read-only player display** for a shared screen, including live pairings,
  round history, standings, podiums, and pauseable auto-refresh.
- **Operator confidence tools**: readiness checks, an event-day preflight,
  explicit deletion consequences, recovery guidance, and supported correction
  workflows.
- **Security boundaries by design**: operator sessions, mutation authorization,
  rate limiting, protected administration, HTTPS, and public read/create rules.
- **Reproducible delivery** with PostgreSQL, Alembic, Caddy, Docker Compose,
  pinned dependencies, strict typing, branch coverage, and Chromium E2E tests.
- **No frontend build step**: browser-native JavaScript and CSS served by
  FastAPI.

Fla Chess is therefore both a focused tournament room and a mature learning
system: it protects the live operator path while preserving enough evidence to
make every later event better.

## What Fla Chess is—and is not

Fla Chess is a good fit when you want:

- a self-hosted tournament workspace instead of a multi-tenant SaaS account;
- one operator to run a small or medium in-person event without juggling
  spreadsheets, display software, and promotion files;
- Swiss, round-robin, knockout, and manual pairings in the same lifecycle;
- players to register and upload avatars from their own phones;
- a public room display with live pairings, results, standings, history, and
  a final ceremony;
- promotion material generated from the draft tournament itself;
- explicit correction, recovery, and event-day guidance.

Fla Chess is not intended to replace specialist federation or arbiter
software when the event requires:

- FIDE endorsement or certified FIDE pairing engines;
- official rating-list imports, rating submissions, norms, or federation TRF
  workflows;
- large team tournaments, Olympiad board-order rules, or league management;
- online/hybrid gameplay, player payments, ticketing, email/SMS campaigns, or
  automated tournament marketplaces;
- cloud multi-organization tenancy, per-user operator accounts, or managed
  hosting;
- full offline multi-device synchronization with conflict resolution.

This boundary is deliberate. Fla Chess focuses on a coherent local event
experience rather than reproducing every feature of federation pairing systems
or commercial tournament platforms.

## Start the board

The shortest local path uses Docker with Compose. The default stack publishes
ports 80 and 443 for HTTPS and port 5432 for PostgreSQL.

From the repository root, copy the example configuration **only if you do not
already have a `.env`**, then start the stack:

```powershell
Copy-Item .env.example .env
docker compose up --build
```

In another terminal, apply the database migrations:

```powershell
docker compose exec app alembic upgrade head
```

Open [https://localhost](https://localhost). Caddy redirects HTTP to HTTPS
and uses a locally managed certificate; your browser may require a one-time
trust decision. To check that the database and migrations are ready, open
[the readiness endpoint](https://localhost/api/ready).

### Start production with automatic recovery

The base Compose file is development-oriented and does not restart containers
after a host reboot. On a production Docker host, enable Docker at boot and
layer the production lifecycle override onto the base file:

```bash
sudo systemctl enable --now docker
docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d --build
docker compose -f docker-compose.yml -f docker-compose.prod.yml exec app alembic upgrade head
```

The production override keeps `app`, `caddy`, and `postgres` running with
`restart: unless-stopped`, so Docker restores running containers after a reboot.
Use the same file list for later production commands.

### Sign in and run your first event

1. Open **System** and sign in with the `OPERATOR_PASSWORD` configured in
   `.env`. The example password is `development-only-change-me`; it is public
   and suitable only for local development.
2. Create player records and a draft tournament. Register at least two players,
   add a phase and section, and assign the players to that section.
3. Activate the tournament and section, preview and confirm pairings, and record
   results. Finish the section and tournament to preserve the final standings.
4. Open **Player display** for a read-only board that can be shared in the room.

Visitors start as **PUBLIC**: they can read data and create player records
without signing in. Tournament setup, results, other API mutations, and SQLAdmin
require the shared **OPERATOR** session. There are no individual operator
accounts.

> **Before a shared or public deployment:** replace the example database
> credentials and operator password, and set an independent, high-entropy
> `OPERATOR_SESSION_SECRET` of at least 32 characters. Keep
> `OPERATOR_SESSION_SECURE_COOKIE=true` behind HTTPS. Configure
> `CADDY_SITE_ADDRESS` for your public DNS name and review the
> [deployment security guidance](docs/GETTING_STARTED.md#public-deployment-security).
> Changing the password alone does not revoke existing sessions; rotate the
> session secret too when revocation is needed.

For host-based development, database tools, migrations, API behavior, and
operator workflows, follow the
**[getting-started guide](docs/GETTING_STARTED.md)**.

## Run the CI workflow locally

From a development environment with Docker available, run the same frontend,
unit, migration, readiness, and Chromium E2E stages used by GitHub Actions:

```powershell
.\venv\Scripts\python.exe .\tools\run_ci.py
```

The runner uses fail-fast order and always cleans up its isolated E2E stack:

| Stage | What it checks |
| --- | --- |
| `frontend` | Pinned Biome lint and syntax over `app/static` |
| `unit` | Mypy, unit boundaries, branch coverage, Ruff, Black, dependencies |
| `e2e` | Clean PostgreSQL, migrations, drift, readiness, Caddy HTTPS, Chromium |

The command without a stage runs all three. The workflow definition delegates
the same stages to [`tools/run_ci.py`](tools/run_ci.py); GitHub Actions calls
the runner from [`.github/workflows/tests.yml`](.github/workflows/tests.yml).
See [Getting started](docs/GETTING_STARTED.md#tests) for focused development
commands that deliberately do not replace these completion gates.

## Choose your next document

| I want to… | Start here |
| --- | --- |
| Install and run Fla Chess | [Getting started](docs/GETTING_STARTED.md) |
| Diagnose startup, database, or sign-in problems | [Troubleshooting](docs/TROUBLESHOOTING.md) |
| Understand the project shape | [Design](docs/DESIGN.md) |
| Work with tournaments and persisted data | [Data model](docs/DATA.md) |
| Trace pairing automation | [Automation](docs/AUTOMATION.md) |
| Understand ranking rules | [Tie-breaks](docs/TIE_BREAKS.md) |
| Run browser-level application tests | [End-to-end testing](docs/E2E_TESTING.md) |
| Recover from entry or pairing mistakes | [Operator recovery](docs/OPERATOR_RECOVERY.md) |
| Reuse server-side CRUD patterns | [CRUD helpers](docs/CRUD_HELPERS.md) |
| Study how AgentOps Bootstrap shaped this project | [Case study](docs/AGENTOPS_BOOTSTRAP_CASE_STUDY.md) |
| Follow repository task history | [Workflow](docs/workflow/README.md) |
| Review completed tournament feedback cycles | [Feedback archive](docs/workflow/archive/README.md) |

## Built with

**Caddy** · **FastAPI** · **PostgreSQL** · **SQLAlchemy** · **Alembic** ·
**browser-native JavaScript**
