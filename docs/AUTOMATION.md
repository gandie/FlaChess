# Tournament Pairing Automation

## Purpose

Fla Chess provides deterministic, transactional pairing generation for Swiss,
single round-robin, and knockout sections. Preview is side-effect-free;
confirmation reloads and validates current state before committing a complete
round. Manual round, pairing, and participation controls remain available.

## Persisted Inputs

Pairing operates on this hierarchy:

```text
tournament
  -> phase (format)
    -> section (planned_round_count, lifecycle, participants)
      -> round (number)
        -> game (White participant, Black participant, scores)
        -> round participant (paired, bye, unplayed, absent, awarded score)
```

Each section membership stores:

- the tournament participant;
- an optional rating and rating source;
- an authoritative `seed_position`;
- an `is_withdrawn` flag;
- optional source-section and source-rank advancement metadata.

Operators assign seeds rather than allowing pairing engines to derive them from
ratings. Draft activation validates pairable seed sets. Withdrawal excludes a
participant from later pairing without deleting historical results; explicit
re-entry restores eligibility.

## Round Counts

For a section with at least two eligible initial participants:

| Format | Round-count rule |
| --- | --- |
| Swiss | Operator-supplied positive `planned_round_count` |
| Single round-robin | `n - 1` for even `n`; `n` for odd `n` |
| Knockout | `ceil(log2(n))` using a padded power-of-two bracket |

Round-robin and knockout counts are calculated and validated. Swiss generation
stops at its configured limit. Rounds are created on demand rather than
pre-populating future Swiss or knockout results.

## Preview and Confirmation Flow

`GET /api/tournament-sections/{id}/pairing/preview`:

1. Loads the active section, format, memberships, prior rounds, games,
   participation records, and latest standings.
2. Validates lifecycle, target-round numbering, planned rounds, prior-round
   completion, seed state, and participant eligibility.
3. Dispatches to a pure format-specific planner.
4. Validates the complete plan and returns games, colors, byes, seeds, target
   round, policy labels, and warnings without database writes.

`POST /api/tournament-sections/{id}/pairing/confirm`:

1. Requires `expected_round_number`.
2. Reloads and revalidates authoritative state; preview data is not trusted as
   permission to write.
3. Locks the section through the generation command.
4. Persists the round, games, and round-participant rows in one transaction.
5. Returns the committed generation result. Validation or persistence failure
   rolls back the entire round and reports a conflict.

The operator UI keeps preview and confirmation as separate actions and
preserves the plan and screen context when a backend conflict makes it stale.
After confirmation it opens the committed round and enables result entry.

## Swiss Pairing

Round one uses authoritative seed order. Later rounds use standings after the
immediately preceding round.

The implemented profile:

- pairs inside score groups where possible;
- uses bounded backtracking to avoid repeats and find a complete legal plan;
- permits controlled downward floats when necessary;
- chooses the eligible player with the highest seed number first when a
  downward float is required;
- resolves remaining ties by seed ascending, then stable participant ID;
- gives at most one bye to a participant.

For an odd field, the bye goes to the lowest-ranked eligible participant who
has not previously received one and awards one point. If no eligible
participant can receive a first bye, generation fails rather than awarding a
second bye.

## Single Round-Robin

The circle method schedules every unordered participant pair exactly once.
An even field of `n` produces `n - 1` rounds; an odd field produces `n`
rounds with one structural placeholder bye each round.

Round-robin structural byes do not award a Swiss-style point. Membership is
frozen for generation after round one so schedule coverage cannot drift.
Double round-robin is not represented by the current format enum.

## Knockout

The bracket size is the smallest power of two at least as large as the field.
The initial seed order maps into that bracket and structural byes advance
participants where needed.

Later rounds:

- read winners from the preceding completed round;
- preserve bracket order and seed identity;
- require one decisive winner for every predecessor;
- block on a draw or unresolved result.

One generated knockout game is one match. A drawn or tied result does not
advance automatically. A separate decisive playoff can be entered manually;
automatic rematches, multi-game series, and third-place matches are outside
the implemented policy.

## Color Allocation

One deterministic service allocates White and Black across formats. It uses
the pair, prior color history, seed order, and selected format policy.

The allocator applies this priority:

1. preserve a legal pairing and repeat-opponent avoidance;
2. avoid a third consecutive same color where the plan permits;
3. minimize total White-minus-Black imbalance;
4. use stable seed/ID fallback order.

In the first Swiss round, the higher-seeded participant's color alternates
across top-versus-bottom pairings: White, Black, White, and so on.

## Integrity Rules

Generated rounds must satisfy all of the following:

- both game participants belong to the round's section;
- a participant appears at most once in a round;
- every eligible participant has a game or explicit non-paired outcome;
- paired participants do not also receive an awarded round score;
- pair and round uniqueness match the selected format;
- the previous round is complete;
- the next round number is exact and no existing round is overwritten;
- a finished section cannot generate another round.

Database constraints are the final integrity layer. Application services still
return specific domain conflicts instead of relying on generic integrity
errors.

## Post-Confirmation Operation

Generated rows use the same operation, result, participation, standings, and
public-display paths as manually created rows. Result changes feed recomputed
standings, and the next Swiss or knockout preview remains gated until the
current round is complete.

The public display exposes committed pairings and results. It does not read
transient preview plans.

## Explicit Non-Goals

Pairing automation does not currently add:

- double round-robin;
- automatic rematches or knockout match series;
- multi-operator simultaneous pairing conflict resolution;
- FIDE certification for a named pairing profile;
- automatic phase advancement;
- additional withdrawal or placement policies not represented in membership
  state and section operation.

The implementation record for these runtime decisions is retained under
`docs/workflow/done/`, beginning with
[T33](workflow/done/T33_resolve_pairing_automation_policy.md) and continuing
through
[T44](workflow/done/T44_prove_pairing_operator_journey.md).
