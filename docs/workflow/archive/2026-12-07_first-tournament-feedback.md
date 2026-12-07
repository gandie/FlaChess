# First Tournament Feedback

Recorded: 2026-12-07
Archived: 2026-12-07

This document captures feedback from the first tournament run with Fla Chess.
It preserves what was learned without turning preliminary ideas into committed
requirements.

## Event summary

The software completed the tournament without bugs or reported errors. Normal
operator actions worked on a slow internet connection, including entering game
scores. Attendance was lower than expected, and one player left during the
tournament. Recording forfeits for affected games worked reliably.

The operator initially struggled when deleting sections because the
corresponding empty phases also had to be deleted. Player avatars were received
well, especially by younger players. Some players expected avatars to be
automatically available on the tournament laptop, which indicates an
expectation or onboarding gap rather than a confirmed software failure.

## Confirmed strengths

- The core tournament workflow was reliable during live play.
- Score entry worked even when network responses were slow.
- Forfeit scoring was clear enough and reliable enough to use during the event.
- A player leaving did not block tournament operation.
- Avatar display added value for players.
- Initials remain a usable fallback when an avatar is not available.

## Observed friction

### Slow connectivity made actions feel delayed

Clicks were slow to complete, but the operations did eventually succeed. The
feedback does not indicate data loss, duplicate actions, or server errors.

Potential causes to investigate:

- each write may trigger one or more follow-up requests;
- result entry reloads a broad section-operation payload;
- avatar images may be embedded repeatedly in response payloads;
- the operator has limited visible feedback about whether a click is still
  sending, has succeeded, or needs retrying.

### Section deletion could leave an unexpected empty phase

Deleting a section and deleting its parent phase are separate operations. That
behavior may be intentional because phases are independently meaningful, but
the relationship is easy to forget during tournament setup or cleanup.

Potential causes to investigate:

- the section deletion confirmation does not explain that its phase remains;
- empty phases do not receive a prominent explanation or warning;
- there is no direct follow-up action after deleting the last section in a
  phase.

### Avatar origin was unclear

Players liked avatars, but some expected images to appear automatically from
content already on the tournament laptop. Fla Chess currently depends on an
explicit avatar upload associated with a player profile.

Potential causes to investigate:

- the player form does not clearly explain that Fla Chess does not discover
  photos from the laptop;
- the upload workflow may not be visible during a busy registration period;
- younger players may reasonably expect a profile image to exist from another
  account or from device storage.

## Actionable improvements

### Priority 1: Measure and reduce result-entry network work

Goal: make result entry feel responsive and trustworthy on weak internet
without weakening consistency.

Actions:

1. Measure request count, payload size, and elapsed time for one result save.
2. Avoid reloading all section operation data after a single game result
   changes.
3. Prefer a response containing the updated game and any directly affected
   derived state.
4. Keep standings computation transactional or clearly report when a result
   saved but a follow-up recomputation failed.
5. Make request states explicit: **Sending**, **Saved**, and **Not
   confirmed**.
6. Preserve the entered values after a failed or interrupted request.
7. Prevent ambiguous duplicate submission while the original request is
   pending.

#### Result-entry measurement (2026-12-07)

Method: a Python Playwright E2E scenario created a two-player automated Swiss
section, saved one normal game result, and measured all application API traffic
until the recomputed standings table was visible. Request and response sizes
are uncompressed JSON body bytes observed by Chromium; they exclude headers,
TLS overhead, and static assets. Elapsed time is local HTTPS wall time and is
not a simulation of weak internet.

| Profile | State | Requests | Request body | Response body | Elapsed |
| --- | --- | ---: | ---: | ---: | ---: |
| No avatars | Before | 4 | 148 B | 2,291 B | 157.7 ms |
| No avatars | After | 2 | 148 B | 640 B | 128.1 ms |
| Tiny 1x1 avatars present | Before | 4 | 151 B | 6,179 B | 147.9 ms |
| Tiny 1x1 avatars present | After | 2 | 151 B | 640 B | 128.6 ms |

Before the change, one save performed:

1. `PATCH /api/games/{id}`;
2. `GET /api/tournament-sections/{id}/operation`;
3. `POST /api/tournament-sections/{id}/standings/recompute`;
4. `GET /api/tournament-sections/{id}/standings`.

The operation reload was 1,244 B without avatars and 5,132 B with two tiny
avatars. The standings reload duplicated the 407 B recompute response. Those
two reads were the removable network work:

- the save response already contains the complete updated game, so the browser
  merges it into the existing operation state;
- the recompute response already contains the directly affected standings, so
  the rendered standings use that response instead of fetching the same
  snapshot again.

