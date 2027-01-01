# A test for winding models

Take two points of a scan.  How many windings lie between them?  This folder asks that 34,412 times on three scrolls, at places where the answer is known from the team's numbered segments, and counts the mistakes.  The places and the scorer work for any model that gives a winding phase; the readers here take the team's winding surface models v1 to v4.

What the team's model v3 gets:

| | lines | places | wrong by its phase | errors | wrong by its sheets | errors |
|---|---|---|---|---|---|---|
| PHerc0172 | 3,614 | 25,495 | 24 % | 6,844 | 22 % | 4,297 |
| PHerc0172, without the strips (see Limits) | 3,310 | 20,254 | 17 % | 3,610 | 15 % | 2,273 |
| PHerc0172, crushed places | 372 | 1,060 | 30 % | 359 | 28 % | 246 |
| PHerc0343P | 1,156 | 1,156 | 6 % | 72 | 6 % | 54 |
| PHercParis4 | 601 | 7,449 | 43 % | 4,397 | 36 % | 1,968 |
| PHercParis4, crushed places | 101 | 317 | 73 % | 368 | 67 % | 174 |

A place is a stretch of a line that crosses 4 to 8 numbered windings.  One error is one winding too many or too few.  "Sheets" counts the sheets that v3 marks; it can be read at fewer places.

Not all of this is v3's fault.  On Scroll 1 (PHercParis4) the segments come from a fit and cut through a sheet here and there: on 102 rows of the team's spiral dataset, where people set a point on one sheet after the other, v3 is wrong at 11 % of such stretches, not at 43 %.  On PHerc0172 some segments run on a neighbouring sheet.  So this test compares two models on the same places; it does not say how good one of them is.

![Four places where v3 and the segments disagree](places.jpg)

Four places where v3 and the segments disagree, drawn by lot: at two v3 counts less, at two it counts more.  Above, the numbers of the team's segments, below, what v3 counts.  The segments are not always right either: in the first picture a sheet between 45 and 46 has no number.

## The team's four versions

