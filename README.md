# spiral-fit-repair

[![quick start](https://github.com/TAUIL-Abd-Elilah/spiral-fit-repair/actions/workflows/quick-start.yml/badge.svg)](https://github.com/TAUIL-Abd-Elilah/spiral-fit-repair/actions/workflows/quick-start.yml)

**Repairs the villa spiral fit you already have.** Where the sheets of a scroll are pressed together, the fit loses windings. This tool finds most of them again, moves the sheets onto the papyrus
and writes one flat segment per winding for VC3D. Two commands, on the inputs your fit already has: no training, no labels, no hand work.

![Left villa's fit, right the same fit repaired. Above a cut through the scan with 6 and 9 windings on a line, below a line of writing](images/before_after.jpg)

<sub>PHerc0139. The two places were chosen because the difference is large. [All 35 places with writing](images/letters_all.jpg) and [nine places picked by a rule](docs/side_by_side.md), five of them better on villa's fit, show the usual case. The ink model is a public one, and this is not a new reading.</sub>

| What do you want to do? | |
|---|---|
| **See it work** | [Try it in 7 minutes](#try-it-in-7-minutes): one download of 78 MB, no graphics card |
| **Repair your own fit** | [Two commands](#two-ways-to-use-it) |
| **Use a whole scroll now** | PHerc1451 (69 windings, 4,861 cm²) **and all of PHerc0139** (116 windings, 15,266 cm²): [look at them in the browser](https://tauil-abd-elilah.github.io/spiral-fit-repair/), [download](https://github.com/TAUIL-Abd-Elilah/spiral-fit-repair/releases), [open in VC3D](#open-a-whole-scroll-in-vc3d) |
| **Go on from the team's segments of PHerc0139** | [The next five windings](docs/start_PHerc0139.md), with a map of where to check first |
| **Label the windings of a cube** | [Six ready cubes, 512³](docs/cubes.md), the sheets numbered through all slices, and one command for any other cube |
| **Give villa's fit better input** | [Rays with corrected winding numbers](#better-input-for-villas-own-fit) for both scrolls, or one command for another scroll |
| **Measure an unroll,** made with any tool | [The scorer](#two-ways-to-use-it), on hand-traced fibres |
| **Test a winding model** | [34,412 places](winding_test/) on three scrolls, the number of windings taken from the team's segments, with readers for the team's models v1 to v4 and a scorer. [All four are compared there](winding_test/README.md#the-teams-four-versions): v4 of 31 December makes 21 % fewer errors than v3 on PHerc0172, on Scroll 1 the two are not told apart |
| **Test a tracer** | [11,006 places](https://tauil-abd-elilah.github.io/spiral-fit-repair/places/all/) where two unrolls of a scroll go to different sheets |

**Eight other projects use these results.** Their unrolls are their own work, not repaired by this tool.

- **The scorer.** AndreasHad04 measures four unrolled scrolls with it ([PHerc1451](https://github.com/AndreasHad04/voluta-pherc1451/blob/main/NOTES.md#how-i-measured), [PHerc0139](https://github.com/AndreasHad04/pherc139-unrolled/blob/main/NOTES.md#how-i-measured), [Scroll 1](https://github.com/AndreasHad04/voluta-paris4/blob/main/NOTES.md#how-i-measured), [PHercMANB](https://github.com/AndreasHad04/voluta-phercmanb#how-good-is-it)).
  It helped them: on PHerc0139 it shows how much better version 1.1 of their unroll is than 1.0 (50.9 % instead of 43.1 % of the fibre length in one window, 54.2 % instead of 46.2 % in another), and with its functions they found [how high up the wrong numbers reach](https://github.com/AndreasHad04/voluta-paris4/blob/main/NOTES.md#the-lower-part-of-the-scroll) on the outer turns of their Scroll 1, and cut those parts off.
  [DETOUR](https://github.com/let-the-dreamers-rise/detour/blob/main/docs/results.md#along-fibres-that-people-traced-by-hand) by let-the-dreamers-rise ran it on its unroll of the whole PHerc0139, [pelurus](https://github.com/neimasilk/pelurus/blob/main/evaluation/README.md) by neimasilk on four scrolls, next to our published fits,
  and [RectoBridge](https://github.com/sqa2022/rectobridge/blob/main/RIM.md#how-much-fibre-stays-on-one-winding) by sqa2022 on its repaired surfaces of two scrolls. [sheetwalk](https://github.com/musicowololo-source/sheetwalk#how-right-is-it) shows our measurements on its page.
- **Our unroll of PHerc0139.** [jury](https://github.com/RaduGoga/jury) by RaduGoga joins it with three other unrolls into one winding count.
- **The lists of places.** [OneSheet](https://github.com/praysimanjuntak/onesheet/blob/main/docs/unwrapping.md#a-referee-between-two-unrollings) by praysimanjuntak, [papyrus-ridge-tracer](https://github.com/waleed2247/papyrus-ridge-tracer/tree/main/continuation/contact139/branch_review) by AnonymousCat and RectoBridge test their tools on them.
  AnonymousCat also has [review tools](https://github.com/waleed2247/papyrus-ridge-tracer/tree/main/continuation/patch_fill/neighbours/fieldkit) for the 197 places to check of our [start pack](docs/start_PHerc0139.md) and [repaired six of its places](https://github.com/waleed2247/papyrus-ridge-tracer/tree/main/trials/PHerc139-six): three are clearly better than ours, two need more work and one has to be drawn again.

**It makes winding constraints automatically,** one of the challenge's [open problems](https://scrollprize.org/open_problems/winding_annotations). The crossings of the team's winding model partly contradict each other. This tool solves them, together with surface tracks and
automatic fibre traces, into one numbering for the whole height of a scroll, and every segment comes with a map of the evidence behind it. The team's own [fibre pipeline](https://github.com/ScrollPrize/villa/blob/main/vesuvius/docs/wgraph-unwrap-pipeline.md), in villa since 29 December, numbers the traced fibres of a whole scan; this tool starts from a fit you already have and ends with flat segments ([how they differ](docs/related.md)).

## The whole path

From the scan to the ink: which parts are ours, which are not, and what to run.

| | Step | Whose | Command |
|---|---|---|---|
| 1 | **Scan** and surface prediction | Vesuvius Challenge | nothing to run, it is [public data](https://scrollprize.org/data) |
| 2 | **Evidence for the fit:** surface tracks | villa | `python extract_surface_tracks.py --predictions SURFACE.zarr/0 --out NAME.dbm --z-min 9000 --z-max 12000` |
| | crossings of the winding model along rays | model: the team<br>recipe: LynnHenry's S4<br>script: ours | `python -m kfit.winding PHerc1451 WORK --data DATA --villa-wsm path/to/villa` in [fibre-fit](https://github.com/TAUIL-Abd-Elilah/fibre-fit) |
| 3 | **Spiral fit** | villa | `python fit_spiral.py --inputs inputs.json --object-store SCROLL.vcobj` |
| 4 | **Repair:** find the lost windings, move the sheets onto the papyrus | **ours** | `python -m spiralrepair init checkpoint_fitted.ckpt NAME.dbm path/to/villa my_job.json`<br>`python -m spiralrepair run my_job.json` |
| 5 | **Flat segments:** one per winding, for the whole scroll, with a picture of each | **ours**, in villa's tifxyz format | written by `run`; windows put together with `python -m spiralrepair join`, `export` and `pictures` |
| 6 | **VC3D** | villa | `vc_object_ingest --db SCROLL.vcobj --surface SEGMENTS …` |
| 7 | **Ink** | sampling **ours**; then villa's code, ink models of the team and others | `python -m spiralrepair layers …`, then `python -m vesuvius.ink_detection.inference.infer …` |

**All steps with one command,** for one window of a scroll ([what it needs, and a test from an empty folder](docs/path.md#all-steps-with-one-command)):

```
python scan_to_ink.py PHerc1451 --z 9000 12000 --villa path/to/villa --work runs/1451
```

Every command in full, what goes in, what comes out and how long it takes: [docs/path.md](docs/path.md). Between 2 and 3 two commands of ours can help: `direction` says
[which way the scroll is wound](docs/path.md#2-evidence-for-the-fit), and `rays` corrects the winding numbers, so that villa's own fit starts with [better input](#better-input-for-villas-own-fit).

## How it compares

One program reads all four unrolls the same way. Higher is better.

| | villa's fit | **villa's fit + repair** | sheetwalk | AndreasHad04 |
|---|---|---|---|---|
| **Is the number of windings right?** Share with the right count | | | | |
| PHerc0139, lines across 17 windings between two of the team's segments ★ | 4.6 % | **95.5 %** | 92.5 % | – |
| Scroll 1, 319 steps from one sheet to another that people counted ★ | 61.4 % | **77.4 %** | 88.1 % | 79.9 % |
| **Does a fibre stay on one winding?** Share of the length of hand-traced fibres within a quarter of a winding | | | | |
| PHerc1451, most of the scroll (27.0 m) | 33.1 % | **38.4 %** | 37.1 % | 46.1 % |
| PHerc1451, newest fibres (2.2 m) | 40.9 % | **49.7 %** | 42.2 % | 56.8 % |
| PHerc0139, most of the scroll ★ (34.8 m) | 31.5 % | **39.6 %** | 46.1 % | 49.6 % |
| PHerc0139, newest fibres (2.5 m) | 38.6 % | **50.1 %** | 50.5 % | 50.2 % |
| PHercMANB, one window ★ (4.7 m) | 54.8 % | **55.6 %** | 58.4 % | – |
| Scroll 1 (PHercParis4), one window ★ (11.5 m) | 33.5 % | **41.0 %** | 42.3 % | 50.4 % |

★ Clean test: the rule was written down first, we had never opened these fibres or segments before, and they were read once. The other rows are second looks; nothing was tuned on them. –: not measured.
[sheetwalk](https://github.com/musicowololo-source/sheetwalk) and AndreasHad04's unrolls ([PHerc1451](https://github.com/AndreasHad04/voluta-pherc1451), [PHerc0139](https://github.com/AndreasHad04/pherc139-unrolled)) are public unrolls by other authors, made without a villa fit.

**The same papyrus on four unrolls,** 15 × 15 mm at nine places of three scrolls. A rule picked the places where villa's fit and the repair lie on different sheets, and all nine are shown. The number is the share of a hand-traced fibre that stays on one winding: the repair keeps more than villa's fit at 4 places and less at 5, and one of the two new unrolls is ahead of it at 8. After the repair the sheets run through fewer gaps (black), because its last step pulls them onto the papyrus.

![Nine places of three scrolls on four unrolls: villa's fit, villa's fit after the repair, sheetwalk and AndreasHad04](images/side_by_side.jpg)

One of them with the cut through the scan: PHerc0139, place 2, one of the two places where the repair gains much. Orange is the winding shown above, blue are its neighbours. The dashed line is the hand-traced fibre, pink where the unroll has moved on to another sheet. [All nine with their cuts](docs/side_by_side.md)

![PHerc0139, place 2: the surface laid flat and the cut through the scan on four unrolls](images/side/PHerc0139_2.jpg)

- **It is not the best unroll of these scrolls.** The other two build a new unroll. This tool takes the villa fit you have and gives it back with more of its windings right, ready for villa's tools.
- **Clean tests that did not pass:** on PHercMANB and PHerc0125 the repair brought no gain, on Scroll 1 it cut short pieces of writing, and it made the team's hand-guided fit worse. [Limits](#limits)
- **More input did not do it:** on one window of PHerc1451 villa's fit got no lost windings back from the team's automatic fibre traces, nor from half of the hand-traced fibres. Our corrected rays brought some back, the repair most. [The table](docs/details.md#how-it-compares)
- <a id="villas-fits-lose-windings"></a>**The error adds up on the way out:** at the outside villa's fit ends 6 to 11 windings short of sheetwalk's count on PHerc1451, the repair 1 to 4. [Every window and both scrolls](docs/details.md#villas-fits-lose-windings)
- **Where AndreasHad04's unroll and ours disagree,** they looked at 20 places picked by a rule: theirs stays on the sheet at 10, ours at 1, 9 are open. At 94 other places a hand-traced fibre leads to one of the two sheets: 51 times theirs, 43 times ours. praysimanjuntak [checked 78 of them](https://github.com/praysimanjuntak/onesheet/blob/main/docs/unwrapping.md#a-referee-between-two-unrollings): at 21 the scan shows a gap before the fibre, so they decide nothing; at the 28 cleanest it is 16 to 12. [Pictures](https://tauil-abd-elilah.github.io/spiral-fit-repair/places/)

[All rows, all unrolls and how it was measured](docs/test.md)

## Try it in 7 minutes

A small piece of PHerc1451 (600 slices, 5.8 mm). It needs Python 3.11 to 3.14 (OR-tools has no package for 3.15 yet) and one download of 78 MB, no villa and no graphics card:

```
git clone --depth 1 https://github.com/TAUIL-Abd-Elilah/spiral-fit-repair
cd spiral-fit-repair
pip install -r requirements.txt
python -m spiralrepair example
```

With [uv](https://docs.astral.sh/uv/), which villa uses too, the last two lines become one. It needs no environment and brings the right Python along:

```
uv run --python 3.13 --with-requirements requirements.txt python -m spiralrepair example
```

This is what should come out, with the segments for VC3D and a picture in the folder `example`:

```
                  on one winding    within 42 um   sheets on the line of the picture
villa's fit                35.6%           40.4%                                  18
fit + repair               40.1%           47.4%                                  21
```

It needs 2.4 GB of memory. Tested from an empty folder on Windows, Linux and a Mac ([times and details](docs/details.md#try-it-in-7-minutes)). An example, not a test: we looked at some of these fibres while we chose the settings.

## Two ways to use it

**1. Repair your own villa fit.** You need the checkpoint, the surface tracks and the villa checkout. villa's own code reads the checkpoint, so work in the environment in which your fit ran, and add our few packages to it once:

```
source path/to/villa/spiral-fitting/.venv/bin/activate    # Windows: path\to\villa\spiral-fitting\.venv\Scripts\activate
uv pip install -r requirements.txt                        # once, and again after a later `uv sync` in villa, which removes them
```

Then two commands:

```
python -m spiralrepair init checkpoint_fitted.ckpt tracks.dbm path/to/villa my_job.json
python -m spiralrepair run my_job.json                    # solve, sheets, snapping, tifxyz
```

Run in full on Windows. On Linux [villa's own environment with our packages in it](https://github.com/TAUIL-Abd-Elilah/spiral-fit-repair/actions/workflows/villa-linux.yml) passes our tests and reads a published fit as our PC does, to 0.001 of a winding (villa of 29 December).

The fit must be an automatic one that used rays of the winding model, for example from [LynnHenry's S4 recipe](https://huggingface.co/LynnHenry/s4-spiral-fit-PHerc0125). A 3 cm window needs about 9 GB of memory and 20 minutes with a graphics card, plus the download of the scan (23 GB).
If a result looks wrong, open an issue with the job file and what the tool printed. [All settings, memory and time](#run-it-on-a-whole-scroll)

**2. Score any unroll,** made with any tool, on the team's [hand-traced fibres](https://dl.ash2txt.org/other/annotators/fibers_db/):

```
python -m spiralrepair.score FIBRES.vcobj umbilicus.json 9000 12000 mine=path/to/my_segments other=path/to/other_segments
```

It says how much of the fibre length stays on one winding, and how much lies within 42 µm of the sheet. [What you need and what the numbers mean](docs/test.md#score-your-own-unroll)

## Run it on a whole scroll

Run the windows one after the other, then join them (`python -m spiralrepair join`) and export (`python -m spiralrepair export`). Everything but reading the fit runs on the CPU.
[Memory, time and settings](docs/details.md#run-it-on-a-whole-scroll) · [every entry of a job file, and how to make each input](docs/inputs.md)

## Better input for villa's own fit

`PHerc1451_rays_solved.zip` and `PHerc0139_rays_solved.zip` on the [release page](https://github.com/TAUIL-Abd-Elilah/spiral-fit-repair/releases) are the winding-model rays with solved numbers. Point `winding_inference` in your input manifest to them, add the four settings beside them and run
`fit_spiral.py` as usual. For another scroll: `python -m spiralrepair rays my_job.json better_input`, before any fit. In four windows this brought 40 to 70 % of the lost windings back, but the hand-traced fibres were followed clearly better in only one. [All numbers](docs/details.md#better-input-for-villas-own-fit)

## Open a whole scroll in VC3D

Make a project for the scan in VC3D, close it, unzip the segments from the [release page](https://github.com/TAUIL-Abd-Elilah/spiral-fit-repair/releases) and import them:

```
vc_object_ingest --db my_project.vcobj --author YOU --derive-uuids NAMESPACE --volume-uuid 20260319101107 --scale-factor 1 \
    --surface PHerc1451_segments_v1.3 --point-collections PHerc1451_winding_lines.json
```

`NAMESPACE` is any UUID. [Step by step, and for PHerc0139](docs/details.md#open-a-whole-scroll-in-vc3d) · [what is in a segment folder](docs/details.md#what-you-get)

**Ink map of all of PHerc0139:** [open it in the browser](https://tauil-abd-elilah.github.io/spiral-fit-repair/#s=PHerc0139_z00900-16250&x=114642&y=546&z=0.9&ink=1&v=13) and press *Ink map* to switch it on and off, or [download it](https://github.com/TAUIL-Abd-Elilah/spiral-fit-repair/releases), one picture per winding (`PHerc0139_ink_..._v1.3.zip`, two files). The ink model is not ours ([Argus V3](https://huggingface.co/ruiconte/argus-v3) by ruiconte) and it was trained on parts of this scroll, so this is not a new reading. It shows where the model sees ink on the repaired sheets; cracks and torn edges can turn dark too. Below are our windings 68 to 73, the first six outside the segments that the team has published (their last one, w059, is our w067; [until 26 December](docs/rows.md) we showed windings 60 to 65 here and wrongly said the same of them):

![Ink map on windings 68 to 73 of PHerc0139, 51 cm of the unrolled scroll: rows of writing](images/ink_PHerc0139.jpg)

Ten places with clear rows of writing, eight of them outside the published segments, picked by a rule and with every check: [docs/rows.md](docs/rows.md).

## How it works

Cut the evidence into short pieces, give every piece one unknown whole number (its winding), link pieces that must agree, and find the numbers that break the least evidence. That is a minimum-cost flow problem, solved to the proven optimum on the CPU.
The solution then moves the sheets of the fit, keeps them in order, and pulls them onto the papyrus. [In six steps](docs/details.md#how-it-works)

## Limits

- **PHerc0139 has wrong winding numbers on slices 10700–19200.** There it still counts too few windings. At the outside of slices 10700–13700, 13400–16400 and 16100–19200 it is 2, 6 and 11 numbers behind AndreasHad04's count and 5, 10 and 14 behind sheetwalk's (villa's fit: 19, 25 and 46, and 21, 28 and 46). The sheets themselves are there and can be opened, but do not rely on their numbers. Slices 16250–19200 are a separate set with numbers of their own.
- **Only for automatic fits.** The team's published fit of Scroll 1 was made with hand-traced fibres. The repair does not read them and made it worse: 65.0 → 41.7 % of their length within a quarter of a winding. The tool warns when a fit used such inputs.
- **It can cut short pieces of writing.** On 4,000 strokes of ink in Scroll 1, 0.5 to 6 mm across, villa's fit keeps 59.3 % within a quarter of a winding, the repaired fit 56.0 %.
- **One window on its own can still lose a winding.** Slices 5300–8300 of PHerc0139 alone count 34 windings where 35 are right. [Tied to the next window](docs/inputs.md#a-scroll-in-several-windows), as in our unroll, they count 35.
- **No gain on two of five scrolls:** PHercMANB, which is pressed very flat, and PHerc0125.
- **19 to 28 % of the fibre length was drawn by VC3D alone,** past the last point that a person set ([TurnLinks](https://github.com/marttibot/turnlinks/blob/main/docs/RESULTS.md) found this). The scorer counts it for every unroll alike. [Without these ends](docs/test.md#without-the-ends-that-nobody-set) every row goes up and the repair gains more: 39.8 → 47.3 % on most of PHerc1451, 34.9 → 44.9 % on most of PHerc0139.
- Most fibre length is still not on one winding, and in the crushed core the repair does not help.

[All limits](docs/details.md#limits) · [every test, also the failed ones](docs/test.md)

> **Correction (26 December, version 1.2).** The PHerc0139 numbers we showed before 25 December (36 → 46 %) were wrong: the tool misread the fit of scrolls that are wound the other way round.
> It is fixed, and this page shows only the new numbers ([what happened](docs/test.md#a-second-mistake-we-read-the-fit-of-pherc0139-wrongly)).

## Built on

[villa](https://github.com/ScrollPrize/villa) (spiral fit, surface tracks, fibre and surface predictions, winding surface model v3), the ray recipe of
LynnHenry's S4 (MIT) and OR-tools. Solving whole winding numbers exactly was done before us, by Matt Watts in
[lattice-unroll](https://github.com/mrwatts88/lattice-unroll), and [vc-fold-repair](https://github.com/matticusfinch/vc-fold-repair) by matticusfinch already moved
the sheets of finished villa fits in folded parts, without changing their numbers. What is different here: it starts from the villa fit you have and gives it back repaired,
it solves rays, tracks, fibre traces and the fit together, and it is tested on hand-traced fibres. [Related work, tool by tool](docs/related.md).

MIT licence for the code. The segments, pictures and input files on the release page are made from the scans and data of the
[Vesuvius Challenge](https://scrollprize.org/data) and stay under their licence, CC BY-NC 4.0.

Generated with help of [Claude Code](https://claude.com/claude-code) under my direction.
