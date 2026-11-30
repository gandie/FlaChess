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

# T66 Require E2E Completion Gate

## Metadata
- Owner: unassigned
- Created: 2026-11-30
- Updated: 2026-11-30

## Why Needed
Fla Chess completion rules currently require the Python unit suite but do not
consistently require the browser suite. This allows agent, skill, and workflow
playbooks to describe a task as complete without proving the operator journeys
still work end to end.

## Objective
Make passing E2E tests a mandatory, repository-wide task completion gate
alongside the full unit suite, with consistent agent, skill, and playbook
guidance.

## Scope
- Update the agent completion contract and repository agent rules.
- Update task-management and domain skills to honor the shared completion gate.
- Update workflow and testing playbooks, templates, and examples.

## Non-Goals
- Change application behavior or browser scenarios.
- Enable automatic pull request triggers.
- Alter the E2E test infrastructure.

## Target Files
- `AGENTS.md`
- `.github/agents/friday.agent.md`
- `.github/skills/*/SKILL.md`
- `docs/workflow/README.md`
- `docs/E2E_TESTING.md`
- `docs/GETTING_STARTED.md`
- Workflow records

## Verification
- `.\venv\Scripts\python.exe -m unittest discover .\tests\`
  - Passed: 194 tests.
- `.\venv\Scripts\python.exe -m pytest tests\e2e --browser chromium`
  - Passed: all 8 Chromium scenarios.
- `.\venv\Scripts\python.exe -m unittest discover -s tests -p
  "test_markdown_boundaries.py"`
  - Passed: 1 test.
- `.\venv\Scripts\python.exe -m unittest discover -s tests -p
  "test_done_task_evaluation_boundaries.py"`
  - Passed: 1 test.
- `git diff --check`
  - Passed.

## Rollback
Revert the agent, skill, playbook, changelog, and task-record edits without
changing application or test code.

## Completion Artifact
Every agent, skill, and workflow playbook points to the same mandatory unit and
E2E completion gates. The full unit suite passed with 194 tests, the full E2E
gate passed with 8 Chromium scenarios, and documentation boundaries passed
before the task record was moved to `done/`.