The measured save now has two requests: the result write and the transactional
standings recompute. That removes 50% of requests, 72% of response bytes without
avatars, and 90% with the small avatar fixture. The existing result-write and
standings transactions remain separate, so a successful save followed by a
failed recomputation is still reported explicitly. This baseline does not prove
interrupted-request retry safety; that remains a separate reliability question.

Planning checks:

- How many requests does a normal result save require?
- What is the current response-size profile with and without avatars?
- Can a disconnected or timed-out save be safely retried?
- Is a server write complete before the browser loses the response?

### Priority 2: Reduce repeated avatar transfer

Goal: retain the visual benefit of avatars without sending the same image data
through unrelated tournament responses.

Actions:

1. Inventory where avatar data is returned in player, workspace, operation,
   standings, and display responses.
2. Prefer a stable, cacheable image URL over an embedded Base64 image.
3. Cache avatar images appropriately in the browser and at the HTTP layer.
4. Consider client-side resizing and compression before upload.
5. Keep initials visible immediately while an avatar is missing or loading.
6. Preserve privacy and access expectations when choosing an image storage
   design.

#### Avatar inventory and cacheable delivery (2026-12-07)

Avatar storage remains the existing normalized PNG Base64 data URI in the
player database row. Base64 is now confined to upload requests and storage; it
is not copied into normal player or tournament JSON responses.

| API surface | Previous avatar field | Current behavior |
| --- | --- | --- |
| Player CRUD and player summaries | `avatar` | Content-versioned avatar URL |
| Tournament participants | `player_avatar` | Content-versioned avatar URL |
| Workspace participants and section members | `player_avatar` | Same player URL |
| Section operation members, games, and records | `player_avatar`, `white_player_avatar`, `black_player_avatar` | Player-specific URLs |
| Standings | No embedded avatar; uses operation members | Existing player URL |
| Display | Uses workspace and operation data | Existing player URL |

`GET /api/players/{id}/avatar/{content-hash}` returns only the image bytes. The
content hash is derived from the normalized image, so replacing or removing an
avatar produces a different URL (or no URL). Exact versions are returned with:

- `Cache-Control: public, max-age=31536000, immutable`;
- an ETag containing the same content hash;
- HTTP 304 for a matching `If-None-Match` request;
- HTTP 404 for a stale or unknown version.

The browser and HTTP layer can therefore cache immutable image versions without
a stale-avatar period after an edit. Uploads stay at 5 MB or smaller and server
normalization remains unchanged. This design does not require file storage,
object storage, or a service worker, and it preserves the existing public
visibility of player images.

Planning checks:

- How much of the current operation payload is avatar data?
- Are avatars better stored as files, database blobs, or another deployment
  target for this project?
- What cache lifetime is safe when a player changes an avatar?
- Does the browser need an offline asset cache, or only normal HTTP caching?

### Priority 3: Explain the section-to-phase deletion relationship

Goal: make structural cleanup predictable without silently deleting a phase
that the operator intended to reuse.

Actions:

1. After deleting a phase's last section, state that the phase will remain
   empty.
2. Add a visible empty-phase state in tournament setup.
3. Offer **Delete empty phase** as an explicit follow-up action.
4. Consider a deliberate **Delete section and now-empty phase** option with
   clear confirmation.
5. Keep the default behavior unchanged until the deletion semantics are
   reviewed.

#### Empty-phase cleanup behavior (2026-12-07)

The existing cascade behavior is now explicit in the tournament setup:

- deleting the last section warns that its phase will remain empty and can be
  reused or deleted separately;
- an empty phase shows a dedicated state explaining that it was retained, with
  the add-section control still available;
- **Delete empty phase** is presented directly in that state instead of being
  buried in phase editing;
- deleting a populated phase keeps a separate warning that all of its sections
  are deleted.

The default remains two deliberate operations. There is intentionally no
combined **Delete section and now-empty phase** action because that would
change the reviewed cascade consequence. Active and finished tournament
structure remains read-only in this cleanup flow.

Planning checks:

- Can an empty phase have a legitimate future use?
- Should phase deletion remain blocked while any child section exists?
- Which deletion consequences must be visible in the confirmation?
- Are active or finished structures already protected from this cleanup flow?

### Priority 4: Add an event-day operator preflight

Goal: reduce avoidable setup surprises before the first round.

Suggested preflight checks:

- Confirm expected attendance and late-arrival handling.
- Confirm how withdrawals and forfeits will be recorded.
- Review the odd-player and bye policy for the chosen format.
- Confirm all intended sections and phases exist.
- Remove unused empty phases.
- Test internet connectivity from the operator laptop.
- Prepare player names and avatars before the event gets busy.
- Verify the display URL on the player-facing screen.

