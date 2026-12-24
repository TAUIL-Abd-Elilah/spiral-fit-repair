# spiral-fit-repair

**Use this after a villa spiral fit.** It finds where the fit runs on the wrong winding, corrects it, moves the sheets onto the
papyrus and writes tifxyz segments you can open in VC3D. It needs only the inputs you already fitted with: no training, no labels, no
hand work. A 3 cm tall window takes about 15 minutes on the CPU when the CT is on your disk.

**Ready to use: all of PHerc1451.** 64 windings, 12.6 cm tall, 4,949 cm², one winding numbering for the whole scroll.
[Look at it in the browser](https://tauil-abd-elilah.github.io/spiral-fit-repair/) · [Download the segments and flat images](https://github.com/TAUIL-Abd-Elilah/spiral-fit-repair/releases)

![All of PHerc1451 unrolled, windings side by side, outermost first](images/PHerc1451_whole.jpg)

All 64 windings side by side, outermost first, top of the scroll up. The long crack runs on from winding to winding.

## Does it help?

The test uses hand-traced papyrus fibres that no step has seen. A fibre lies in one sheet, so a correct unroll keeps all of it on
one winding.

![Windings each unroll drifts away from the four longest held-out fibres of PHerc0139](images/fibres_PHerc0139.png)

These are the four longest held-out fibres of PHerc0139, whatever they show. A flat line in the grey band means the unroll stays on the
fibre's sheet; a jump of one winding means it has changed to a neighbouring sheet. On the first three the repair brings the unroll back
to the sheet. On the fourth no unroll stays on it. [The same picture for PHerc1451](images/fibres_PHerc1451.png), where the gain is smaller.

All held-out fibres together, as the share of fibre length that stays within a quarter of a winding:

| Length kept on its winding | PHerc1451, slices 9000–12000 | PHerc0139, slices 8000–11000 |
|---|---|---|
| Spiral fit as it is | 30.2 % (30.1–30.3) | 36.0 % (35.4–36.4) |
| **Fit + repair (this tool)** | **33.7 %** (33.4–34.1) | **46.2 %** (45.7–47.3) |
| GreenTomato5, public | 26.1 % | no mesh |
| ufsm, public | 16.3 % | 17.5 % |

Mean of three seeds, lowest and highest in brackets.

On both scrolls every repaired unroll is better than every fit it came from.
On the rest of PHerc1451 (all hand fibres outside slices 9000–12000, 27 m) our unroll keeps 36.4 %, the fit as it is 33.2 %, GreenTomato5 27.6 %, ufsm 17.3 %. It is the best unroll of the whole scroll we know of, measured on hand fibres.
The gain is an average, not a promise for every place: on PHerc0139 63 of the 101 fibre pieces got better and 36 worse, on the rest of PHerc1451 365 of 687 better and 307 worse.

> **Correction, 24 December.** The fits of PHerc1451 outside slices 9000–12000 ran with only 0 to 18 % of the sheet normals they should
> have had. villa packs the normals once per dataset and keeps using that pack when more rows are downloaded later; the log shows it as
> `resident pool X/Y bricks`. So for the rest of PHerc1451 "the fit as it is" is weaker than the full recipe, and the segments in the
> release were repaired from those fits. The table above is not affected. We are fitting these windows again and will replace the numbers
> and the segments, whatever comes out.

- "Fit as it is" is the team's own recipe on the same inputs: rays of the winding surface model v3, surface tracks and the outer
  shell. So the difference between the first two rows is what the repair adds.
- The held-out fibres were put aside before any fit, and scored once. All settings were chosen on PHerc1451 between slices 9000 and
  12000 with automatic fibre traces, then frozen and used unchanged on PHerc0139 and on the rest of PHerc1451. Only how far a pair of
  rays can be trusted is measured on each scroll, from its own automatic traces.
- One scorer reads all unrolls the same way (`python -m spiralrepair.score`); the public ones are read in the scan they were made in.

What each step adds:

| | PHerc1451 | PHerc0139 |
|---|---|---|
| fit as it is | 30.2 % (30.1–30.3) | 36.0 % (35.4–36.4) |
| fit + snapping only | 29.5 % (29.5–29.6) | 37.4 % (36.7–37.9) |
| fit + solved windings, no snapping | 33.3 % (33.1–33.5) | 45.7 % (45.1–46.8) |
| fit + solved windings + snapping | 33.7 % (33.4–34.1) | 46.2 % (45.7–47.3) |

![The same place of PHerc1451 on four unrolls](images/region.jpg)

One place of PHerc1451 on four unrolls, with the cut through the sheets below. Two more, taken in the same fixed random order:
[2](images/region_2.jpg), [3](images/region_3.jpg).

## What you get

- One tifxyz segment per winding, in the layout of villa's own exports: outer end on the left, top of the scroll up.
- `support.tif` next to it: how much evidence stands behind each place of the sheet. Use it to see where to trust the unroll. On
  PHerc1451, 52 % of the hand-fibre length stays on its winding where the support is strongest and 30 % where it is weakest.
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
   sheet, and the windings are kept in order, so they never cross.
5. **Snap to the papyrus.** Each sheet moves by up to 5 voxels to where the CT looks like the middle of a sheet. This also writes a
   flat image of every winding.

Neighbouring windows share a 3 mm overlap. The next window takes over the winding numbers found there, so a whole scroll gets one
numbering.

## Run it

```
pip install -r requirements.txt
python -m spiralrepair test                      # checks the solver against brute force
python -m spiralrepair run jobs/PHerc1451_z09000.json          # solve, sheets, snapping, tifxyz
```

For a whole scroll, run the windows one after the other, then join them (`python -m spiralrepair join`) and export
(`python -m spiralrepair export`). A job is a small JSON file with the paths of your fit: umbilicus, winding-inference store, surface tracks, checkpoint, CT zarr, and
the fibre traces if you have them. [docs/inputs.md](docs/inputs.md) says how to make each one; `python -m spiralrepair.fibres`
makes the traces from the published fibre predictions on the CPU. The release holds the inputs of all our windows, so every number
here can be made again without a GPU, except for the fits themselves.

It needs about 9 GB of RAM for a 3 cm window of PHerc1451 (12 GB for PHerc0139) and villa's spiral-fitting
environment, because it reads the fit through villa's own code. As the jobs are written, the CT is read from the public bucket: 23 GB for
one window of PHerc1451, which took us 46 minutes. With a local copy (`ct` in the job file) the last step takes about 3.

## What did not help

- Giving the solved windings back to the fit as cleaned rays: the fit alone got better (40.1 % against 39.1 % on tuning fibres), the
  repaired unroll did not (39.0 % against 39.6 %).
- Feeding the automatic traces to the fit on top of the winding model's rays.
- Extra evidence from the CT step across a sheet, refitting in small patches, and other costs for missed or double-counted sheets.

## Limits

- Most fibre length is still not on one winding. In the crushed parts the winding model itself loses count.
- In the crushed core it does not help. The title of PHerc0139 lies there. With a public ink model (Argus V3) about half of its letter area
  shows up on the fit and on the repaired sheets alike: single letters, no word.
- 87 % of the sheet nodes lie on papyrus after snapping (63 % before); the rest is in gaps and holes.
- It corrects a fit, it does not replace one: a fit with a wrong winding count or a wrong umbilicus will not be saved by it. Count the
  windings at a fixed angle around the umbilicus, not along the sheet normal. We got this wrong at first (119 windings on
  PHerc1451 where 75 are right).
- Tested on two scrolls. Settings were tuned on one part of one of them.

## Built on

[villa](https://github.com/ScrollPrize/villa) (spiral fit, surface tracks, fibre and surface predictions, winding surface model v3),
the ray recipe of LynnHenry's S4 (MIT), OR-tools. The public unrolls we compare with are by GreenTomato5 and ufsm.
Related work, different place in the pipeline: [vesuvius-windsync](https://github.com/mevlanayalcin/vesuvius-windsync) turns
rays into a smooth winding field that is given **to** the fit; [cohomowind](https://github.com/ScrollPrize/villa/issues/3098) solves
windings on surface-prediction sheetlets.
It replaces the repair step of our October tool [winding-audit](https://github.com/TAUIL-Abd-Elilah/spiral-winding-audit), which moved
single nodes onto the nearest predicted sheet without deciding which winding that sheet belongs to.

MIT licence. Generated with help of [Claude Code](https://claude.com/claude-code) under my direction.
