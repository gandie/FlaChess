---
agent_evaluation:
  version: 1
  evaluator: human_operator
  evaluated_at: 2026-12-01
  verdict: accepted
  would_delegate_similar_again: true

  score_scale:
    min: 1
    max: 5
    meaning:
      1: poor
      3: acceptable
      5: excellent

  outcome:
    correctness:
    scope_discipline:
    validation_trust:

  collaboration:
    ambiguity_handling:
    operator_load:
    trust_delta:

  notes: >
    HUMAN NOTES
---
# T90 Add Caddy HTTPS

## Metadata
- Owner: unassigned
- Created: 2026-12-01
- Updated: 2026-12-01

## Why Needed
The Compose stack currently publishes the FastAPI application directly over
plain HTTP. Public deployments therefore lack the HTTPS termination required
for secure operator sessions and rely on undocumented external infrastructure.

## Objective
Add a minimal Caddy reverse proxy that provides automatic local or public HTTPS
with one Compose deployment.

## Scope
- Add a pinned Caddy service, persistent certificate storage, and Caddyfile.
- Keep FastAPI reachable only through the Compose network.
- Make the HTTPS site address environment-configurable.
- Update local and public deployment documentation and environment defaults.
- Add focused deployment contract coverage.
- Route the CI E2E suite through Caddy HTTPS instead of the internal app port.

## Non-Goals
- Adding plugins or custom Caddy builds.
- Replacing PostgreSQL or changing application routing.
- Defining backups, monitoring, firewall automation, or DNS provisioning.

## Target Files
- `Caddyfile`
- `Dockerfile`
- `docker-compose.yml`
- `docker-compose.ci.yml`
- `.github/workflows/tests.yml`
- `.env.example`
- `README.md`
- `docs/GETTING_STARTED.md`
- `docs/E2E_TESTING.md`
- `tests/test_auth.py`
- `tests/test_deployment.py`
- `tests/e2e/conftest.py`

## Verification
- `docker compose config` passed.
- Caddy 2.11.9 validated the Caddyfile and enabled automatic HTTP-to-HTTPS
  redirects.
- CI Compose validation passed; Caddy became healthy with the local
  `caddy.internal` certificate and no public ACME request.
- Live `http://localhost/api/health` returned a permanent HTTPS redirect.
- Live `https://localhost/api/health` and `/api/ready` returned healthy results.
- `.\venv\Scripts\python.exe -m coverage run -m unittest discover .\tests\`
  passed all 242 tests.
- `.\venv\Scripts\python.exe -m coverage report` passed at 88.57% coverage.
- `docker build --target unit-tests -t fla-chess:unit-tests .` passed, followed
  by the exact `docker run --rm fla-chess:unit-tests` CI command.
- `.\venv\Scripts\python.exe -m pytest tests\e2e --browser chromium` passed all
  15 scenarios through the HTTPS Caddy endpoint.
- The CI-equivalent `e2e` Compose service passed all 15 scenarios through
  `https://caddy.internal` with secure cookies enabled.

## Rollback
Remove the Caddy service and configuration, restore the application port
mapping, and return operator-cookie and documentation defaults to explicit
local HTTP.

## Completion Artifact
Docker Compose serves Fla Chess through Caddy on HTTP/HTTPS ports, localhost
uses a Caddy-managed local certificate, a public hostname can be selected by
environment configuration for automatic ACME, and the stack and documentation
are covered by deployment tests.

FastAPI is now internal-only in Compose. Caddy persists its certificate and
configuration state, redirects HTTP to HTTPS, and selects local or public
certificate issuance from `CADDY_SITE_ADDRESS` alone. CI starts Caddy, waits for
its HTTPS healthcheck, and sends browser and API tests through that service
instead of bypassing TLS to FastAPI.
