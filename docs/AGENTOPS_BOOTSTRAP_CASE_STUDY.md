# Fla Chess: an AgentOps Bootstrap Case Study

## Abstract

Fla Chess is a later, application-scale case study of the
[AgentOps Bootstrap](https://github.com/gandie/LLLars/blob/main/docs/agentops_bootstrap/index.md).
It was not seeded primarily with application code. Its first commit installed
a repository-native control plane for human-agent collaboration: governance,
an implementation agent, domain skills, task discipline, and executable
boundaries.

The product then developed through a domain-first sequence: infrastructure,
data model, operator workflow, automation, usability, quality gates, and
deployment. By deployment, the repository contained a functional tournament
application, 90 completed workflow tasks, a cleanly separated domain, broad
automated evidence, and an explicitly documented operating method.
The case study concludes that Fla Chess is not a generic drop-in application
template. It is a production-proven reference implementation and a practical
demonstration of the AgentOps Bootstrap method.

## Reading the Original Method

The primary source is the complete
[AgentOps Bootstrap paper](https://github.com/gandie/LLLars/blob/main/docs/agentops_bootstrap/index.md).
LLLars itself is an earlier instance: it developed an agentic runtime with the
same governance, workflow, skill, and evaluation discipline before formalizing
the paper. The
[quiet-canon repository](https://github.com/gandie/quiet-canon) preserves
earlier origins in its baseline contracts, incident-derived meta-skills, agent
layering, eval templates, and boundary-check practices.
Chapters most relevant to this case study define the
[design principles](https://github.com/gandie/LLLars/blob/main/docs/agentops_bootstrap/04-design-principles.md),
[reference architecture](https://github.com/gandie/LLLars/blob/main/docs/agentops_bootstrap/05-reference-architecture.md),
[bootstrap sequence](https://github.com/gandie/LLLars/blob/main/docs/agentops_bootstrap/06-bootstrap-sequence.md),
[evaluation metrics](https://github.com/gandie/LLLars/blob/main/docs/agentops_bootstrap/10-evaluation-metrics.md),
and [Pony Farm transfer pattern](https://github.com/gandie/LLLars/blob/main/docs/agentops_bootstrap/13-pony-farm.md).

## 1. Case-Study Question
The case study asks whether a deliberate AgentOps seed can produce a project
that remains coherent as its domain, codebase, quality system, and deployment
surface grow.
Fla Chess used the method to develop a self-hosted chess tournament desk. The
application supports reusable players, tournament structure, registrations,
Swiss, round-robin, and knockout pairings, results, standings, closeout,
operator authentication, SQLAdmin, and public display views.

Evidence includes repository architecture, 81 commits over approximately 11
days, 90 completed tasks, maintained technical documents, unit and Chromium
E2E results, boundary and migration checks, and the first Caddy HTTPS deployment.

## 2. What Was Seeded
The first commit did more than initialize a repository. It installed roughly
1,400 lines of collaboration and control material before the application had a
normal runtime.

### Human authority
[AGENTS.md](../AGENTS.md) established that the human owns decisions and can
veto any action. The agent executes within repository evidence and explicit
instructions. Policy ambiguity is not treated as permission to invent
defaults.

### Truth hierarchy
The project established an explicit precedence:

1. running code and verified behavior;
2. repository and design documentation;
3. human discussion and intent;
4. agent reasoning.

This reduced the risk of replacing observed behavior with a plausible but
unsupported answer.

### Specialized operation
[Friday](../.github/agents/friday.agent.md) is the primary implementation
operator. Domain and process behavior is composed through
[bookkeeping](../.github/skills/bookkeeping/SKILL.md),
[Python](../.github/skills/modern-python-guru/SKILL.md),
[FastAPI](../.github/skills/fastapi-expert/SKILL.md),
[forcing-line](../.github/skills/forcing-line-development/SKILL.md), and
[frontend](../.github/skills/frontend-design/SKILL.md) skills.

This separation matters. Friday is an operator, not the source of governance.
Governance remains in repository rules and human decisions.

### Task operating system
The [workflow guide](workflow/README.md) defined one repository-local task as a
bounded unit of work. Each task records why it is needed, objective, scope,
non-goals, verification, rollback, and completion evidence.

Folder location is the status protocol. Completion requires tests and a
changelog record. This replaced conversational progress with inspectable
repository state.

### Early structural constraints
The initial seed included checks for source-file, function, Markdown, and task
boundaries. It established the rule that generated work must fit controlled
structure rather than merely compile.

The seed therefore installed **decision conditions**, not just a code skeleton.

## 3. Control, Execution, and Evaluation Planes

The AgentOps Bootstrap paper separates control from execution and adds an
evaluation plane.

### Control plane

Fla Chess implements the control plane through:

- `AGENTS.md`;
- the Friday agent definition;
- domain and process skills;
- the workflow task contract;
- design and architecture documents;
- explicit non-goals and policy boundaries.

### Execution plane

The execution plane consists of concrete implementation loops:

- architecture investigation;
- scoped source edits;
- focused and full validation;
- artifact updates;
- handoff evidence.

Agent sessions used repository paths, tests, logs, migrations, browser
journeys, and Git history instead of relying only on generated prose.

### Evaluation plane

The evaluation plane became increasingly mature:

- Python correctness, imports, formatting, and strict typing;
- branch-aware coverage with an enforced floor;
- structural file and function limits;
- Markdown and task-artifact boundaries;
- JavaScript linting through Biome;
- Alembic head and metadata-drift verification;
- authorization and security configuration tests;
- full Chromium E2E journeys through the deployed HTTPS edge.

The evaluation plane is the bridge between “the agent followed the process”
and “the repository still works.”

## 4. The Development Sequence

### Phase 1: define intent

T1 recorded the initial project direction and unresolved questions. T2
converted answered questions into a completed design. Policy was therefore
front-loaded instead of inferred while routes were being designed.

### Phase 2: prove the runtime

T3–T7 built an installable FastAPI service, browser shell, Docker and
PostgreSQL stack, database connection, Alembic environment, and environment
loading, establishing a working local and container runtime.

### Phase 3: model the domain

T8–T21 expanded from players to:

- tournaments and participants;
- phases and sections;
- memberships;
- rounds, games, and participation outcomes;
- tie-break configuration;
- persisted standings.

The model preceded broad UI automation, anchoring storage, routes, and browser
behavior to explicit entities and invariants.

### Phase 4: build the operator process

T23–T31 added the SPA and the operator journey:

- tournament catalog and creation;
- registration and structure;
- activation and section operation;
- results and standings;
- completion and display.

The application then represented how an operator runs an event, not merely how
records are stored.

### Phase 5: automate safely

T32–T44 resolved pairing policy, added common infrastructure, implemented
Swiss, round-robin, and knockout planners, and introduced transactional
preview/confirmation behavior.

Pairing confirmation reloads current state, refuses stale expectations, and
persists atomically. Browser preview is never treated as authority.

### Phase 6: improve usability

T45–T61 stabilized asynchronous UI state, refined setup context, improved
responsive behavior, added avatars and shortcuts, and introduced the ceremony
and display without destabilizing the data model.

### Phase 7: harden and deploy

T62–T90 added CI, linting, typing, coverage, readiness, migration drift checks,
structured errors, authorization, sessions, and Caddy HTTPS. The sequence ended
with live migration/readiness proof, Caddy-proxied Chromium tests, and green CI.

## 5. Why the Collaboration Worked

### The search space was reduced

Agents struggle when intent, architecture, permissions, and completion are
unconstrained. Fla Chess answered what is true, what the agent may decide, what
proves completion, and when it must stop and ask.

### Policy and implementation were separated

The human supplied product semantics and policy decisions. The agent supplied
analysis, implementation options, code, verification, and artifact updates.

Neither side was expected to impersonate the other.

### Ambiguity became a gate

The forcing-line skill requires candidate options, downstream calculation, a
focused decision request, and no speculative edit while policy remains
unresolved.

This changed collaboration from “the agent guessed a plausible default” to
“the agent found and exposed the decision boundary.”

### Knowledge accumulated in the repository

Decisions persisted in design documents, tests, migrations, task artifacts,
changelogs, and agent instructions. A later session could resume from
repository truth rather than recreate intent from hidden chat memory.

### Strategy stayed rigid while tactics changed

The project remained strict about human authority, scope, verification, and
truth ordering. It remained flexible about module decomposition, UI design,
tooling, and sequencing.

This is the paper’s “Rigid Strategy, Flexible Tactics” principle in practice.

## 6. Drift and AI-Slob Control

The main controls were:

- bounded files and functions;
- explicit task scope and non-goals;
- no speculative policy defaults;
- backend authority for domain transitions;
- transactional paired state changes;
- strict type, lint, and format gates;
- backend and frontend regression tests;
- migration drift verification;
- workflow and changelog evidence.

The code graph had no call cycles. Public facades were extracted into focused
route, model, admin, pairing, and standings modules instead of accumulating in
large orchestration files.

These controls did not prevent all drift. They made drift visible and repairable.

## 7. Where Drift Hit

### Structural growth appeared early

T22 repaired five refactor-boundary violations. Initial feature velocity had
temporarily exceeded structural hygiene.

### E2E coverage arrived after core features

Browser infrastructure was added after much of the workflow existed. It later
protected the journey well, but earlier UI behavior had initially been
validated more locally.

### Security and TLS were late hardening

The early project included unauthenticated SQLAdmin and public mutation
surfaces. Authentication, authorization, Caddy, secure cookies, and public
deployment guidance were added during T80–T90 rather than at runtime
bootstrap.

### Deployment caught integration failures

The Git history includes failed CI runs followed by fixes for hardening,
Caddy routing, and a missing E2E fixture. The final path is green, but the
failures show that local unit confidence cannot substitute for deployment.

### Aggregate coverage concealed weak hotspots

At the initially audited revision, 242 unit tests passed at 88.57% branch-aware
coverage, yet standings persistence was 18.31%, some routes were below 57%, and
two admin views remained below 77%.
Focused tests then covered persistence, recomputation recovery, rollback, route
validation, and admin invariants. The full gate reached 279 unit tests at
93.58% and 15 passing Chromium E2E scenarios. Targeted coverage moved as follows:
- standings persistence: 18.31% → 98.59%; routes: 52.83% → 100% and 56.67% → 98.33%;
- admin views: 68.49% → 98.63% and 76.47% → 98.53%.
The aggregate is stronger, but database setup, avatars, membership routes, and
pairing recovery helpers remain useful future audit candidates.

### Process ceremony accumulated

Most completed task files retained an unfilled human evaluation block. Repeating
the unused form produced stale ceremony, so the workflow later removed the
requirement and treated successful verified completion as acceptance.

## 8. Ceremony Versus Evaluation

The AgentOps paper distinguishes agent evals from human satisfaction ratings.

A real agent eval is repeatable and checks an outcome, process, policy,
regression, or stress behavior. Fla Chess already has meaningful examples:

- source and documentation boundaries;
- authorization route matrices;
- migration drift;
- unit and E2E regression;
- dependency and type checks.

The repeated human scorecards were not equivalent agent evals. They were a
relational feedback mechanism that generated placeholders more often than
useful signal.

The workflow keeps task evidence and executable checks without universal human
scoring. Feedback is required when trust materially changes or a correction is
reusable. Otherwise, successful completion is acceptance, and major struggle
receives an event-driven retro rather than a copy-pasted form.

## 9. Struggle-to-Guidance Learning Loop

The paper’s “Struggle Becomes Protocol” principle matches the project’s
successful learning behavior:

1. detect repeated correction or stalled progress;
2. identify the mechanical cause;
3. generalize the lesson;
4. encode it in code, a skill, a rule, or an eval;
5. verify it on the next similar task;
6. preserve the lesson for transfer.

Examples include oversized modules becoming refactor boundaries, repeated test
setup becoming shared lifecycle support, hidden schema drift becoming Alembic
checks, runtime assertions becoming explicit errors, low-context failures
gaining request IDs, Caddy bypasses gaining deployment tests, and ambiguous
behavior becoming forcing-line decisions and explicit non-goals.

Fla Chess followed much of this loop, but did not consistently record a named
retro for each struggle. Formalizing detection and transfer is a meaningful
next improvement.

## 10. The Pony Farm Extension

The paper’s
[Pony Farm](https://github.com/gandie/LLLars/blob/main/docs/agentops_bootstrap/13-pony-farm.md)
describes how learning compounds across repositories. A reusable lesson should
become a runnable artifact instead of a remembered preference.

Candidates include the boundary checker, task protocol, ambiguity skill,
FastAPI and Python guidance, migration/readiness verification, HTTPS E2E path,
and event-driven feedback instead of universal scoring.

A portable package should separate universal controls from repository-specific
choices. For example:

- **Universal:** authority, ambiguity, truth order, task evidence, evals.
- **Stack-specific:** FastAPI, Python, PostgreSQL, browser-testing conventions.
- **Product-specific:** chess lifecycle, pairing, standings, and operator roles.

## 11. What Fla Chess Does and Does Not Prove

### Proven

It supports stateful agent-assisted development, domain-first design,
controlled refactoring, repeated vertical slices, operational hardening,
browser proof, production-style HTTPS deployment, and repository-local
transfer of human decisions into durable evidence.

### Not yet proven

It does not prove that its own stack bundle installs cleanly elsewhere, that
every Fla Chess eval is portable, that it can be reused without chess
assumptions, or that the process scales to multiple humans and concurrent
agents. Broader bootstrap origins, packaging experiments, and portable eval
work already exist in LLLars and quiet-canon.

## 12. Template Readiness

Fla Chess should not be described as a universal application template.

The chess domain is deeply embedded in routes, models, schemas, and UI
language. The application also deliberately uses one shared operator identity,
PowerShell-oriented commands, exact dependency pins, and a specific
self-hosted deployment shape.

It is already strong as a **reference implementation**: a complete stack
example, transactional domain workflows, working migration and deployment, an
inspectable collaboration history, and a concrete AgentOps Bootstrap case study.

Before describing the method itself as standardized, a second application
should install the extracted controls and complete a representative task. That
is the integration test for the bootstrap.

## 13. Recommended Next Standardization Move

Reuse the existing LLLars and quiet-canon lineage to assemble a stack-neutral
AgentOps Bootstrap starter with:

- governance template;
- implementation agent template;
- ambiguity and bookkeeping skills;
- task and decision-log templates;
- minimal policy, boundary, regression, and stress evals;
- CI command contract;
- optional event-driven operator feedback;
- struggle-to-guidance retro template;
- Pony Farm transfer-note format.

Then add one stack bundle for Python/FastAPI using Fla Chess as the example,
and apply it to a second repository without copying product code.

This would be another standardization cycle. Fla Chess-derived controls become
credible as a portable bundle after extraction and second-application install.

## Conclusion

The reusable achievement is not “the Fla Chess template.” It is the
repository-native collaboration system that produced Fla Chess.

AgentOps Bootstrap supplied the control plane. Task execution supplied the
implementation loop. Tests, boundaries, migrations, browsers, and deployment
supplied the evaluation plane. Meaningful friction hardened the rules instead
of remaining anecdotal chat history.

Fla Chess is therefore a case study of this method:

> Install AgentOps Bootstrap first, discover and encode the domain, implement
> in bounded vertical slices, convert struggle into guidance, and require
> executable evidence before claiming completion.

The application demonstrates the method. Its next evolutionary step is to
extract, install, and prove that method in another repository.
