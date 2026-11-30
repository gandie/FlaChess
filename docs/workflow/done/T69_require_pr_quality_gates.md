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

# T69 Require Pull Request Quality Gates

## Metadata
- Owner: unassigned
- Created: 2026-11-30
- Updated: 2026-11-30

## Why Needed
The existing unit and Chromium E2E workflow runs only when started manually, so
pull requests can reach the protected branch without exercising the repository's
established quality gates.

## Objective
Run the full unit and E2E workflow automatically for pull requests and pushes to
the protected `main` branch while preserving manual execution and documenting
the required check names.

## Scope
- Add `pull_request` and `push` triggers for `main`.
- Preserve `workflow_dispatch`.
- Document job/check names and branch-protection configuration.

## Non-Goals
- Change test implementation or application behavior.
- Add release or deployment automation.
- Modify GitHub branch-protection settings outside repository files.

## Target Files
- `.github/workflows/tests.yml`
- `docs/E2E_TESTING.md`
- `docs/QUALITY.md`
- Workflow records

## Verification
- GitHub Actions YAML syntax validation
  - Passed: triggers and both required job names were parsed and asserted.
- .\venv\Scripts\python.exe -m unittest discover .\tests\
  - Passed: 195 tests.
- .\venv\Scripts\python.exe -m pytest tests\e2e --browser chromium
  - Passed: all 8 Chromium scenarios.
- .\venv\Scripts\python.exe -m unittest discover -s tests -p "test_markdown_boundaries.py"
  - Passed: 1 test.
- git diff --check
  - Passed.

## Rollback
Restore the manual-only workflow trigger and revert the related testing and
quality-audit documentation updates.

## Completion Artifact
The `Tests` workflow automatically runs both named jobs for pull requests and
`main` pushes, can still be dispatched manually, and the documentation identifies
the checks an operator must require in branch protection. Workflow structure,
195 unit tests, and all 8 Chromium E2E scenarios passed.
