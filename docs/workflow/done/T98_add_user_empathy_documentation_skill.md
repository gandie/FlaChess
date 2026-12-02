# T98 Add User Empathy Documentation Skill

## Metadata
- Owner: unassigned
- Created: 2026-12-02
- Updated: 2026-12-02

## Why Needed
Documentation written from a builder's perspective can be technically correct
while reducing confidence for users who do not know the system's internal
model. User-facing recovery guidance needs a reusable empathy protocol that
starts from the reader's visible screen, emotional state, and practical goal.

## Objective
Create a project skill that makes user-facing guides calm, visually guided,
and task-oriented while separating user controls from builder tools.

## Scope
- Capture the unfamiliar-user persona and mirror-neuron review method.
- Define tone, story, screenshot, safety, and escalation rules.
- Define a repeatable review checklist for user confidence.
- Register the skill in repository guidance where skills are discovered or
  selected.

## Non-Goals
- Rewriting the operator recovery guide in this task.
- Changing application behavior.
- Replacing technical, maintainer, or deployment documentation.

## Target Files
- `.github/skills/user-empathy-docs/SKILL.md`
- `.github/agents/friday.agent.md`
- `docs/workflow/changelog/2026-12`

## Verification
- `.\venv\Scripts\python.exe .\tools\run_ci.py frontend` passed Biome.
- `.\venv\Scripts\python.exe .\tools\run_ci.py unit` passed 286 tests at
  93.58% coverage.
- `.\venv\Scripts\python.exe .\tools\run_ci.py e2e` passed all 15 scenarios.

## Rollback
Remove the user-empathy skill, its routing rule, and the task record.

## Completion Artifact
The user-empathy skill is ready for human review before it is applied to
the recovery guide. It defines the persona shift, confidence ladder, advanced-
interface recovery role, domain-language and glossary practice, screenshot
policy, tone, and mirror-neuron checklist, and all
repository CI stages pass.
