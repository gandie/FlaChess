---
agent_evaluation:
  version: 1
  evaluator: human_operator
  evaluated_at: YYYY-MM-DD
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

# T93 Add Troubleshooting Guide

## Metadata
- Owner: unassigned
- Created: 2026-12-02
- Updated: 2026-12-02

## Why Needed
New operators need actionable diagnostics for common local setup, readiness,
and authentication problems without expanding the full getting-started guide.
The README overview and ceremony images also predate recent interface changes.

## Objective
Provide a discoverable troubleshooting guide grounded in current application
and deployment behavior, and refresh the older README screenshots.

## Scope
- Document common setup, database readiness, and operator access failures.
- Link the guide from the README and getting-started guide.
- Replace older overview and ceremony screenshots using disposable example data.

## Non-Goals
- Change application behavior, deployment settings, or existing database data.
- Introduce destructive recovery instructions or deployment policies.

## Target Files
- docs/TROUBLESHOOTING.md
- docs/GETTING_STARTED.md
- README.md
- app/static/sc_main_screen.png
- app/static/sc_tournament_ending.png
- docs/workflow/changelog/2026-12
- docs/workflow/done/T93_add_troubleshooting_guide.md

## Verification
- `.\venv\Scripts\python.exe -m unittest discover -s tests -p "test_markdown_boundaries.py"`
  passed.
- `.\venv\Scripts\python.exe -m coverage run -m unittest discover .\tests\`
  passed all 242 tests.
- `.\venv\Scripts\python.exe -m coverage report` passed at 88.57%.
- `.\venv\Scripts\python.exe -m pytest tests\e2e --browser chromium` passed all
  15 scenarios against the migrated, healthy Compose stack.
- The documented Windows listener, migration-head, and readiness commands
  succeeded. Failure paths were checked against current code and configuration
  rather than deliberately disrupting the shared environment.
- A disposable browser scenario captured both screenshots and cleaned up its
  example records. The overview's summary response was filtered to that event
  to avoid exposing existing data.

## Rollback
Revert this task's guide, links, screenshots, and workflow records.

## Completion Artifact
A linked troubleshooting guide covers service status, HTTPS, ports, database
readiness and persistent credentials, and operator sign-in. The README
overview and ceremony images show the current application. Production
certificate and database recovery decisions remain operator responsibilities.
