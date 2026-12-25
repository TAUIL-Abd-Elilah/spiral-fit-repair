# spiral-fit-repair

> **Correction, 25 December.** Up to version 1.1 this tool misread the spiral fit of scrolls that are wound the other way round
> (`z_direction_is_top_to_bottom: true` in the team's catalogue). Of the scrolls on this page that is only PHerc0139: half of its fit was
> read one winding off, so the fit looked worse than it is and our gain on it (36 → 46 %) came out **too large**. The code is fixed. All
> PHerc0139 numbers and pictures below are being made again; please do not use them until this note is gone. PHerc1451 and
> PHercMANB are not affected: the fixed code reads those fits exactly as before.

**Use this after a villa spiral fit.** It finds where the fit runs on the wrong winding, corrects it, moves the sheets onto the
papyrus and writes tifxyz segments you can open in VC3D. It needs only the inputs you already fitted with: no training, no labels, no
hand work. A 3 cm tall window takes about 15 minutes when the CT is on your disk.

**Ready to use: all of PHerc1451.** 64 windings, 12.6 cm tall, 4,956 cm², one winding numbering for the whole scroll.
[Look at it in the browser](https://tauil-abd-elilah.github.io/spiral-fit-repair/) · [Download the segments and flat images](https://github.com/TAUIL-Abd-Elilah/spiral-fit-repair/releases)

![All of PHerc1451 unrolled, windings side by side, outermost first](images/PHerc1451_whole.jpg)

All 64 windings side by side, outermost first, top of the scroll up. The long crack runs on from winding to winding.

## Lines of writing stay together

![One place of PHerc0139 on the team's segment, on the spiral fit and on the repaired fit](images/letters_w045.jpg)

6 cm of PHerc0139 (the team's segment w045) as one public ink model shows it on three surfaces. Pink: here the surface lies on
another sheet than the segment. The fit leaves the sheet at both ends and the lines break off. After the repair they run on.

This is more than one good example: we counted the writing on all 35 segments the team has in this part of the scroll (slices 5320–7480).

| Surface | letters shown | letters shown and together |
|---|---|---|
| The team's segments (the most this ink model can show) | 78.7 % | 78.2 % |
| **Fit + repair** | **64.8 %** | **57.4 %** |
| Fit as it is | 63.9 % | 51.6 % |
| Repaired fit, one winding further out (control) | 22.8 % | 20.0 % |

The repair keeps 5.8 points more of the writing together than the fit alone (95 % range 2.8 to 8.1, whole segments drawn again). The team's own segments stay well ahead; the letters counted are the ones found on them.

- We chose the example because its lines are clear in the team's own map. [The same picture for all 35 segments](images/letters_all.jpg),
  good and bad: the 6 cm with the most ink of each. In these pictures the repaired fit lies on the team's sheet in 65 % of the area,
  the fit alone in 43 %. It is better in 30 of them and worse in 2.
- "Together" means: letters on the one winding that carries most of a 10 × 10 mm square. Letters that jump to another sheet are lost
  to a reader.
- The ink model is [Argus V3](https://huggingface.co/ruiconte/argus-v3), chosen on the team's segments before it saw any sheet of ours. It was
  trained on parts of this scroll, so it shows where a surface lies on known writing. It is not a new reading.

## Does it help?

The test uses hand-traced papyrus fibres that no step has seen. A fibre lies in one sheet, so a correct unroll keeps all of it on
one winding.

![Windings each unroll drifts away from the four longest held-out fibres of PHerc0139](images/fibres_PHerc0139.png)

These are the four longest held-out fibres of PHerc0139, whatever they show. A flat line in the grey band means the unroll stays on the
fibre's sheet; a jump of one winding means it has changed to a neighbouring sheet. On the first three the repair brings the unroll back
to the sheet. On the fourth no unroll stays on it. [The same picture for PHerc1451](images/fibres_PHerc1451.png), where the gain is smaller.

All fibres together, as the share of their length that stays within a quarter of a winding:

| Hand fibres | length | fit as it is | **fit + repair** | AndreasHad04 | GreenTomato5 | ufsm |
|---|---|---|---|---|---|---|
| PHerc1451, slices 9000–12000 | 3.0 m | 30.2 % | **33.7 %** | – | 26.1 % | 16.3 % |
| PHerc1451, all other slices | 27.0 m | 33.1 % | **36.3 %** | – | 27.6 % | 17.3 % |
| PHerc0139, slices 8000–11000 | 3.6 m | 36.0 % | **46.2 %** | 42.0 % | – | 17.5 % |
| PHerc0139, slices 5320–7980 | 8.6 m | 37.6 % | **44.8 %** | 46.3 % | – | 16.7 % |
| PHerc1451, new fibres | 2.2 m | 40.9 % | **46.7 %** | – | 40.8 % | 22.1 % |
| PHerc0139, new fibres | 1.8 m | 35.3 % | **49.2 %** | 42.8 % | – | 18.8 % |
| PHercMANB, slices 7300–10300, version 1.0 | 5.4 m | 51.8 % | **47.5 %** | – | – | – |

Slices 9000–12000 and 8000–11000: mean of three fits with different seeds; the other rows: one fit. –: no public mesh there. New fibres: traced by the team between 16 and 23 December, first opened when all settings were fixed.

On PHerc1451 and PHerc0139 every repaired unroll is better than every fit it came from (the rows with three fits).
On the rest of PHerc1451 (all hand fibres outside slices 9000–12000, 27 m) our unroll keeps 36.3 %, the fit as it is 33.1 %, GreenTomato5 27.6 %, ufsm 17.3 %. The repair adds 3.3 points (95 % range 1.9 to 4.7). [sheetwalk](https://github.com/musicowololo-source/sheetwalk), published on the evening of the same day as this version, keeps 37.1 % on the same fibres; the distance to ours can be chance (95 % range of ours minus theirs: -2.0 to +0.5 points).
PHerc0139 has another good public unroll, [AndreasHad04's](https://github.com/AndreasHad04/pherc139-unrolled): on slices 5320–7980 it keeps 46.3 % of the length and ours 44.8 %, a difference that can be chance (95 % range -5.3 to 1.9 points). It has a sheet on 77 % of that length, ours on 89 %; where it has one, it is the more exact of the two. The repair adds 7.2 points (95 % range 4.0 to 10.2) to the fit there.
PHercMANB is a third scroll on which nothing was tuned (5.4 m of hand fibres, scored once): there version 1.0 made the fit worse (-4.3 points, 95 % range -6.4 to -2.6). [What went wrong and what we changed](#a-third-scroll-version-10-failed-there).
On the new fibres together (72 fibres, 4.0 m) the repair adds 9.5 points (95 % range 5.1 to 13.6).
The gain is an average, not a promise for every place: on PHerc0139, slices 8000–11000, 63 of the 101 fibre pieces got better and 36 worse, on the rest of PHerc1451 348 of 687 better and 314 worse.

- "Fit as it is" is the team's own recipe on the same inputs: rays of the winding surface model v3, surface tracks and the outer
  shell. So the difference between the first two columns is what the repair adds.
- No step has used these fibres. All settings were chosen on PHerc1451 between slices 9000 and 12000 with automatic fibre traces, then
  frozen and used unchanged everywhere else. (One rule was added later, after PHercMANB: see below. It changes none of the other rows.) Only how far a pair of rays can be trusted is measured on each scroll, from its own
  automatic traces.
- The rows with three fits use fibres that were put aside before the first fit. The other parts of the two scrolls were scored twice, because our first fits there ran without most of their sheet normals ([both scorings](docs/test.md#a-mistake-in-our-first-fits)).
- One scorer reads all unrolls the same way (`python -m spiralrepair.score`); the public ones are read in the scan they were made in.

**How high can the number go?** Not to 100 %: a fibre lies somewhere between two sheets, and where sheets nearly touch, a small shift
is already a quarter of a winding. For comparison, the team has published 37 segments of PHerc0139 that hold one winding each
(w023–w059). This is what they reach on the hand fibres between them, and what the unrolls reach on exactly the same 1.41 m of
fibre ([how it was measured](docs/test.md)):

| Length within ... | 0.25 winding | 0.5 | 1 |
|---|---|---|---|
| The team's segments, one per winding | 49.9 % | 73.6 % | 90.0 % |
| **Fit + repair (this tool)** | **60.9 %** | **78.9 %** | **92.4 %** |
| Spiral fit as it is | 45.7 % | 72.1 % | 92.0 % |
| AndreasHad04, public | 53.8 % | 74.9 % | 85.2 % |
| ufsm, public | 19.3 % | 33.5 % | 51.9 % |

So on hand fibres the repaired unroll is as good as the team's own segments, for all windings at once and without hand work.

What each step adds, on the first and third row:

| | PHerc1451 | PHerc0139 |
|---|---|---|
| fit as it is | 30.2 % (30.1–30.3) | 36.0 % (35.4–36.4) |
| fit + snapping only | 29.5 % (29.5–29.6) | 37.4 % (36.7–37.9) |
| fit + solved windings, no snapping | 33.3 % (33.1–33.5) | 45.7 % (45.1–46.8) |
| fit + solved windings + snapping | 33.7 % (33.4–34.1) | 46.2 % (45.7–47.3) |

![The same place of PHerc1451 on four unrolls](images/region.jpg)

One place of PHerc1451 on four unrolls, with the cut through the sheets below. Two more, taken in the same fixed random order:
[2](images/region_2.jpg), [3](images/region_3.jpg).

## A third scroll: version 1.0 failed there

PHercMANB is pressed much flatter than the other two scrolls. We wrote down the settings and the rule, fitted it and ran version 1.0 once.
The repair made the fit worse: 47.5 % of the fibre length instead of 51.8 % (-4.3 points, 95 % range -6.4 to -2.6).

The reason: the winding count we gave the fit (41) was too low for such a flat scroll. The fit ended with 47 windings at its outer edge, the
solve finds 50. So towards the outside the sheets of the fit were up to five windings off, and version 1.0 could move a sheet by two at most.

Version 1.1 lets a sheet move by six windings when more than 10 % of the solved points ask for more than two. In all windows of
PHerc1451 and PHerc0139 in the tables above it stays at two, so their numbers are the same in both versions. On the same part of PHercMANB version 1.1 keeps 54.7 %. We knew
these fibres by then, so this shows that the reason was right; it is not a test.

A real test on another part of this scroll, which we have not opened yet, is running. Its result will stand here, whatever it is.

## What you get

- One tifxyz segment per winding, in the layout of villa's own exports: outer end on the left, top of the scroll up.
- `support.tif` next to it: how much evidence stands behind each place of the sheet. Use it to see where to trust the unroll. On
  PHerc1451, 52 % of the hand-fibre length stays on its winding where the support is strongest and 26 % where it is weakest.
- A flat CT image of every winding.
- Only windings with evidence are written, and they end where the papyrus ends. On PHerc1451 that is w014 to w077; the 14
  windings inside of them, the crushed core within 2 mm of the centre, are left out.

## How it works

1. **Cut the evidence into short pieces.** Four crossings of a winding-model ray, 1 mm of a surface track, 2 mm of an automatic
   fibre trace. Each piece gets one unknown whole number: its winding.
2. **Link the pieces.** Neighbouring rays that cross the same sheets, a track or fibre that runs through a crossing, consecutive
   pieces of one track or fibre, consecutive pieces of one ray (with what it costs to have missed a sheet or counted one twice),
   and weakly the winding the fit gives.
3. **Solve all windings at once, exactly.** Finding the whole numbers that break the least total link weight is a minimum-cost flow
   problem. For PHerc1451 that is 1.2 million unknowns and 6.1 million links per 3 cm window, solved to the proven optimum in about
   4.5 minutes on the CPU. There is no starting point to get stuck at.
4. **Correct the sheets.** The solution votes for where each sheet of the fit has to move, the votes are made coherent over the
   sheet, and the windings are kept in order, so they never cross. A sheet can move by 2 windings; by 6 when more than 10 % of the solved
   points ask for more than 2, which means that the fit has the wrong number of windings.
5. **Snap to the papyrus.** Each sheet moves by up to 5 voxels to where the CT looks like the middle of a sheet. This also writes a
   flat image of every winding.

Neighbouring windows share a 3 mm overlap. The next window takes over the winding numbers found there, so a whole scroll gets one
numbering.

## Run it

On your own fit:

```
pip install -r requirements.txt
python -m spiralrepair init checkpoint_fitted.ckpt tracks.dbm path/to/villa my_job.json
python -m spiralrepair run my_job.json                    # solve, sheets, snapping, tifxyz
```

`init` reads the rest from the checkpoint. The fit must have used rays of the winding model (for example
[LynnHenry's S4 recipe](https://huggingface.co/LynnHenry/s4-spiral-fit-PHerc0125)); then you have everything the repair needs. If a
result looks wrong, open an issue with the job file and what the tool printed.

On our windows, from the files of the release: `python -m spiralrepair run jobs/PHerc1451_z09000.json`. `python -m spiralrepair test` checks the
solver against brute force and the sheet step on a made-up fit with too few windings.

For a whole scroll, run the windows one after the other, then join them (`python -m spiralrepair join`) and export
(`python -m spiralrepair export`). [docs/inputs.md](docs/inputs.md) explains every entry of a job file and how to make each input;
`python -m spiralrepair.fibres` makes automatic fibre traces from the published fibre predictions on the CPU. They are optional: without them a little more than half
of the gain is left (58 % on PHerc1451, 52 % on PHerc0139, both on tuning fibres). The release holds the inputs of all our windows, so every number
here can be made again without a GPU, except for the fits themselves.

It needs about 9 GB of RAM for a 3 cm window of PHerc1451 (10 GB for PHerc0139) and villa's spiral-fitting
environment, because it reads the fit through villa's own code. Everything runs on the CPU except for that reading, which uses the
graphics card if there is one (2 minutes; without a card about 45 minutes for PHerc1451 and 70 for PHerc0139). As the jobs are written,
the CT is read from the public bucket: 23 GB for one window of PHerc1451, which took us 46 minutes. With a local copy (`ct` in the job
file) the last step takes about 3.

## What did not help

- Giving the solved windings back to the fit as cleaned rays: the fit alone got better (40.1 % against 39.1 % on tuning fibres), the
  repaired unroll did not (39.0 % against 39.6 %).
- Feeding the automatic traces to the fit on top of the winding model's rays.
- Extra evidence from the CT step across a sheet, refitting in small patches, and other costs for missed or double-counted sheets.

## Limits

- Most fibre length is still not on one winding. In the crushed parts the winding model itself loses count.
- In the crushed core it does not help. The title of PHerc0139 lies there. With a public ink model (Argus V3) about half of its letter area
  shows up on the fit and on the repaired sheets alike: single letters, no word.
- 88 % of the sheet nodes lie on papyrus after snapping (65 % before); the rest is in gaps and holes.
- It corrects a fit, it does not replace one: a wrong umbilicus will not be saved by it. The winding count you give the fit matters too.
  Count at a fixed angle around the umbilicus, not along the sheet normal: we got this wrong at first (119 windings on PHerc1451, where
  the fixed angle gives 75 and the solve finds 70). On a scroll that is pressed flat even the fixed angle gives too few, see above. The tool
  prints how many windings the solve finds.
- Tested on three scrolls. The settings were tuned on one part of PHerc1451; the rule for corrections of more than two windings was found on one
  part of PHercMANB.

## Built on

[villa](https://github.com/ScrollPrize/villa) (spiral fit, surface tracks, fibre and surface predictions, winding surface model v3),
the ray recipe of LynnHenry's S4 (MIT), OR-tools. The public unrolls we compare with are by GreenTomato5, ufsm and
[AndreasHad04](https://github.com/AndreasHad04/pherc139-unrolled).
**Earlier work on the same idea.** [lattice-unroll](https://github.com/mrwatts88/lattice-unroll) by Matt Watts (November, MIT) solved whole winding
numbers exactly before us: from the surface tracks alone, without a fit, and it writes one surface per winding.
[wraplink](https://github.com/rotem4997/wraplink) by rotem4997 solves winding steps between surface pieces and gives them **to** the fit.
[winding-field](https://github.com/LimeGS/winding-field) by LimeGS and [HercUnwrap](https://github.com/jimmylomro/hercUNet) by JaimeLomRo go from a
continuous winding field to sheets instead of fitting a spiral, and AndreasHad04 numbers the tiles of the winding model with minimum
cuts. What is different here: the solve uses winding-model rays, tracks, fibre traces and the fit together, with
weights measured from the data; it corrects a villa fit, so every winding stays one whole sheet; and it is tested on hand-traced fibres.

[sheetwalk](https://github.com/musicowololo-source/sheetwalk) (24 December) works without a fit: it cuts a winding field out of the
team's surface and density maps with exact minimum cuts, on 19 scrolls, and gives a confidence with it. [sheet-guard](https://github.com/archie-fox/sheet-guard)
(22 December) repairs single tifxyz segments.

Related work, different place in the pipeline: [vesuvius-windsync](https://github.com/mevlanayalcin/vesuvius-windsync) turns
rays into a smooth winding field that is given **to** the fit; [cohomowind](https://github.com/ScrollPrize/villa/issues/3098) solves
windings on surface-prediction sheetlets; [windcon](https://github.com/praysimanjuntak/windcon) and
[wsm-v3-bridge](https://github.com/ToukoUrsin/wsm-v3-bridge) make the rays such a fit needs.
It replaces the repair step of our October tool [winding-audit](https://github.com/TAUIL-Abd-Elilah/spiral-winding-audit), which moved
single nodes onto the nearest predicted sheet without deciding which winding that sheet belongs to.

MIT licence. Generated with help of [Claude Code](https://claude.com/claude-code) under my direction.
