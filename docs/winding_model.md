# A winding model trained further

To lay a scroll flat you must know how many windings lie between two points of the scan.  The team's winding surface model v3 is made for that.  Where sheets are pressed together it skips some of them, and where a sheet has split it sometimes counts it twice.  I trained it further on such places.  **It did not pass the test that was written down before: PHerc0343P missed the bar.**

| | places | errors, team's v3 | errors, trained further | change (95 % range) |
|---|---|---|---|---|
| PHerc0172, never in this training | 25,495 | 6,844 | 4,795 | **−30 %** (−36 % to −23 %) |
| PHerc0343P, never in this training | 1,156 | 72 | 40 | −44 % (−82 % to +83 %) |
| PHercParis4 (Scroll 1), trained on at other heights | 4,240 | 1,968 | 1,651 | −16 % (−24 % to −8 %) |
| Scroll 1, rows counted by people | 3,000 in 102 rows | 0.22 per 10 windings | 0.14 per 10 windings | −35 % (−59 % to −4 %) |

A place is a line that crosses 4 to 8 windings.  One error is one winding too many or too few.  The right numbers come from the team's own numbered segments.

On PHerc0172 and Scroll 1 it makes fewer mistakes.  On PHerc0343P nearly all mistakes sit at three spots.  At the first (slices 1728 to 1872) v3 makes 52 errors and the new version 2.  At the second (3024 to 3168) v3 makes none and the new version 18.  At the third (1008 to 1296) both fail, 16 and 14.  Three spots are too few to show a gain, and the second one says that the new version is not better everywhere.

So this tool goes on with the team's v3, and I do not publish the weights.

## Beside the team's v4

The team's v4 came out on 31 December, after this training.  Both models have counted the same places, so they can be set side by side.  I looked at this afterwards, there was no rule for it.  By their phase:

| | places | errors, team's v4 | errors, v3 trained further | v4 against it (95 % range) |
|---|---|---|---|---|
| PHerc0172 | 25,495 | 5,413 | 4,795 | +13 % (+4 % to +22 %) |
| PHerc0343P | 1,156 | 21 | 40 | −48 % (−81 % to +10 %) |
| PHercParis4 (Scroll 1) | 7,449 | 4,280 | 3,672 | +17 % (+8 % to +26 %) |

On PHerc0172 and on Scroll 1 the older model with this training makes fewer mistakes than v4 without it (Scroll 1 was in this training at other heights).  On PHerc0343P it is the other way round, with too few mistakes to tell them apart: at the three spots named above v4 makes 2, 0 and 15 errors.  So the next thing to try is this training on top of v4.  I have not done that.

## How it was tested

- The rule was written down before any test place was read: at least 15 % fewer errors, and the whole range below zero, on both scrolls this training never saw.  Scroll 1 may be at most 5 % worse.
- No model had read the test heights.  They were read once, with one version, named before.
- This is the second try.  On 28 December I tested an earlier version on crushed places of six scrolls, at other heights.  It passed on PHerc0343P and on a part of PHerc0139 that was not in its training.  On PHerc0172 it made 24 % fewer errors, but the range reached above zero.  On Scroll 1 it made 19 % fewer in crushed places and 8 to 9 % more in open ones, more than the rule allowed; against people's count, looked at afterwards, it was as good as v3 there.  PHerc1667 and PHerc0500P2 had too few crushed places.  All those heights became practice places.
- v3 can be read in two ways, by its phase and by its sheets.  The new version had to pass against both.  The table shows the one with the smaller gain.
- Before that reading I changed the rule three times, and I say so here:
  1. Scroll 1 went into the training at other heights, so it no longer counts as unseen.  Since then both other scrolls must pass; before it was two of three.
  2. The first question was about crushed places only.  On PHerc0172 many places that look crushed are places where the segment numbers cannot be right: two numbers on one sheet.  Now all places count, and places whose numbers cannot be right by geometry are left out for both models.
  3. The test was too small to show a gain as large as the one in practice.  I added 3 heights on 28 December and 21 on the 29th.  The bars stayed.