This could become an in-app checklist, a printable checklist, or a short
operator guide. The format should not be selected until the operator workflow
is reviewed.

#### Event-day preflight (2026-12-07)

The in-app manual now includes an **Event-day operator preflight** chapter
beside the tie-break explanations. The checklist covers attendance and late
arrivals, withdrawals and forfeits, odd-player byes, phase and section setup,
empty phases, laptop connectivity, player preparation, and the player-facing
display.

The tournament creation card links directly to the preflight chapter. This is
a reminder rather than an activation gate, so it does not store acknowledgements
or block an operator who has already completed the checks elsewhere.

### Priority 5: Clarify avatar onboarding

Goal: explain where avatars come from and preserve a smooth fallback.

Actions:

1. Add copy near avatar upload: “Fla Chess does not find photos on this laptop.
   Upload an image to this player profile.”
2. Show that initials are used until an avatar has been uploaded.
3. Provide a clear preview and confirmation after upload.
4. Consider webcam capture or a dedicated registration station later.
5. Do not automatically scan local photos or infer player identity; that would
   create privacy, permission, and matching risks.

#### Phone registration and avatar onboarding (2026-12-07)

The Players screen now includes an operator-visible phone-registration card
with a QR code generated inside Fla Chess. The code points to the current
Fla Chess origin and the public Players route, and the same address is shown as
a readable link and available as a downloadable PNG. The response is not
cached because the destination depends on the host used for the request.

The card states that the phone must be able to reach the shown address and
warns operators when the address uses `localhost`. Tournament creation also
links to player phone registration so the sharing path is visible during
setup.

Avatar upload copy now states plainly that Fla Chess does not discover photos
on the laptop. It explains that initials remain visible until an avatar is
uploaded, while the existing preview and save state confirm the selected
image. Player creation remains public; editing and deletion remain
operator-only.

## Suggested implementation sequence

1. Reproduce a score save on a deliberately throttled connection and record a
   baseline request trace.
2. Reduce unnecessary result-entry requests and payloads.
3. Redesign avatar delivery and cache behavior based on measured payload data.
4. Improve last-section and empty-phase deletion guidance.
5. Add a lightweight event-day checklist.
6. Refine avatar onboarding copy and optional registration tools.

This sequence starts with measured live-event friction, then addresses the
largest contributor to that friction, and leaves optional convenience features
until the core operator path is stronger.

## What not to change without more evidence

- Forfeit handling: it worked well and needs regression protection rather than
  an immediate redesign.
- Withdrawal behavior: it worked for the player who left and should remain
  semantically distinct from a game forfeit.
- Empty-phase behavior: the user interaction is confusing, but automatic
  cascading deletion is a policy choice and needs deliberate confirmation.
- Offline tournament operation: unreliable connectivity was observed, but the
  event still completed online. Full offline editing would require conflict,
  synchronization, and multi-device policy decisions.
- Automatic avatar discovery: this conflicts with privacy and operator-control
  expectations and is not justified by the feedback.

## Feedback cycle closure

This cycle was processed through the repository task workflow. Each selected
priority was completed as a separate task, with focused evidence and the shared
frontend, unit, and E2E gates:

- Priority 1: result-entry network work was measured and reduced in
  [T101](../done/T101_measure_result_entry_network.md).
- Priority 2: repeated avatar transfer was replaced with versioned, cacheable
  image URLs in [T102](../done/T102_cache_player_avatars.md).
- Priority 3: section and empty-phase deletion guidance was clarified in
  [T103](../done/T103_explain_empty_phase_cleanup.md).
- Priority 4: the operator manual received an event-day preflight in
  [T104](../done/T104_add_event_day_preflight.md).
- Priority 5: avatar onboarding now explains uploads and initials, and
  includes in-process player-registration QR sharing in
  [T105](../done/T105_add_phone_player_registration.md).

The original observations remain above as the baseline. Deeper weak-network
simulation, interrupted-save recovery, storage migration, combined
section-and-phase deletion, checklist enforcement, identity verification, and
automatic avatar discovery remain intentionally deferred or rejected based on
the recorded non-goals and policy boundaries.

## Validation ideas for future tasks

- Record an end-to-end result entry with network throttling and verify one
  clearly acknowledged save.
- Disconnect after a request and verify the interface never claims a save was
  completed without confirmation.
- Compare payload sizes before and after avatar delivery changes.
- Delete the last section in a phase and verify the operator sees what remains.
- Create a player without an avatar and verify initials appear immediately and
  consistently.
- Run the existing forfeit and withdrawal workflows as regression scenarios
  alongside any connection-performance changes.
