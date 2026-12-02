# Fixing a tournament mistake

First: you can fix this. A wrong score, an accidental pairing, or an extra
record is part of running a tournament. The safe habit is not to avoid every
mistake—it is to recognize what changed, make one focused correction, and
confirm the result before play continues.

This guide follows one small story:

> Jules' round-one result was entered as 1–0. The game was actually a draw.
> Nora should receive ½ point, Jules should receive ½ point, and the table
> should show the correction before the next round.

## The calm recovery loop

Use the same short loop for most corrections:

1. **Find the round and record** — know which game or player record is wrong.
2. **Change the smallest thing** — edit the score, pairing, or participation
   record instead of rebuilding the round.
3. **Refresh derived results** — recompute standings after the correction.
4. **Confirm what players can see** — check the round and player display.

If step one is unclear, pause before changing anything. The correction should
have a clear target and a visible expected result.

## Where you work

Most corrections happen in the normal tournament screens. Use them first.
They use familiar tournament words and guide you through the valid choices.

When the regular screen does not expose a needed correction, open the
**Admin area**. Think of it as a recovery wand: it shows the saved tournament
records and lets you edit or remove the exact item that is wrong.

1. Open **System** in the top navigation.
2. Confirm the page says **Operator access**.
3. Choose **Open SQLAdmin**.

![The System page leads to the Admin area through Open SQLAdmin](../app/static/sc_operator_recovery_system.png)

You will see a navigation list for players, tournaments, sections, rounds,
games, participation records, and standings.

![The Admin home screen is a navigation menu for the saved records](../app/static/sc_operator_recovery_admin.png)

The Admin area uses the same operator sign-in as the tournament screens. The
ordinary tournament workflow remains the best place to start; the Admin area
is for supported corrections that the regular screen does not expose.

## A small glossary

Use the words shown by the app:

- **Game or pairing**: two players assigned to play in a round.
- **Result**: the White and Black scores recorded for that game.
- **Participation record**: a bye, unplayed round, or absence instead of a game.
- **Standings**: the table calculated from the section's games and records.
- **Snapshot**: the saved standings for one section through one round.
- **Admin area**: the supported correction screen behind **Open SQLAdmin**.

## Correct a game result

This is the everyday recovery path. No Admin work is needed.

### 1. Open the affected round

Open the tournament, then the section, then the round shown in the result-entry
desk. The **Games and pairings** panel contains the players, result, result
type, and comment.

![The round screen shows the recorded game and its editable result](../app/static/sc_operator_recovery_operation.png)

### 2. Change the result

In the game card:

1. Choose the corrected value in **Result**.
2. Change **Result type** only when the score's classification is wrong.
3. Update **Comment** with a short useful note if needed.
4. Choose **Save game result**.

For the story, change `White wins (1:0)` to `Draw (½-½)`.

The game stays in the same place. A successful save changes its badge to
**Recorded**. Editing the existing game is simpler and safer than adding a
second pairing.

If the correct action is to remove a premature result, choose
`Unrecorded`, save, and complete the score later when the actual result is
known.

### 3. Recompute the table

Below the round, choose **Recompute standings**. Wait for the table to appear,
then check:

- Nora has the expected score.
- Jules has the expected score.
- The visible round in the heading is the one you intended to repair.

![After correction, the round shows the draw and refreshed standings](../app/static/sc_operator_recovery_corrected.png)

### 4. Confirm the player display

Open the tournament's **Player display** and check the round's published
result. When both the operation screen and display show the corrected result,
the recovery is complete.

## Correct a pairing with the Admin area

Use the Admin area when the players on an existing pairing are wrong. The
regular round screen can edit the result, but it does not change White and
Black.

### 1. Open Games

Choose **Games** in the Admin navigation. The list shows the round, White
player, Black player, and scores.

Use the row for the section and round you are repairing. Choose the eye icon
to inspect it before editing.

![The Games list helps you identify the exact saved pairing](../app/static/sc_operator_recovery_games_list.png)

### 2. Check the exact game

The details page names the round, both players, scores, result type, and
comment. Confirm:

- the section and round are correct;
- both player names match the intended board;
- the score is the score that belongs on that board.

![The Game details page is the checkpoint before an edit or delete](../app/static/sc_operator_recovery_game_details.png)

### 3. Edit the pairing

Choose **Edit**. Correct **White Participant**, **Black Participant**, or
both. Keep the two players different and keep them in the same section as the
round.

