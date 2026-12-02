# Troubleshooting

This guide covers the default Docker Compose setup. Run commands from the
repository root; see [Getting started](GETTING_STARTED.md) for host-run setup
and deployment details. Preserve your database and review backups before
making changes. Do not remove Compose volumes to diagnose a problem.

## Start with service status

```powershell
docker compose ps
docker compose logs --tail=100 app postgres caddy
```

If Docker cannot connect to its daemon, start Docker Desktop (or your Docker
Engine) and retry. If a service has exited or is unhealthy, inspect its logs
for the first error. Logs may contain sensitive information: remove passwords,
database URLs, and personal data before sharing them.

Compose publishes ports 80 and 443 for Caddy and 5432 for PostgreSQL. If a
port is already in use, identify the owning service before changing anything.
On Windows, inspect listeners with:

```powershell
Get-NetTCPConnection -State Listen -LocalPort 80,443,5432 | Select-Object LocalAddress,LocalPort,OwningProcess
```

Use the reported process ID to investigate the conflict; do not stop another
service unless its owner agrees. Start the stack with the commands in
[Getting started](GETTING_STARTED.md#run-with-docker) after resolving it.

## The browser warns about HTTPS

The default `https://localhost` uses Caddy's local certificate, not a public
certificate. A browser that does not trust this Caddy instance's local root
may warn even when the application is running. Confirm the address and
certificate belong to your local instance, then follow your browser and
operating system's instructions to trust the local root if appropriate.
Do not ignore certificate warnings for an unfamiliar host.

For a public hostname, `CADDY_SITE_ADDRESS` must match the DNS name; DNS,
external access to ports 80 and 443, and Caddy's certificate issuance must work.
Check the Caddy logs and the
[public deployment guidance](GETTING_STARTED.md#public-deployment-security).

## The app is running but database features fail

Open [liveness](https://localhost/api/health) and
[readiness](https://localhost/api/ready). Liveness only proves the process
responds; readiness checks PostgreSQL and the Alembic migration heads.
A readiness response with `status: not_ready` and HTTP 503 distinguishes:

- `database: unconfigured`: `DATABASE_URL` is missing.
- `database: unavailable`: check PostgreSQL's service status and logs,
  connectivity, database name, user, and credentials.
- `database: ok` with `migrations: unavailable` or `outdated`: the database
  is reachable but its migration table is missing or not at the expected heads.

For the Compose stack, check and apply migrations using:

```powershell
docker compose exec app alembic current --check-heads
docker compose exec app alembic upgrade head
docker compose run --rm --no-deps readiness
```

An uninitialized or outdated database can make the first command fail. Review
the migration and backup requirements before upgrading an existing deployment;
then recheck readiness. See [database migrations](GETTING_STARTED.md#database-migrations)
and [PostgreSQL dumps](GETTING_STARTED.md#postgresql-dumps).

Inside Compose, `DATABASE_URL` uses the `postgres` hostname; host-run commands
use `127.0.0.1`. Keep its database, user, and password consistent with the
database, and URL-encode password characters reserved in a URL.

### Database credentials changed but connections still fail

`POSTGRES_USER`, `POSTGRES_PASSWORD`, and `POSTGRES_DB` initialize an **empty**
PostgreSQL data directory. Changing them in `.env` does not change a database
already stored in the Compose volume. Update existing database credentials
through an appropriate PostgreSQL administration procedure, coordinate the
matching `DATABASE_URL`, and recreate the affected Compose services so the
new environment is applied. Back up first; do not delete the volume as a
shortcut. See the [PostgreSQL image documentation](https://hub.docker.com/_/postgres).

## Operator sign-in fails or returns to PUBLIC

- On **System**, use the configured `OPERATOR_PASSWORD`, not the session secret.
  The value in `.env.example` is only a local development example.
- If the app fails at startup, check that `OPERATOR_PASSWORD` is nonempty,
  `OPERATOR_SESSION_SECRET` has at least 32 characters, and
  `OPERATOR_SESSION_SECURE_COOKIE` is `true` or `false`.
- Compose reads the project `.env`, but variables already set in the shell
  take precedence. After changing Compose environment values, rerun
  `docker compose up --build` so affected containers are recreated; a simple
  container restart does not apply changed Compose environment values.
- For the Compose stack, use `https://localhost` and
  `OPERATOR_SESSION_SECURE_COOKIE=true`. A Secure cookie cannot be used over
  ordinary HTTP. Set the flag to `false` only for explicit host-run HTTP
  development, as described in [Run on the host](GETTING_STARTED.md#run-on-the-host).
- Check that the browser accepts cookies for the site, then sign in again.
  Sessions expire after 14 days; rotating the session secret also invalidates
  them. Protected API mutations return 401 without an operator session.

Changing the password alone does not revoke existing sessions. See
[operator sessions](GETTING_STARTED.md#operator-session-foundation) and
[credential rotation](GETTING_STARTED.md#public-deployment-security).

## Still stuck?

Record which step failed, the service status, the readiness response, and the
relevant redacted log lines. Include the command and its error, but never share
`.env`, passwords, session secrets, database URLs with credentials, or
unreviewed database dumps.
