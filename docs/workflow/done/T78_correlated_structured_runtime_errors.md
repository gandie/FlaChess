---
agent_evaluation:
  version: 1
  evaluator: human_operator
  evaluated_at: 2026-11-30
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
# T78 Add Correlated Structured Runtime Errors

## Metadata
- Owner: unassigned
- Created: 2026-11-30
- Updated: 2026-11-30

## Why Needed
Runtime failures currently lack a request identifier that can correlate a client
response with a server-side log. Unexpected exception responses also need
consistent protection against exposing secret values or traceback details.

## Objective
Add a server-generated request ID to every HTTP response and correlate sanitized,
structured server logs with unexpected failures while preserving existing
FastAPI and Starlette public error responses.

## Scope
- Add request ID middleware for successful, expected-error, and unexpected-error
  responses.
- Log unexpected failures once with correlation and route-level metadata only.
- Keep expected 4xx responses quiet and unchanged.
- Add focused tests for correlation, sanitization, and response contract parity.
- Close Q-10 in the quality audit.

## Non-Goals
- External observability or tracing infrastructure.
- Sensitive request-body, header, or query capture.
- Authentication or authorization changes.

## Target Files
- `app/main.py`
- `app/runtime_errors.py`
- `tests/test_runtime_errors.py`
- `docs/QUALITY.md`
- `docs/workflow/changelog/2026-11`

## Verification
- .\venv\Scripts\python.exe -m unittest discover -s tests -p "test_runtime_errors.py"
  - Passed: 2 focused correlation, response-contract, and sanitization tests.
- .\venv\Scripts\python.exe -m coverage run -m unittest discover .\tests\
  - Passed: 216 tests, including Ruff, mypy, Black, dependency, coverage, and
    refactor boundaries.
- .\venv\Scripts\python.exe -m coverage report
  - Passed: 88.22% branch-aware application coverage; 87.00% floor enforced.
- .\venv\Scripts\python.exe -m pytest tests\e2e --browser chromium
  - Passed: 12 Chromium scenarios against the rebuilt, migrated Compose stack.
- .\venv\Scripts\python.exe -m unittest discover -s tests -p "test_markdown_boundaries.py"
  - Passed: 1 documentation boundary test.
- .\venv\Scripts\python.exe -m unittest discover -s tests -p "test_done_task_evaluation_boundaries.py"
  - Passed: 1 done-task evaluation boundary test.

## Rollback
Remove the runtime error middleware, its wiring and focused tests, and restore
the Q-10 quality item to pending.

## Completion Artifact
Every response carries a server-generated `X-Request-ID` header; expected 4xx
responses retain their original body and do not produce unexpected-error logs;
and unexpected failures produce a generic 500 response correlated with a
structured sanitized server log.

## Completion Notes
The middleware owns request ID generation and overwrites client-provided or
route-provided values with a UUID4 hex value. Expected responses remain on
FastAPI's existing path. Unexpected failures preserve Starlette's plain-text
`Internal Server Error` response and log one event with route-template metadata
and the exception class, without request bodies, headers, exception messages,
or traceback data. A live rebuilt Compose request returned HTTP 200 with a valid
`X-Request-ID`.