If the result itself also changed, correct it in this form. Then choose
**Save**.

![The Game edit form can change the players, result, type, and comment](../app/static/sc_operator_recovery_game.png)

Return to the tournament's round screen and recompute standings. This turns an
unfamiliar Admin edit into a familiar visible check.

### If a pairing created an unwanted later problem

Before a later round exists, a localized wrong pairing is usually an edit.
If the whole latest round is unusable, remove that round and create it again.

If later rounds already exist, pause. Their pairings may depend on the earlier
colors, opponents, byes, and standings. A whole-event reconstruction belongs
with the technical host, not something to solve by changing one old row.

## Correct a bye, absence, or unplayed round

On the normal round screen, open the existing item under
**Byes, unplayed rounds, and absences**.

1. Select the correct **Participation**.
2. Choose the **Awarded score**.
3. Add a short **Comment**.
4. Choose **Save participation**.
5. Recompute standings and confirm the round.

A player cannot be both paired in a game and receive an awarded score for that
same round. If you created the wrong record twice, use **Round Participants**
in the Admin area to inspect the duplicate and remove only the extra row.

![Round Participant details show the player, round, type, and awarded score](../app/static/sc_operator_recovery_participation.png)

## Remove an unwanted record

Start in the regular tournament screens while the tournament is still in
draft. You can remove draft registrations, memberships, tie-break rules,
sections, and phases there with their visible **Remove** or **Delete** actions.

For an active round, the Admin area can remove a game, participation record, or
round that the normal screen cannot delete.

### A safe delete is three checks

1. **Find it** in the correct Admin list.
2. **Inspect it** with the eye icon; confirm the names and round.
3. **Delete that exact row** with the trash icon.

The round list below shows all three landmarks: the row, the inspect icon, and
the delete icon.

![Inspect a round with the eye icon before using its trash action](../app/static/sc_operator_recovery_delete.png)

Delete the smallest object that solves the problem:

| Wrong item | Preferred deletion |
| --- | --- |
| One accidental game | Delete that Game |
| One duplicate bye or absence | Delete that Round Participant |
| Entire newest round is invalid | Delete that Tournament Round |
| Entire tournament must be abandoned | Delete the Tournament |

Parent and child records travel together. Deleting a round also removes its
games and participation records. Deleting a tournament removes its complete
event history. When the scope is larger than one game or participation record,
pause and make sure that is truly the intended reset.

After any deletion, return to the tournament, reopen the round, recompute
standings if needed, and confirm the player display.

## Correct other tournament details

Use this quick chooser:

| I entered the wrong… | Start here | Then check… |
| --- | --- | --- |
| Player name or avatar | Players screen or **Players** in Admin | Name appears correctly in the roster |
| Tournament name or description | Tournament overview or **Tournaments** in Admin | Player display shows the expected title |
| Draft phase or section | Tournament setup | Activation checks are ready |
| Rating or seed | Section roster or **Section Participants** in Admin | Roster and next pairing use the correction |
| Tie-break | Tie-break rules while the section is draft | Pairing lock and standings setup look right |
| Round number or round section | **Tournament Rounds** in Admin | All child games still belong to the intended section |

Lifecycle stays on the normal tournament controls: activate, finish, and
close there. Tie-break rules lock when a section activates, so correct them
before starting play.

## Standings are repaired, not edited

The Admin area intentionally keeps standings read-only. This is helpful: a
table can contain many calculations, while a source result is usually the
single thing that went wrong.

Repair the game or participation record, then use **Recompute standings**.
The saved table for that section and round is refreshed from the corrected
inputs.

That is the safest recovery path:

`correct source record → recompute table → confirm operation → confirm display`

## When to stop and ask for a technical hand

Most round-level corrections stay inside the operator screens. Ask the person
who hosts the installation for help when:

- later rounds already depend on a pairing that must change;
- a finished event needs structural history rebuilt;
- a deletion would remove an unexpectedly large part of the event;
- the intended result cannot be established from the score sheet;
- you need a backup restored or a whole database repaired.

Stopping is a skilled recovery step. It protects the good part of the event
and gives the technical host a clear, bounded question.

For those deployment-level procedures, the host should use the
[PostgreSQL dump guidance](GETTING_STARTED.md#postgresql-dumps). Routine
operators do not need SQL for the recovery journeys above.
