# From the scan to the ink, step by step

One window of 3,000 slices (2.9 cm) of PHerc1451 as the example. Times are from one PC (16 threads, 32 GB of RAM, one RTX 3090) that did other work at the same time.
**Ours** are steps 4 and 5, the script in step 2 and the commands `rays` and `layers`. Everything else is villa, the code of the Vesuvius Challenge team, or somebody else's work as named.
One script does [all steps with one command](#all-steps-with-one-command).

| Step | Whose | Time | Needs |
|---|---|---|---|
| [1 Scan](#1-scan) | Vesuvius Challenge | – | – |
| [2 Evidence for the fit](#2-evidence-for-the-fit) | villa, the team's model, LynnHenry's recipe, our script | 10 min and 1.5 h | graphics card |
| [3 Spiral fit](#3-spiral-fit) | villa | 1 h | graphics card, 7 GB on it |
| [4 Repair](#4-repair) | **ours** | 20 min (an hour or more without a graphics card) | CPU, 9 GB of RAM |
| [5 Flat segments of the whole scroll](#5-flat-segments-of-the-whole-scroll) | **ours** | minutes | CPU |
| [6 VC3D](#6-vc3d) | villa | 4 min | – |
| [7 Ink](#7-ink) | sampling ours, then villa's code with ink models of the team and others | about a minute per cm² | nothing special for a small part, a graphics card for whole windings |

## 1 Scan

Nothing to run. The scans, the surface predictions and the fibre predictions are [public](https://scrollprize.org/data) and can be read from the bucket without a copy:

```
s3://vesuvius-challenge-open-data/PHerc1451/volumes/20260319101107-2.399um-0.2m-78keV-masked.zarr
```

You also need the *umbilicus*, the centre line of the scroll. The team's files for PHerc1451, PHerc0139 and PHercMANB lie in [umbilicus/](../umbilicus).

## 2 Evidence for the fit

**Surface tracks** (villa, in `spiral-fitting`): short lines on the predicted surface, which stay on one sheet.

```
python extract_surface_tracks.py --predictions SURFACE_PREDICTION.zarr/0 --out tracks/PHerc1451_z09000.dbm --z-min 9000 --z-max 12000
```

**Crossings of the winding model** (the team's winding surface model v3, LynnHenry's S4 recipe): where rays cross the sheets, and how many windings apart. villa's own script for this needs a finished fit
as its start. Our script in [fibre-fit](https://github.com/TAUIL-Abd-Elilah/fibre-fit) works before the first fit, and also writes the outer shell and the number of windings (run it in the folder of fibre-fit):

```
python -m kfit.data PHerc1451 DATA
python -m kfit.winding PHerc1451 WORK --data DATA --villa-wsm path/to/villa
```

This needs villa as it was from 18 to 30 December 2026, for example `git checkout 521da2e` in a checkout of its own: on 31 December villa moved the code of its winding model. The [one-command run](#all-steps-with-one-command) fetches the older code by itself.

**Which way the scroll is wound.** villa has to be told, in `inputs.json`: `spiral_outward_sense` is `CW` for PHerc1451 and `ACW` for PHerc0139 (there `z_direction_is_top_to_bottom: true` says the same). With the wrong word the fit still runs, but it is a mirror image and loses windings. The `inputs.json`
that `kfit.data` writes says it. Until 26 December it had the wrong word for PHerc1451, so make that file again if yours is older.

Not sure, or another scroll? Ours, on the CPU, before any fit:

```
python -m spiralrepair direction my_job.json
```

It solves 300 slices without the evidence that crosses the angle where all windings are cut, then asks this evidence which way the numbers go. That took 1 to 4 minutes. On all 15 windows we have of four scrolls more of this evidence
agreed with the right direction, on nine of them 50 to 92 % against under 5 %. In crushed parts both numbers are small, and on PHerc0125 (0.8 against 0.4 %) the command says that it cannot tell.
The job file needs only `name`, `z`, `sense` (your guess), `umbilicus`, `rays`, `tracks` and `work` ([docs/inputs.md](inputs.md)).

The direction was read before a fit by others first: `winding_sense` in [wsm-v3-bridge](https://github.com/ToukoUrsin/wsm-v3-bridge) by ToukoUrsin (22 December) follows the winding model around the umbilicus and lets the loops vote. It needs only the
model, no tracks, and its page gives a vote for PHerc0125 too.

**Optional, ours: correct the numbers before the fit.** `rays` solves the winding numbers of these crossings and writes them back in the same format, together with the settings that go with them. villa's fit
then starts with better input ([what it gains](../README.md#better-input-for-villas-own-fit)). 10 minutes on the CPU.

```
python -m spiralrepair rays my_job.json better_input
```

## 3 Spiral fit

villa, in `spiral-fitting`. `inputs.json` names the files of step 2, [villa's tutorial](https://scrollprize.org/tutorial_spiral) explains it. Our settings are in `jobs/fit_config_PHerc1451.json` and `jobs/fit_config_PHerc0139.json`.

```
FIT_SPIRAL_CONFIG_OVERRIDES='{"z_begin": 9000, "z_end": 12000, "optimizer_num_training_steps": 10000, ...}' \
    python fit_spiral.py --inputs inputs.json --object-store PHerc1451.vcobj --object-store-author YOU
```

Out comes `checkpoint_fitted.ckpt`.

## 4 Repair

Ours, in [villa's environment with our packages in it](../README.md#two-ways-to-use-it). `init` reads the job from the checkpoint, `run` solves the winding numbers, moves the sheets, pulls them onto the papyrus and writes the segments.

```
python -m spiralrepair init out/RUN/checkpoint_fitted.ckpt tracks/PHerc1451_z09000.dbm path/to/villa PHerc1451_z09000.json
python -m spiralrepair run PHerc1451_z09000.json
```

In the folder `work` of the job: `segments/` with one tifxyz segment per winding and `support.tif` (how much evidence stands behind every place), `pictures/` with a flat picture of the papyrus on each, and
`sheets.npz` / `snapped.npz`, the same sheets in one file for the next step. The last part reads 23 GB of the scan from the bucket and 3 GB of the next coarser level for the pictures, unless `ct` in the job names a local copy. [All entries of a job](inputs.md).

## 5 Flat segments of the whole scroll

Ours. Windows overlap by 3 mm. Name the neighbour in the job (`neighbour`) and a window takes over its winding numbers, then put the windows together:

```
python -m spiralrepair join PHerc1451.npz work/z01800/snapped.npz work/z03600/snapped.npz work/z06300/snapped.npz work/z09000/snapped.npz work/z11700/snapped.npz
python -m spiralrepair export PHerc1451_z09000.json PHerc1451.npz PHerc1451_segments
python -m spiralrepair pictures PHerc1451_segments PHerc1451_pictures \
    --ct https://vesuvius-challenge-open-data.s3.us-east-1.amazonaws.com/PHerc1451/volumes/20260319101107-2.399um-0.2m-78keV-masked.zarr/3
```

**The segments are laid out flat.** A sheet that is only cut into slices (rows) and scroll angles (columns) lies in the right place, but the papyrus stands slanted on it. Our files up to version 1.2 are like that: on the window above rows and columns are 10 degrees
off a right angle, 32 in the worst tenth. Now every sheet gets a grid with as little stretch as possible, 2 and 7 degrees there. The sheet itself does not move. Where a sheet jumps to and fro between two layers of papyrus the layout could fold over itself and show a place twice; there it is made from a slightly smoothed copy of the sheet. The method is known ([as rigid as possible](https://igl.ethz.ch/projects/ARAP/arap_web.pdf),
[here](https://github.com/SCDO-MEL/tifxyz-remesh) as a tool of its own by SCDO-MEL). It also helps the ink model: with the same sheets of PHerc0139 and the same model (step 7), 62.2 % of the letters of known writing stay together on one winding instead of 59.9 %
(35 places, gain 1.7 to 3.1 points).

![Winding 60 of PHerc1451, cut into slices and angles as in version 1.2, and laid flat](../images/flat_w060.jpg)

For segments that you have already, from version 1.2 or from any other tool, there is `python -m spiralrepair flatten SEGMENTS OUT`.

How right is the result? [Score it](test.md#score-your-own-unroll) on hand-traced fibres.

## 6 VC3D

villa's import tool. First create the project in VC3D (`File` → `Open Data Catalog…`, choose the scroll, `Create Project...`), then close VC3D and import:

```
vc_object_ingest --db PHerc1451.vcobj --author YOU --derive-uuids NAMESPACE --volume-uuid 20260319101107 --scale-factor 1 --surface PHerc1451_segments
```

`NAMESPACE` is any UUID. The segments of both scrolls on the [release page](https://github.com/TAUIL-Abd-Elilah/spiral-fit-repair/releases) can be imported the same way, without steps 1 to 5.

## 7 Ink

Two commands for one segment. `layers` is ours and has the geometry of villa's `vc_render_tifxyz`: one pixel per voxel of the scan level (here level 2 = 9.6 µm, which the 9 µm ink models expect), 28 layers one voxel apart, the
sheet in the middle. The second command is villa's, started in its folder `vesuvius/`. One winding to try it with: [PHerc0139_w044_v1.3.zip](https://github.com/TAUIL-Abd-Elilah/spiral-fit-repair/releases/download/v1.3/PHerc0139_w044_v1.3.zip) (34 MB).

```
python -m spiralrepair layers PHerc0139_w044 w044_9um.zarr --part 5863 2695 1024 1280 \
    --ct https://vesuvius-challenge-open-data.s3.us-east-1.amazonaws.com/PHerc0139/volumes/20260102150214-2.399um-0.2m-78keV-masked.zarr/2
uv run --extra models python -m vesuvius.ink_detection.inference.infer w044_9um.zarr argus-v3.pth w044_ink.tif --overlap 0.5 --blend-mode hann --direction both
```

For this part (10 × 12 mm) the first command took us 40 to 80 seconds (it waits for the download) and the second 20 to 30 seconds per direction, on the processor (add `--device cpu` when there is no graphics card). Leave `--part` out for the whole winding: that is 95 times as
much. `w044_ink_reverse.tif` then shows this:

![The layers of the scan around a sheet of PHerc0139, and what an ink model sees in them](../images/path_ink.jpg)

The model is [Argus V3](https://huggingface.co/ruiconte/argus-v3) by ruiconte (MIT), not ours. **It was trained on parts of this scroll, so this is known writing, not a new reading.** Which direction is right depends on the model: Argus V3
wants the outer layer first (`reverse`), so look at both. When you show an ink map, say which model made it and whether it knew the scroll.

villa's own tool for the first step is `vc_render_tifxyz` (`--group-idx 2 --scale 1 --num-slices 28`, see its [ink tutorial](https://scrollprize.org/tutorial5)). We have not run it.

## All steps with one command

[`scan_to_ink.py`](../scan_to_ink.py) does steps 2 to 5 for one window of a scroll and, when you name an ink model, step 7 for one winding:

```
python scan_to_ink.py PHerc1451 --z 9000 12000 --villa path/to/villa --work runs/1451
python scan_to_ink.py PHerc0139 --z 5400 6000 --villa path/to/villa --work runs/0139 --steps 3000 --ink argus-v3.pth --winding 44
```

It downloads the public inputs, starts villa's programs and ours one after the other, and keeps everything in the work folder. A step whose result is there is skipped, so a run that was stopped goes on with the same command. Before the
fit it checks [which way the scroll is wound](#2-evidence-for-the-fit) and stops when the settings say something else. `--until tracks` (or another step) stops early, `python scan_to_ink.py --help` lists the rest.

- **You need** a villa checkout of 18 December 2026 or later in whose `spiral-fitting` folder the fit runs ([villa's tutorial](https://scrollprize.org/tutorial_spiral)); start the script in [villa's environment with our packages in it](../README.md#two-ways-to-use-it). Also its import tool `vc_object_ingest`, git, a graphics card with 9 GB free and
  32 GB of memory (the winding model alone took 11 of them). A window of 600 slices left 5 GB on the disk; plan with 20 for 3,000 slices.
  Our test used villa 3f7e0de5 for the tracks, the fit and the ink, and villa 4aedfb2 for the winding model (`--villa-wsm`). Villa moved the winding model's code on 31 December; with a newer checkout the script fetches 4aedfb2 for this step by itself.
- **Scrolls:** PHerc0139 and PHerc1451. PHercParis4 (Scroll 1) is set up but not tested yet. For another one, copy an entry of `scrolls.json` in [fibre-fit](https://github.com/TAUIL-Abd-Elilah/fibre-fit) and add its surface prediction at the
  top of the script.
- **Tested** from an empty folder with a fresh clone, on Windows only, with the second command above. The graphics card did a fit and an ink map at the same time:

| Step | Time |
|---|---|
| public inputs | 5 min |
| copy of the predicted surface (0.5 GB), tracks | 5 min |
| winding model along the rays | 61 min |
| store for the fit, winding direction | 6 min |
| fit, 3,000 steps | 15 min |
| repair, one flat segment per winding | 18 min, 11 of them reading the scan over the network |
| layers and ink of winding 44 | 4 min |

The short fit has 72 windings at the outside, the solve finds 75. Result: 101 segments, 394 cm². Of the length of the 136 hand-traced fibres in these slices, 26.0 % stays on one winding in the fit and 46.2 % after the repair. We had read
these fibres before, so this shows that the script works; the [tests](test.md) are elsewhere.

The same command again on 29 December, from a fresh clone of that day's code and with nothing else on the graphics card: 64 minutes in all, 38 of them for the winding model, 5 for the fit and 9 for the repair. 105 segments, 404 cm².

It reads the surface prediction only once. villa's `extract_surface_tracks.py` reads every block of it about 20 times, which over the network took us 45 minutes for these 600 slices. With a copy on the disk and two processes it takes 3, and the
tracks are the same to the last byte (compared on 48 slices). So also without this script: copy the slices first, or use link21215's pull request [villa#3151](https://github.com/ScrollPrize/villa/pull/3151) of the same day, with which villa's
tool reads each block once by itself.