- The first question, told beside: 463 → 360 errors (−22 %, −38 % to −5 %) on PHerc0172, 24 → 25 errors (+4 %, −81 % to +700 %) on PHerc0343P.  Without the 21 heights of the 29th: −23 % (−31 % to −14 %) and −69 % (−97 % to +150 %).
- Test heights, slices of the scans at 7.91 um (PHerc0172 and Scroll 1) and 8.64 um (PHerc0343P).  PHerc0172: 2160, 2448, 2736, 3456, 3888, 4176, 4896, 5472, 5760, 7056, 7488, 8352, 9072, 9360, 10080, 10944, 11376, 12960.  PHerc0343P: 864, 1008, 1296, 1440, 1728, 1872, 2160, 2304, 2592, 2736, 3024, 3168, 3456, 3600, 3744, 3888.  Scroll 1: 1872, 5616, 9216; every training place there is at least 5.8 mm away in height.

## Try another model on the same places

[winding_test](../winding_test/) holds the places, the right numbers, readers for the team's models v1 to v4 and the scorer.  The places and the scorer work for any other model, too.  v4 of 31 December [counts better than v3 on PHerc0172](../winding_test/README.md#the-teams-four-versions); this tool has not been tried with it yet.

## What it learned from

The version tested is the mean of the weights of eight versions.  They were trained with different mixtures of the places below; three of the eight also saw places pressed together by a program, which did not help.  All runs start from the team's v3.

1. **Finished sheets.**  The flat segments of PHerc0139 and PHerc1451 from this repository, read back into the scan: every voxel gets its winding number.
2. **The team's numbered segments** of Scroll 1 (19 heights) and PHerc1667 (8 heights): two points on two segments are so many windings apart.  Only the count is taught.  A step that is wide enough to hide a second sheet teaches nothing.
3. **Close places numbered by [sheetwalk](https://github.com/musicowololo-source/sheetwalk)** (published windings, MIT) on the old scan of Scroll 1, PHerc0125, PHerc0800, PHerc0826, PHerc1447 and PHercMANB.  Where sheets lie closer than 10 samples of 9.6 um its numbers fit the people's counts better than v3 does.  In open places they do not, so there they teach nothing.
4. **Split sheets.**  One sheet is opened into two layers, as happens in old scrolls; it must still count as one.
5. **Places of ten other scrolls where v3 is sure**, so that nothing is forgotten.

Never used, not even to look at a result: PHerc0332.

## Limits

- Crushed places, where the sheets lie closer than 10.5 samples (0.1 mm), were a question of their own.  PHerc0172: 359 → 336 errors in 1,060 places (−6 %, −31 % to +32 %);  PHerc0343P: 13 → 1 errors in 91 places (−92 %, −100 % to no limit, too few to decide);  Scroll 1: 174 → 91 errors in 165 places (−48 %, −58 % to −36 %).
- The segments can be wrong, too.  On PHerc0172 47 % of v3's errors lie in narrow strips that come back at many heights.  There a numbered segment mostly runs on the neighbouring sheet, so v3 is often right and the number is not.  Without the places that cross such a strip: 3,610 → 2,497 errors (−31 %, −40 % to −21 %).
- Where a sheet has split into two layers both models still count it twice.  On the rows that people counted on Scroll 1 this happens at 2.4 % of the steps with v3 and at 2.3 % with the new version.
- Scroll 1 was in the training at other heights; v3 had seen it too.  The segments there come from a fit and cut through a sheet here and there: against them v3 makes about four times as many errors as against people's count.  That is why both stand in the table.
- One voxel size: scans are read at 7.91 um.  PHerc0343P (8.64 um) was zoomed for the new model and read as it is with v3.

## What did not help

Turned copies of a cube averaged; sharpening old scans; joining cubes by their overlaps; reading at a coarser scale; places pressed together by a program; choosing between two versions place by place; sheetwalk's numbers in open places; 14,000 more steps on places of the same kind.

Generated with help of [Claude Code](https://claude.com/claude-code) under my direction.
