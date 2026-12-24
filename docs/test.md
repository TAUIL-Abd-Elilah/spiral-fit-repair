# How the test was done

**The measure.** A papyrus fibre runs in one sheet. So a correct unroll keeps a hand-traced fibre on one winding along its whole length.
Every 77 µm the fibre is read between the two sheets that enclose it: winding = inner sheet + share of the gap. "Kept" is the length
within a quarter of a winding of the fibre's median. Where an unroll has no sheet on both sides (within 0.23 mm), the length counts as not kept.
`python -m spiralrepair.score` does this for any unroll, ours or a folder of tifxyz segments.

**The fibres.** The team's hosted hand-traced fibres (`dl.ash2txt.org/other/annotators/fibers_db/`, `objects-hosted-v21.vcobj` of November 2026). In each test window about 30 % of them
were set aside at random before the first fit ([PHerc1451](../results/heldout_PHerc1451.json), 85 fibres, 3.0 m;
[PHerc0139](../results/heldout_PHerc0139.json), 101 fibres, 3.6 m). They were scored once, for all rows of the table together. We
looked at the other hand fibres in the window while we worked, but tuned nothing on them: all settings come from automatic fibre
traces. For the rest of PHerc1451 every hand fibre outside slices 9000–12000 was used (687 pieces, 27 m), for PHerc0139 at slices
5320–7980 every hand fibre there. These two parts were scored twice; the reason and both results are below.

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

**The rest of PHerc1451** (687 fibre pieces, 27.0 m; seed 1, five windows joined)

| % of the length within ... winding | 0.1 | 0.25 | 0.5 | 1 | coverage |
|---|---|---|---|---|---|
| fit as it is | 14.2 | 33.1 | 55.3 | 74.9 | 90.8 |
| fit + snapping | 15.9 | 33.6 | 54.2 | 74.8 | 91.2 |
| fit + solved windings | 16.2 | 36.3 | 57.4 | 74.8 | 89.3 |
| **fit + repair** | 17.8 | 36.3 | 56.1 | 74.5 | 89.4 |
| GreenTomato5, public | 12.0 | 27.6 | 46.3 | 66.8 | 82.5 |
| ufsm, public | 7.3 | 17.3 | 31.0 | 51.8 | 90.3 |

**PHerc0139, slices 5320–7980** (270 fibre pieces, 8.6 m; seed 1)

| % of the length within ... winding | 0.1 | 0.25 | 0.5 | 1 | coverage |
|---|---|---|---|---|---|
| fit as it is | 16.7 | 37.6 | 60.3 | 79.0 | 92.3 |
| fit + snapping | 19.6 | 39.9 | 58.6 | 78.1 | 91.7 |
| fit + solved windings | 20.8 | 44.1 | 65.2 | 81.2 | 89.8 |
| **fit + repair** | 24.4 | 44.8 | 62.8 | 79.4 | 89.1 |
| AndreasHad04, public | 23.9 | 46.3 | 61.4 | 71.8 | 77.1 |
| ufsm, public | 7.2 | 16.7 | 29.2 | 48.2 | 90.0 |

**PHercMANB, slices 7300–10300** (177 fibres, 5.4 m; seed 1): a third scroll. The package ran with its default weights; the window, the settings and the rule (the repair helps only if the 95 % range of its gain at a quarter winding lies above zero) were written down before the fit. The winding surface model v3 that makes the rays was trained with automatic fibre traces of this scroll. This is version 1.0 of the package. It failed; the README says why.

| % of the length within ... winding | 0.1 | 0.25 | 0.5 | 1 | coverage |
|---|---|---|---|---|---|
| fit as it is | 24.2 | 51.8 | 73.6 | 82.4 | 86.9 |
| fit + snapping | 26.4 | 51.7 | 71.9 | 82.5 | 87.3 |
| fit + repair without fibre traces | 24.6 | 47.1 | 64.0 | 73.2 | 79.2 |
| fit + solved windings | 22.9 | 47.9 | 66.1 | 73.8 | 79.7 |
| **fit + repair** | 24.9 | 47.5 | 64.5 | 73.6 | 79.8 |

Gain of the repair over the fit, in points (95 % range): +0.7 (-0.8 to 2.1) within 0.1, -4.3 (-6.4 to -2.6) within 0.25, -9.1 (-11.8 to -6.7) within 0.5, -8.8 (-11.8 to -6.2) within 1 winding.

The same part with version 1.1, after we had seen these fibres (so this is not a test):

| % of the length within ... winding | 0.1 | 0.25 | 0.5 | 1 | coverage |
|---|---|---|---|---|---|
| fit + solved windings | 25.2 | 54.4 | 77.1 | 86.1 | 91.2 |
| fit + repair | 28.0 | 54.7 | 74.9 | 85.7 | 91.1 |

### New hand fibres

