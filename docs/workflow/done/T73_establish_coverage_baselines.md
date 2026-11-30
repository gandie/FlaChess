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

# T73 Establish Coverage Baselines

## Metadata
- Owner: unassigned
- Created: 2026-11-30
- Updated: 2026-11-30

## Why Needed
The full unit suite proves current behavior but does not expose untested Python
branches or meaningful coverage regressions as the application changes. Agents
must also be instructed to execute the configured gates rather than merely
assuming repository configuration will run them.

## Objective
Measure branch-aware application coverage for the unit suite and enforce a
documented baseline through local, container, and CI quality gates.

## Scope
- Add an exactly pinned coverage dependency and repository configuration.
- Collect branch coverage for application Python code during unit discovery.
- Document the measured baseline and checked threshold.
- Enforce the coverage gate in unit boundaries, Docker, and CI.
- Make coverage-enabled test commands explicit in agent and workflow guidance.

## Non-Goals
- Chase 100% coverage.
- Count frontend E2E scenarios as Python unit coverage.
- Add coverage exclusions for application behavior.

## Target Files
- `pyproject.toml`
- `.gitignore`
- `.dockerignore`
- `Dockerfile`
- `.github/workflows/tests.yml`
- `tests/test_refactor_boundaries.py`
- `docs/GETTING_STARTED.md`
- `docs/QUALITY.md`
- Workflow records
- `AGENTS.md`
- `.github/agents/`
- `.github/skills/`

## Verification
- .\venv\Scripts\python.exe -m coverage run -m unittest discover .\tests\
  - Passed: 202 tests.
- .\venv\Scripts\python.exe -m coverage report
  - Passed: 87.97% branch-aware application coverage; 87.00% floor enforced.
- .\venv\Scripts\python.exe -m pip check
  - Passed: no broken requirements found.
- Docker unit image coverage gate
  - Passed: 202 tests and 87.97% branch-aware application coverage.
- Agent instruction boundary
  - Passed: canonical host and container instructions require explicit coverage
    and E2E commands.
- .\venv\Scripts\python.exe -m pytest tests\e2e --browser chromium
  - Passed: 8 migrated Chromium scenarios.

## Rollback
Remove the coverage dependency, configuration, boundary invocation, CI and
container wiring, generated-file ignore rules, and coverage documentation.

## Completion Artifact
Branch-aware application coverage is measured and reported locally and in the
Docker unit gate; the documented threshold blocks regressions; full unit and
Chromium E2E suites pass. The measured baseline is 87.97% across 2,722
statements and 570 branches, and the checked floor is 87.00%.
