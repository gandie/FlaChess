# T95 Improve Test Coverage Hotspots

## Metadata
- Owner: unassigned
- Created: 2026-12-02
- Updated: 2026-12-02

## Why Needed
The latest audit showed that strong aggregate coverage concealed materially
weaker coverage in standings persistence, recovery, admin, and route modules.
The suite needs focused behavioral coverage in those areas so the aggregate
percentage better represents the risk surface. The same audit also showed that
an unused human scorecard in every completed task had become stale ceremony.

## Objective
Measure the current per-module branch coverage, add focused tests for the
highest-value uncovered behaviors in the audit's suggested areas, and raise
the documented coverage assessment without weakening quality gates.

## Scope
- Analyze the full unit-suite coverage report.
- Add focused regression tests for standings persistence and recovery, admin,
  and route behaviors with meaningful coverage gaps.
- Fix defects exposed by the new tests only when required to satisfy the
  documented behavior.
- Update the case study and bookkeeping artifacts with verified results.
- Remove universal operator-evaluation YAML from the completion workflow while
  preserving event-driven human feedback.

## Non-Goals
- Increasing coverage through tests that only execute lines without
  meaningful assertions.
- Refactoring unrelated production modules.
- Lowering or bypassing existing quality thresholds.

## Target Files
- `tests/test_section_tiebreak_routes.py`
- `tests/test_tournament_round_routes.py`
- `tests/test_standing_persistence.py`
- `tests/test_round_participant_coverage.py`
- `tests/test_section_admin_coverage.py`
- `docs/AGENTOPS_BOOTSTRAP_CASE_STUDY.md`
- `.github/skills/bookkeeping/SKILL.md`
- `docs/workflow/README.md`
- `tests/boundary_checks/`
- `docs/workflow/done/T95_improve_coverage_hotspots.md`
- `docs/workflow/changelog/2026-12`

## Verification
- `.\venv\Scripts\python.exe -m coverage run -m unittest discover .\tests\`
  passed all 279 tests.
- `.\venv\Scripts\python.exe -m coverage report` passed at 93.58%.
- `.\venv\Scripts\python.exe -m pytest tests\e2e --browser chromium` passed all
  15 scenarios.

## Rollback
Revert the focused test additions and any tightly coupled defect fixes, then
restore the prior case-study, scorecard workflow, and boundary enforcement.

## Completion Artifact
Branch-aware coverage rose from 88.76% at task start to 93.58%. Standings
persistence reached 98.59%, round-participant routes 100%, tie-break routes
98.33%, round admin views 98.63%, and section admin views 98.53%. The updated
case-study update, 279-test unit result, 15-scenario E2E result, and changelog
entry demonstrate the improvement. Completed tasks no longer require
`agent_evaluation` YAML; historical blocks remain as prior audit records.