The team's hosted store of 23 December holds fibres that were not in the one of November: 41 on PHerc1451 and 31 on PHerc0139 inside our windows. Before we downloaded it, all settings were fixed and the rule was written down: the repair helps only if the 95 % range of its gain over the fit, from resampling whole fibres, lies above zero. Each set was scored once. For the two main windows the row is the mean of the three seeds.

**PHerc1451, new fibres** (41 fibres, 2.2 m)

| % of the length within ... winding | 0.1 | 0.25 | 0.5 | 1 |
|---|---|---|---|---|
| fit as it is | 17.2 | 40.9 | 69.0 | 90.1 |
| fit + snapping | 17.4 | 40.0 | 67.7 | 89.7 |
| fit + solved windings | 20.2 | 46.6 | 73.3 | 89.9 |
| **fit + repair** | 20.5 | 46.7 | 72.2 | 89.5 |
| GreenTomato5, public | 17.9 | 40.8 | 65.4 | 87.5 |
| ufsm, public | 9.3 | 22.1 | 39.5 | 64.1 |

**PHerc0139, new fibres** (31 fibres, 1.8 m)

| % of the length within ... winding | 0.1 | 0.25 | 0.5 | 1 |
|---|---|---|---|---|
| fit as it is | 15.3 | 35.3 | 58.4 | 80.7 |
| fit + snapping | 19.1 | 37.1 | 56.8 | 80.3 |
| fit + solved windings | 22.2 | 48.5 | 69.7 | 86.9 |
| **fit + repair** | 26.6 | 49.2 | 67.3 | 85.8 |
| AndreasHad04, public | 22.9 | 42.8 | 56.9 | 69.8 |
| ufsm, public | 8.1 | 18.8 | 33.4 | 52.0 |

Gain of the repair over the fit on all of them together, in points (95 % range): +6.9 (4.0 to 9.7) within 0.1, +9.5 (5.1 to 13.6) within 0.25, +5.8 (2.0 to 9.6) within 0.5, +1.9 (-0.3 to 4.3) within 1 winding.

### A mistake in our first fits

The first fits of PHerc1451 outside slices 9000–12000 and of PHerc0139 at slices 5300–8300 ran with only 0 to 18 % of the sheet normals they should have had. villa packs the normals once per dataset and keeps using that pack when more rows are downloaded later; only the log shows it (`resident pool X/Y bricks`). We noticed this after these fits had been scored. We fitted the windows again with the same settings and the same seed, changed nothing else, and scored them a second time. The tables above show the second scoring. This was the first:

| % of the length within ... winding | 0.1 | 0.25 | 0.5 | 1 | coverage |
|---|---|---|---|---|---|
| PHerc1451, fit as it is | 14.4 | 33.2 | 55.2 | 74.7 | 91.0 |
| PHerc1451, fit + snapping | 15.9 | 33.7 | 54.2 | 74.6 | 91.3 |
| PHerc1451, fit + solved windings | 16.2 | 36.4 | 57.6 | 74.8 | 89.4 |
| PHerc1451, fit + repair | 17.7 | 36.4 | 56.1 | 74.5 | 89.5 |
| PHerc0139, fit as it is | 17.2 | 38.4 | 61.0 | 79.2 | 92.2 |
| PHerc0139, fit + snapping | 20.3 | 40.9 | 59.5 | 78.2 | 91.5 |
| PHerc0139, fit + solved windings | 20.7 | 44.3 | 65.1 | 81.0 | 89.6 |
| PHerc0139, fit + repair | 24.4 | 44.9 | 62.9 | 79.3 | 88.8 |

## The team's winding segments

The team has published 37 segments of PHerc0139 that hold one winding each (w023–w059, slices 5300–7500). They have known faults
([villa #3076](https://github.com/ScrollPrize/villa/issues/3076)): w042 lies on w041 and w046 on w045, and the sheet between w046 and w047
is missing. We left out w042 and w046 and let the numbers skip the missing sheet. Smaller faults were not corrected, so this is what
these segments reach, not the best that is possible.

Of all hand fibres at slices 5320–7480 we took the samples that lie between two of these segments, in pieces of at least 1.5 mm
(51 pieces, 1.41 m). Every unroll is read on exactly these samples; where it has no sheet on both sides, the sample counts as not
kept. The segments start at different angles, so their turn is taken from each mesh itself.

| % of the length within ... winding | 0.1 | 0.25 | 0.5 | 1 | coverage |
|---|---|---|---|---|---|
| the team's segments | 23.7 | 49.9 | 73.6 | 90.0 | 100.0 |
| fit as it is | 20.7 | 45.7 | 72.1 | 92.0 | 95.9 |
| fit + snapping | 23.9 | 49.5 | 70.3 | 90.6 | 95.2 |
| **fit + repair** | 34.0 | 60.9 | 78.9 | 92.4 | 94.4 |
| AndreasHad04, public | 26.9 | 53.8 | 74.9 | 85.2 | 87.3 |
| ufsm, public | 8.4 | 19.3 | 33.5 | 51.9 | 98.9 |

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
