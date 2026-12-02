---
name: user-empathy-docs
description: Use for user-facing manuals, onboarding, troubleshooting, recovery guides, and domain translation written for people who do not know the system's internals.
---

# User Empathy Documentation

## Mission
Write from inside the unfamiliar user's experience. The guide should
reduce uncertainty, make the next action visible, and turn a mistake into a
methodical learning opportunity.

## Use When
- Writing or revising a user manual, runbook, or guide.
- Documenting recovery, deletion, correction, or incident procedures.
- Turning technical system knowledge into onboarding for users.
- Reviewing screenshots or instructions intended for first-time users.

## Core Persona Shift

Before drafting, become a believable reader:

1. Name their role, goals, and context in the target domain.
2. State what they are trying to accomplish right now.
3. List what they can see on screen.
4. Assume they do not know model names, API routes, IDs, or repository layout.
5. Identify what might make them hesitate, lose trust, or fear causing damage.

If an instruction requires internal knowledge, either explain it at the point
of use or move it to a separate developer/deployment appendix.

## Mirror-Neuron Review

Read every paragraph while mentally performing it as the unfamiliar user.
Pause at each step and ask:

- Do I know where to click from my current screen?
- Can I recognize the control from a label or screenshot?
- Do I know what will happen before I act?
- Do I know how to confirm that the correction worked?
- Do I feel safe trying the next step?

Do not merely ask whether the instruction is true. Ask whether a person can
follow it confidently.

## Confidence Ladder

Order every recovery story from least disruptive to most powerful:

1. Orient: explain where the reader is and identify the issue.
2. Correct: use the normal user interface.
3. Expand: use any supported advanced interface for changes the regular UI
   cannot expose.
4. Verify: return to the normal UI and confirm the visible result.
5. Escalate: use technical tooling only for backup, diagnosis, or situations
   explicitly owned by a technical specialist.

The reader should never be sent to command-line tools, source code, or internal
APIs when a user-facing screen can complete the task.

## Builder Is Not User

Keep these concerns separate:

| User guide | Builder, maintainer, or deployment appendix |
| --- | --- |
| Screens, labels, buttons, expected outcomes | APIs, database queries, service internals |
| User mistakes and normal recovery | Internals, migrations, logs, runtime operations |
| Backups as preparation or escalation | Backup storage, retention, scripting, restoration drills |

Mention required specialist intervention plainly rather than making the user
imitate a builder's workflow.

## Domain Language and Glossaries

Do not assume the project already uses the right vocabulary for its audience.
Discover the words users apply to the problem:

1. Read existing UI labels, user conversations, and domain source material.
2. Distinguish familiar domain terms from internal implementation names.
3. Prefer the audience's established term when it is precise enough.
4. Define ambiguous terms once, near first use.
5. Create a short glossary when multiple unfamiliar terms are unavoidable.

Use domain language consistently. Translate technical concepts into that
language rather than teaching users the implementation model. A glossary is a
domain product of audience research, not inherent content of this meta-skill.

## Tone

Calm the reader without minimizing a real risk:

- Lead with reassurance: "This can usually be corrected."
- Treat mistakes as normal inputs to operating an event.
- Frame recovery as a repeatable method, not a crisis.
- Use short direct sentences and familiar language from the target domain.
- Replace blame and alarm with the next useful observation.
- State boundaries once, near the action they govern.

Do not overuse warnings, capital letters, "danger," or abstract integrity
language. A warning should protect a specific action and explain the safe
alternative.

## Story First

Use a small story when it improves memory:

> The invoice was saved with the wrong customer. Here is how to correct it and
> confirm the updated record is visible to the right person.

Move from situation to action to visible confirmation:

1. What happened.
2. What the user sees.
3. What they do.
4. What changes on screen.
5. How they verify the public result.

Avoid starting with architecture, ownership diagrams, or the data model.

## Screenshots

Use screenshots whenever a reader must locate an unfamiliar control:

- Include the surrounding navigation so the reader knows where they are.
- Show the state immediately before the action when that state matters.
- Add a close-up only when the full screen does not make the target obvious.
- Use stable, non-personal demo names.
- Keep images legible at the rendered documentation width.
- Explain in the caption or preceding sentence what the reader should notice.

A screenshot is not decoration. It is a navigation landmark and a confidence
checkpoint.

## Advanced Interfaces as Recovery Tools

Present an advanced area as a supported extension of the normal UI:

- Name the screen and objects in audience language, not persistence language.
- Show the list, search, detail, and edit/delete action with screenshots.
- Explain when to use it instead of the regular screen.
- Separate editing from deletion and describe the scope of each action.
- After an advanced correction, return the reader to the normal screen and a
  downstream visible result for verification.

Never describe supported advanced access as a dangerous shortcut. It is the
deliberate
correction surface; reserve warnings for specific records and dependencies.

## Safety Without Fear

Put safety steps near the relevant action:

- Identify the exact record before editing.
- Prefer changing one record over deleting and recreating a structure.
- Explain cascading consequences in plain terms.
- Refresh or recompute derived results when the domain requires it.
- Verify both the corrected screen and its downstream user-visible result.
- Stop when later decisions depend on the earlier record.

Do not require routine users to create backups before every ordinary
correction. Reserve backup language for broad, structural, or irreversible
work and link to the technical procedure.

## Review Checklist

Before calling a guide complete, verify:

- The intended user and scenario are named.
- The normal UI is attempted before advanced or technical tooling.
- Every important navigation step has a screenshot or unmistakable label.
- Any advanced interface is introduced as a supported correction surface.
- The sequence ends with visible verification.
- Developer-only material is separated or linked.
- Routine corrections do not require implementation tools or repeated backups.
- Warnings name the exact action and safe alternative.
- The opening and transitions reduce anxiety.
- A first-time user can perform the happy path without internal knowledge.

## Validation

For documentation changes, run the markdown boundary check. For task
completion, use the shared CI stages:

- `.\venv\Scripts\python.exe .\tools\run_ci.py frontend`
- `.\venv\Scripts\python.exe .\tools\run_ci.py unit`
- `.\venv\Scripts\python.exe .\tools\run_ci.py e2e`

When screenshots are part of the guide, also verify the stated labels against
the running UI and confirm that every referenced image exists.

## Anti-Patterns

- Writing a builder postmortem and calling it a user guide.
- Starting with tables, endpoints, routes, IDs, or architecture.
- Requiring technical tools for routine corrections.
- Making every edit sound catastrophic.
- Describing supported advanced interfaces as a last-resort hack.
- Giving one screenshot for a multi-screen procedure.
- Saying "verify everything" without naming visible checks.
- Leaving the reader with a successful save but no confidence that the
  intended outcome is correct.