Does the test notice when a model gets better?  In December the team published four versions of its model: [v1](https://huggingface.co/scrollprize/winding_surface_model) on the 9th, [v2](https://huggingface.co/scrollprize/winding_surface_model_v2) on the 15th, [v3](https://huggingface.co/scrollprize/winding_surface_model_v3) on the 18th and [v4](https://huggingface.co/scrollprize/winding_surface_model_v4) on the 31st.  I let all four count the same places, by their phase:

| | places | errors of v1 | errors of v2 | errors of v3 | errors of v4 | v1 against v3 (95 % range) | v2 against v3 (95 % range) | v4 against v3 (95 % range) |
|---|---|---|---|---|---|---|---|---|
| PHerc0172 | 25,495 | 8,867 | 6,596 | 6,844 | 5,413 | +30 % (+19 % to +42 %) | −4 % (−8 % to +0 %) | −21 % (−28 % to −13 %) |
| PHerc0172, without the strips | 20,254 | 5,517 | 3,390 | 3,610 | 2,681 | +53 % (+33 % to +78 %) | −6 % (−13 % to +0 %) | −26 % (−37 % to −13 %) |
| PHerc0172, crushed places | 1,060 | 587 | 380 | 359 | 337 | +64 % (+7 % to +162 %) | +6 % (−13 % to +39 %) | −6 % (−21 % to +9 %) |
| PHerc0343P | 1,156 | 101 | 70 | 72 | 21 | +40 % (−37 % to +129 %) | −3 % (−13 % to +0 %) | −71 % (−91 % to −12 %) |
| PHercParis4 | 7,449 | 5,473 | 4,211 | 4,397 | 4,280 | +24 % (+9 % to +41 %) | −4 % (−8 % to −1 %) | −3 % (−13 % to +8 %) |
| PHercParis4, crushed places | 317 | 570 | 343 | 368 | 223 | +55 % (+40 % to +74 %) | −7 % (−14 % to −1 %) | −39 % (−52 % to −25 %) |

**On PHerc0172 v4 makes 21 % fewer errors than v3.  On Scroll 1 the two are not told apart.**  v1 makes clearly more mistakes than the others, and v2 counts as well as v3.  "Told apart" means that the whole 95 % range lies on one side of zero; this rule was written down before each reading.  On Scroll 1 the segments are only a rough key (see above), and PHerc0343P has only a few bad spots and decides nothing.

What v4 does better is not to skip windings: on PHerc0172 it skips 515 where v3 skips 1,207, on Scroll 1 748 instead of 1,935.  On Scroll 1 it counts more of them twice instead, 3,532 against 2,462, so the sum stays nearly the same: in the crushed places it makes 39 % fewer errors, in the open ones 11 % more.  In the crushed places of PHerc0172 v3 and v4 are not told apart.

So across 4 to 8 windings the step from v1 to v2 brought a lot, the step from v2 to v3 nothing that this test can see, and the step from v3 to v4 a lot again on PHerc0172.  What v3 got on top was mainly training on traced fibres.  Fibres run along the sheets, and this test counts across them.  v4 sees a piece of the scan that is twice as wide and numbers the windings there first.

I had written down a guess before each reading.  For v2 (0 to 15 % more errors than v3) and v1 (30 to 100 % more) it did not come out; for v4 (5 to 25 % fewer on both scrolls) it came out on PHerc0172 only.

Some things can help one model against another.  The ends of a place had to lie where v3 sees a sheet.  A newer version may have seen more of these scrolls: v4 was trained on [ATLAS 30K](https://huggingface.co/datasets/Qualzz20/ATLAS-30K), patches of 36 scrolls, so it may have seen places of this test, and its last step pulls the numbers to whole ones on the sheets, where the ends lie.  By the settings in the files v1 was trained on other patches than v2 and v3, so v1 may look worse here than it is.  None of this explains why v2 does as well as v3.  All four are read in the same way, one view at the resolution of the scans.  v1 is built differently; I took the phase of its winding head.

[wsm-phase-check](https://github.com/pscamillo/wsm-phase-check) by pscamillo compared v3 and v4 on the same day, without labels: on 4 of 8 crops v4 follows the sheets better, on the other 4 as well as v3.

## Use it

```
git clone https://github.com/ScrollPrize/villa && cd villa/vesuvius && uv sync --extra models --no-install-package volume-cartographer
.venv/bin/python PATH/TO/winding_test/read_model.py CHECKPOINT counts.csv.gz --villa ..
.venv/bin/python PATH/TO/winding_test/score.py counts.csv.gz
```

For v1 and v4 take `read_model_v1.py` and `read_model_v4.py` with the same options.  The reader needs villa's environment, because the model class is villa's.  [Villa's page](https://github.com/ScrollPrize/villa/blob/main/vesuvius/README.md) lists the system packages it wants on Linux.  Villa moved this class on 31 December 2026; the readers of v1, v2 and v3 work with villa before and after that day (one layer read with each: exactly the same counts), v4 needs the new one.  A reader fetches the cubes from the public scans, lets the model read them, and writes one count for every place.  `score.py` needs only numpy, compares the counts with the right numbers and with v3, and gives a 95 % range.  Everything together is 8,228 cubes; `--scroll` and `--layer` read a part.  On an RTX 3090 a cube took 1.4 to 2.2 seconds with the download, so everything takes 3 to 5 hours, and 6.5 GB of graphics memory is enough.  Checked on one layer of each scroll and on all extra crushed lines: the reader gives exactly the stored counts of v3.  Also tested on Linux with the commands above, on a machine without a graphics card: the same numbers, but 100 seconds per cube.

`python score.py` alone shows what is stored: v3 against [a version I trained further](../docs/winding_model.md), which did not pass on all scrolls.

## The files

- `lines.csv.gz`: 5,479 straight lines.  Start and step in voxels of the scan (z, y, x), 384 samples, 9.596 um apart.
- `stretches.csv.gz`: the places.  Both ends as sample numbers of the line, the numbers of the two segments there, what v3 counts, and how close the sheets lie around the place (`around_um`).  `trained_phase` and `trained_sheets` are the counts of the version trained further, `strip` is explained under Limits.
- `counts_v1.csv.gz`, `counts_v2.csv.gz`: what the team's two oldest versions count, one row for every row of `stretches.csv.gz`.  `python score.py counts_v2.csv.gz` compares them with v3.  v1 is built differently: `read_model_v1.py` reads it and needs 9 GB of graphics memory.
- `counts_v4.csv.gz`, `read_model_v4.py`: the same for v4.  It sees a second cube, twice as wide at half the resolution, which this reader also fetches; it needs 10.4 GB of graphics memory, and on an RTX 3090 a cube took 2.4 seconds with the download.
- `miscounts_v3.csv`: 1,113 spots where v3 counts wrong by its phase and by its sheets, in voxels of the scan.  378 times it skips a winding, 735 times it counts one too many.  `rays` says how many lines show the same mistake, `same_mistake_trained` at what share of them the version trained further makes it, too.
- `strips_PHerc0172.csv`: strips of PHerc0172 where a segment number is probably wrong (see Limits).  `papyrus_in_sheets` is the papyrus along `seven_steps`, in sheets, with its range `low` to `high`; seven would fit the numbers.

## Where the right numbers come from

- The number of a place is the difference of the numbers of the team's segments at its two ends.  The segments of PHerc0172, PHerc0343P and PHercParis4 are public.
- Both ends must lie on a clear sheet: the next numbered segment on either side is there, in the right order, at least 67 um away, and v3 sees a sheet at the end itself.
- Between the ends all numbers must be in order, with at least 38 um from one to the next.  This leaves out places where two numbers lie on one sheet.  On PHerc0172 that is every second crushed place.
- v3 was trained on patches of many scrolls and may have seen pieces of all three.  If so, that can only help it here.

## Who else has measured v3

[wsm-v3-bridge](https://github.com/ToukoUrsin/wsm-v3-bridge#what-was-measured) by ToukoUrsin asked it for single steps on Scroll 1: right on 94 % of 1,297 pairs of points that people set one winding apart, and too many windings in the outer part of the scroll. The [exam](https://github.com/AndreasHad04/kollema/blob/main/EXAM.md) in AndreasHad04's KOLLEMA asks any surface model whether two touching sheets stay apart. This test asks for 4 to 8 windings at a time.

The team's new [winding-distance classifier](https://huggingface.co/scrollprize/fiber_winding_distance_classifier) answers the same question where two traced fibres cross (0 to 3 windings, or 4 and more) and is right at 88 to 92 % of the crossings kept back for its test. On their own data its author hendrikschilling counts 5 % mistakes for it and 25 to 50 % for lasagna and the winding surface models (Discord, 29 December). It needs traced fibres and an embedding of the scan, so this reader does not cover it.

## Limits

- The segments can be wrong, too.  On PHerc0172 v3 counts a step twice again and again in narrow strips that come back at many heights.  I found them at twelve other heights before the test; at the test heights 31 % of the steps inside them are counted twice, elsewhere 11 %.  I read most of this as a fault of the numbers, not of v3: over seven windings its count is mostly right again, so one segment runs on the neighbouring sheet for a while, and in 11 of the 31 strips of the list there is more papyrus than the numbers allow, so a sheet has no number.  The strips (column `strip`) hold a fifth of the places and 47 % of v3's mistakes on PHerc0172, and `score.py` also tells the result without them.  `strips_PHerc0172.csv` is the list made afterwards from all 30 heights.
- In crushed places few stretches have clear ends, so the test says little about the worst places.
- The lines are drawn at random, but at heights that I chose.  The heights are not a random sample of the scrolls.

MIT licence for the code.  The places, numbers and pictures are made from the scans and segments of the [Vesuvius Challenge](https://scrollprize.org/data) and stay under their licence, CC BY-NC 4.0.

Generated with help of [Claude Code](https://claude.com/claude-code) under my direction.
