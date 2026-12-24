# How the test was done

**The measure.** A papyrus fibre runs in one sheet. So a correct unroll keeps a hand-traced fibre on one winding along its whole length.
Every 77 µm the fibre is read between the two sheets that enclose it: winding = inner sheet + share of the gap. "Kept" is the length
within a quarter of a winding of the fibre's median. Where an unroll has no sheet on both sides (within 0.23 mm), the length counts as not kept.
`python -m spiralrepair.score` does this for any unroll, ours or a folder of tifxyz segments.

**The fibres.** The team's hosted hand-traced fibres (`dl.ash2txt.org/other/annotators/fibers_db/`, `objects-hosted-v21.vcobj` of November 2026). In each test window about 30 % of them
were set aside at random before the first fit ([PHerc1451](../results/heldout_PHerc1451.json), 85 fibres, 3.0 m;
[PHerc0139](../results/heldout_PHerc0139.json), 101 fibres, 3.6 m). They were scored once, for all rows of the table together. We
looked at the other hand fibres in the window while we worked, but tuned nothing on them: all settings come from automatic fibre
traces. For the whole-scroll test of PHerc1451 every hand fibre outside slices 9000–12000 was used, also once (687 pieces, 27 m).

**The rule, written down before the test.** Three fits per scroll, same inputs, different seeds. The repair counts as better on a scroll
only if all three repaired unrolls are better than all three fits (1 in 20 by luck). The whole-scroll claim holds only if our
unroll is above the fit as it is and above both public unrolls.

**The fits.** villa's `fit_spiral.py` at commit 3f7e0de5 with rays of the winding surface model v3 (LynnHenry's S4 recipe), surface tracks
and the outer shell; 10,000 steps on PHerc1451, 20,000 on PHerc0139. Exact settings: `jobs/fit_config_*.json`.

## All scores

Share of the held-out length within 0.1, 0.25, 0.5 and 1 winding, and the share that lies between two sheets at all (coverage).

**PHerc1451, slices 9000–12000** (85 held-out fibres, 3.0 m; three numbers = the three seeds)

| % of the length within ... winding | 0.1 | 0.25 | 0.5 | 1 | coverage |
|---|---|---|---|---|---|
| fit as it is | 12.8 / 12.8 / 12.9 | 30.1 / 30.2 / 30.3 | 52.5 / 52.7 / 52.9 | 76.8 / 76.3 / 76.5 | 93.5 / 93.3 / 93.4 |
| fit + snapping | 13.2 / 13.3 / 13.1 | 29.5 / 29.6 / 29.5 | 49.5 / 48.7 / 49.4 | 73.5 / 72.5 / 73.5 | 93.5 / 93.3 / 93.5 |
| fit + solved windings | 14.7 / 14.5 / 14.5 | 33.5 / 33.1 / 33.3 | 55.8 / 55.3 / 55.5 | 76.5 / 76.3 / 76.3 | 91.3 / 91.0 / 91.1 |
| **fit + repair** | 17.0 / 16.8 / 16.7 | 34.1 / 33.6 / 33.4 | 54.5 / 54.5 / 54.5 | 76.4 / 76.1 / 76.1 | 91.3 / 91.0 / 91.2 |
| GreenTomato5, public | 11.7 | 26.1 | 44.7 | 65.6 | 84.3 |
| ufsm, public | 7.0 | 16.3 | 30.1 | 52.4 | 94.7 |

**PHerc0139, slices 8000–11000** (101 held-out fibres, 3.6 m; three numbers = the three seeds)

| % of the length within ... winding | 0.1 | 0.25 | 0.5 | 1 | coverage |
|---|---|---|---|---|---|
| fit as it is | 15.3 / 15.6 / 15.7 | 35.4 / 36.3 / 36.4 | 59.1 / 59.3 / 59.5 | 78.5 / 78.8 / 79.5 | 94.1 / 94.3 / 94.4 |
| fit + snapping | 17.3 / 18.0 / 17.9 | 36.7 / 37.7 / 37.9 | 56.6 / 56.9 / 57.1 | 77.3 / 78.0 / 78.1 | 93.5 / 93.7 / 93.7 |
| fit + solved windings | 22.3 / 20.8 / 21.1 | 46.8 / 45.2 / 45.1 | 67.1 / 65.6 / 65.8 | 81.3 / 80.5 / 80.6 | 92.3 / 92.1 / 92.1 |
| **fit + repair** | 25.1 / 24.0 / 24.0 | 47.3 / 45.7 / 45.7 | 65.5 / 64.1 / 64.3 | 80.3 / 79.5 / 79.5 | 91.5 / 91.4 / 91.3 |
| ufsm, public | 7.5 | 17.5 | 31.5 | 53.0 | 93.2 |

> **Correction, 24 December.** The fits of PHerc1451 outside slices 9000–12000 ran with only 0 to 18 % of the sheet normals they should
> have had. villa packs the normals once per dataset and keeps using that pack when more rows are downloaded later; the log shows it as
> `resident pool X/Y bricks`. So for the rest of PHerc1451 "the fit as it is" is weaker than the full recipe, and the segments in the
> release were repaired from those fits. The two main windows above are not affected. We are fitting these windows again and will replace the numbers
> and the segments, whatever comes out.

**The rest of PHerc1451** (687 fibre pieces, 27.0 m; seed 1, five windows joined)

| % of the length within ... winding | 0.1 | 0.25 | 0.5 | 1 | coverage |
|---|---|---|---|---|---|
| fit as it is | 14.4 | 33.2 | 55.2 | 74.7 | 91.0 |
| fit + snapping | 15.9 | 33.7 | 54.2 | 74.6 | 91.3 |
| fit + solved windings | 16.2 | 36.4 | 57.6 | 74.8 | 89.4 |
| **fit + repair** | 17.7 | 36.4 | 56.1 | 74.5 | 89.5 |
| GreenTomato5, public | 12.0 | 27.6 | 46.3 | 66.8 | 82.5 |
| ufsm, public | 7.3 | 17.3 | 31.0 | 51.8 | 90.3 |

## Same places on four unrolls

The places in the README are middle points of hand fibres (not the held-out ones), taken in a fixed random order. A place is used if
all four unrolls cover it. Each unroll is drawn in the scan it was made in: ours in the 2.4 µm scan (read at 9.6 µm), the public ones in the 8.64 µm scan.


## Make the numbers again

```
unzip PHerc1451_inputs_z09000.zip -d data          # from the release page
python -m spiralrepair run jobs/PHerc1451_z09000.json
python -m spiralrepair.score objects-hosted-v21.vcobj data/PHerc1451_inputs/umbilicus.json 9000 12000 \
    ours=work/PHerc1451_z09000/snapped.npz --only results/heldout_PHerc1451.json
```

For PHerc0139 add `--unit 9.362`, the voxel size of the scan its public unroll was made in.
