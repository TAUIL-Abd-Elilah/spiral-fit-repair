# spiral-fit-repair

[![quick start](https://github.com/TAUIL-Abd-Elilah/spiral-fit-repair/actions/workflows/quick-start.yml/badge.svg)](https://github.com/TAUIL-Abd-Elilah/spiral-fit-repair/actions/workflows/quick-start.yml)

**Repairs the villa spiral fit you already have.** Where the sheets of a scroll are pressed together, the fit loses windings. This tool finds most of
them again, moves the sheets onto the papyrus and writes one flat segment per winding for VC3D. It works on the inputs your fit already has: no training,
no labels, no hand work.

**It makes winding constraints automatically.** The challenge's page on [winding constraints](https://scrollprize.org/open_problems/winding_annotations) asks for constraints that are accurate, fast, easy to check and usable by the
spiral fit. The crossings of the team's winding model partly contradict each other. This tool solves them, together with surface tracks and automatic fibre traces, into one numbering for the whole height of a scroll, and every segment
comes with a map of the evidence behind it. The numbers can also [go back into villa's own fit](#better-input-for-villas-own-fit).
The team's own [vc_wgraph](https://github.com/ScrollPrize/villa/blob/main/vesuvius/docs/wgraph-quickstart.md) solves windings for the traced fibres of a whole scan; this tool starts from a fit you already have ([how they differ](docs/related.md)).

- **[Repair your own fit](#two-ways-to-use-it):** two commands. Or [try it first](#try-it-in-7-minutes), in 7 minutes.
- **Two whole scrolls, ready to open in VC3D:** PHerc1451 (69 windings, 12.6 cm tall, 4,861 cm²) **and all of PHerc0139** (116 windings, 17.6 cm tall, 15,266 cm²).
  [Look at them in the browser](https://tauil-abd-elilah.github.io/spiral-fit-repair/) · [download the segments and pictures](https://github.com/TAUIL-Abd-Elilah/spiral-fit-repair/releases) · [how to open them](#open-a-whole-scroll-in-vc3d).
  [jury](https://github.com/RaduGoga/jury) by RaduGoga joins our PHerc0139 with three other unrolls into one winding count.
- **[Score any unroll](#two-ways-to-use-it),** made with any tool, on hand-traced fibres. Two other projects publish numbers from this scorer:
  [AndreasHad04](https://github.com/AndreasHad04/voluta-pherc1451) and [sheetwalk](https://github.com/musicowololo-source/sheetwalk#how-right-is-it).
- **[Places to test a tracer on](https://tauil-abd-elilah.github.io/spiral-fit-repair/places/all/):** 11,006 places in the scans where two unrolls of a scroll go to different sheets.
  Two other projects use them: [OneSheet](https://github.com/praysimanjuntak/onesheet/blob/main/docs/unwrapping.md#a-referee-between-two-unrollings) by praysimanjuntak tests its sheet follower on 120 of them, and [papyrus-ridge-tracer](https://github.com/waleed2247/papyrus-ridge-tracer/tree/main/continuation/contact139/branch_review) by AnonymousCat turns 100 of them into a page that shows an unwrapper where to look first.

| PHerc0139, slices 900–16250: 116 windings, 9.9 m | PHerc1451: 69 windings, 3.7 m |
|---|---|
| ![PHerc0139 unrolled, windings side by side, outermost first](images/PHerc0139_whole.jpg) | ![PHerc1451 unrolled, windings side by side, outermost first](images/PHerc1451_whole.jpg) |

Every winding is laid flat on its own. At the black seams one winding ends and the next begins.


**Ink map of all of PHerc0139:** [open it in the browser](https://tauil-abd-elilah.github.io/spiral-fit-repair/#s=PHerc0139_z00900-16250&x=114642&y=546&z=0.9&ink=1&v=13) and press *Ink map* to switch it on and off, or [download it](https://github.com/TAUIL-Abd-Elilah/spiral-fit-repair/releases), one picture per winding (`PHerc0139_ink_..._v1.3.zip`, two files). The ink model is not ours ([Argus V3](https://huggingface.co/ruiconte/argus-v3) by ruiconte) and it was trained on parts of this scroll, so this is not a new reading. It shows where the model sees ink on the repaired sheets; cracks and torn edges can turn dark too. Below are our windings 68 to 73, the first six outside the segments that the team has published (their last one, w059, is our w067; [until 26 December](docs/rows.md) we showed windings 60 to 65 here and wrongly said the same of them):

![Ink map on windings 68 to 73 of PHerc0139, 51 cm of the unrolled scroll: rows of writing](images/ink_PHerc0139.jpg)

Ten places with clear rows of writing, eight of them outside the published segments, picked by a rule and with every check: [docs/rows.md](docs/rows.md).

> **Known fault: PHerc0139 still has wrong winding numbers on slices 10700–19200.** There it still counts too few windings. At the outside of slices 10700–13700, 13400–16400 and 16100–19200 it is 2, 6 and 11 numbers behind AndreasHad04's count and 5, 10 and 14 behind sheetwalk's
> (villa's fit: 19, 25 and 46, and 21, 28 and 46). The sheets themselves are there and can be opened, but do not rely on their numbers. Slices 16250–19200 are a separate set with numbers of their own.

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

★ Clean test: the rule was written down first, we had never opened these fibres or segments before, and they were read once. The other rows are second looks, because version 1.1 was
scored on the same fibres before; nothing was tuned on them. [sheetwalk](https://github.com/musicowololo-source/sheetwalk) and AndreasHad04's unrolls
([PHerc1451](https://github.com/AndreasHad04/voluta-pherc1451), [PHerc0139](https://github.com/AndreasHad04/pherc139-unrolled)) are public unrolls by other authors, made without a villa fit.
AndreasHad04 used the hand fibres of PHerc0139 to choose between settings, as he writes. Clean tests that did not pass: on [PHercMANB](docs/test.md#a-third-scroll) and on [PHerc0125](#limits)
the repair brought no gain; on [Scroll 1](docs/test.md#scroll-1) it cut short pieces of writing, and it made the team's hand-guided fit worse. –: not measured. [All rows and all unrolls](docs/test.md#all-rows).

**It is not the best unroll of these scrolls.** The other two build a new unroll. This tool takes the villa fit you have and gives it back with more of its windings right, ready for villa's tools.

**Which input brings lost windings back?** We gave villa's own fit the team's fibre traces, hand-traced fibres or our rays. One window of PHerc1451 (slices 9000–12000), one fit each, same seed, villa's code unchanged:

| Input of villa's fit | windings short at the outside | hand-traced fibres on one winding |
|---|---|---|
| usual: winding model v3, surface tracks | 7.8 | 34.9 % |
| usual + 296 traces of the team's automatic fibre follower (10 m) | 8.2 | 35.1 % |
| usual + half of the team's hand-traced fibres | 7.9 | 36.8 % |
| our corrected rays in place of the model's | 4.8 | 35.1 % |
| *for comparison: the usual fit after our repair* | 1.6 | 39.7 % |

Only our rays bring more than one winding back. On the hand-traced fibres neither our rays (+0.3 points, 95 % range −0.8 to 1.4) nor the follower's traces (+0.3 points, 95 % range −1.0 to 1.5) are clearly better than the usual input. Windings short: compared with sheetwalk's count, at its winding 72. Hand-traced fibres: 290 of them, 10.6 m, the share of their length within a quarter of a winding; in the third row every fibre is scored in a fit that had not read it. Within half a winding it is 61.1 % for the third row and 59.7 % for the repair, no clear difference. [All numbers](docs/test.md#compared-with-the-teams-own-inputs).

**Side by side.** The same 15 × 15 mm of papyrus on all four unrolls, at nine places where villa's fit and the repair lie on different sheets. A rule picked the places, and all nine are shown.
The number is the share of a hand-traced fibre that stays on one winding.

![Nine places of three scrolls on four unrolls: villa's fit, villa's fit after the repair, sheetwalk and AndreasHad04](images/side_by_side.jpg)

The repair keeps more of the fibre than villa's fit at 4 places and less at 5, and one of the two new unrolls is ahead of it at 8. After the repair the sheets run through fewer gaps (black), because its last step pulls them onto the papyrus.
[All nine with the cuts through the scan, and how they were picked](docs/side_by_side.md).

**Where AndreasHad04's unroll and ours disagree,** his looks right more often, but hand-traced fibres call it about even. A rule picked 20 such places of PHerc1451. He looked at all of them in the scan: his unroll stays on the sheet at 10 places, ours at 1, 9 are open.
At all 1,195 such places we also asked a third unroll, sheetwalk's: it goes his way at 559, ours at 291, and can't tell at 345.
At 94 places of PHerc1451 and PHerc0139 a fibre that people traced runs from the common point to one of the two sheets: 51 times to his, 43 times to ours.
[The pictures](https://tauil-abd-elilah.github.io/spiral-fit-repair/places/), [all answers](docs/places_PHerc1451.md#results), and [all other places where the two differ](https://tauil-abd-elilah.github.io/spiral-fit-repair/places/all/), for both scrolls.

## Try it in 7 minutes

A small piece of PHerc1451 (600 slices, 5.8 mm). It needs Python and one download of 78 MB, no villa and no graphics card:

```
git clone --depth 1 https://github.com/TAUIL-Abd-Elilah/spiral-fit-repair
cd spiral-fit-repair
pip install -r requirements.txt
python -m spiralrepair example
```

We tested this in an empty folder with a fresh Python 3.13 on Windows: 25 seconds to clone, 113 to install, 267 for the example with its download, 2.4 GB of memory. GitHub runs the same lines on [Linux and Windows](https://github.com/TAUIL-Abd-Elilah/spiral-fit-repair/actions/workflows/quick-start.yml) whenever the code changes. On [a Mac](https://github.com/TAUIL-Abd-Elilah/spiral-fit-repair/actions/runs/51938697913) they passed on 26 December. This is what should come out:

```
                  on one winding    within 42 um   sheets on the line of the picture
villa's fit                35.6%           40.4%                                  18
fit + repair               40.1%           47.4%                                  21
```

*On one winding* is the share of the length of 148 hand-traced fibres that stays on one winding. The repair does not read these fibres, but we looked at some of them while we chose its settings, so this is an example and not a test. The folder `example` then holds
the segments for VC3D and this picture:

![A cut through PHerc1451 with the sheets of villa's fit on the left and of the repaired fit on the right](images/example.jpg)

Left villa's fit, right the repaired fit. Between the same two edges the fit has 18 sheets and the repair 21. The example leaves out the last step, which pulls the sheets
onto the papyrus, because that step reads the scan.

## Two ways to use it

**1. Repair your own villa fit.** You need the checkpoint, the surface tracks and a villa checkout:

```
python -m spiralrepair init checkpoint_fitted.ckpt tracks.dbm path/to/villa my_job.json
python -m spiralrepair run my_job.json                    # solve, sheets, snapping, tifxyz
```

`init` reads the rest from the checkpoint. The fit must have used rays of the winding model (step 2 above, for example
[LynnHenry's S4 recipe](https://huggingface.co/LynnHenry/s4-spiral-fit-PHerc0125)). Use it on automatic fits: hand-traced fibres and checked
patches that went into a fit are not read, and what they brought [can get lost](docs/test.md#scroll-1). If a result looks wrong, open an issue with the job file and what the tool
printed. [Memory, time and all settings](#run-it-on-a-whole-scroll).

**2. Score any unroll,** made with any tool. Give it the tifxyz segments, one folder per winding, and hand-traced fibres. It says how much of the fibre length stays on one
winding, and how much lies within 42 µm of the sheet:

```
python -m spiralrepair.score FIBRES.vcobj umbilicus.json 9000 12000 mine=path/to/my_segments other=path/to/other_segments
```

The fibres are the team's, [on the data server](https://dl.ash2txt.org/other/annotators/fibers_db/), the umbilicus files lie in [umbilicus/](umbilicus). Try it on the result of the example:
`python -m spiralrepair.score example/hand_fibres.npz umbilicus/PHerc1451.json 10200 10800 mine=example/work/segments`. [What you need and what the numbers mean](docs/test.md#score-your-own-unroll).

AndreasHad04 scores his unrolls of [PHerc1451](https://github.com/AndreasHad04/voluta-pherc1451),
[PHerc0139](https://github.com/AndreasHad04/pherc139-unrolled) and [Paris 4](https://github.com/AndreasHad04/voluta-paris4) this way. He uses the scorer, not the repair: his unrolls are his own work.
[sheetwalk](https://github.com/musicowololo-source/sheetwalk#how-right-is-it) shows our measurements of its windings on its own page.

> **Correction (26 December, version 1.2).** The PHerc0139 numbers we showed before 25 December (36 → 46 %) were wrong: the tool misread the fit of
> scrolls that are wound the other way round. It is fixed, every window has been solved and measured again, and this page shows only the new numbers
> ([what happened](docs/test.md#a-second-mistake-we-read-the-fit-of-pherc0139-wrongly)).

## villa's fits lose windings

![How far the winding numbers of villa's fit and of the repaired fit drift away from sheetwalk's, from the centre outwards](images/drift.png)

**Whichever count you compare with: villa's fit loses windings on the way out, and the repair brings most of them back.** Difference at the outermost winding, smallest to largest over the 3 cm windows of a scroll (− = too few):

| Winding numbers at the outside | compared with | villa's fit | **fit + repair** |
|---|---|---|---|
| PHerc1451, all five windows | sheetwalk's count | −6 to −11 | **−1 to −4** |
|  | AndreasHad04's count | −8 to −12 | **0 to −5** |
| PHerc0139, slices 900–11000 | sheetwalk's count | −15 to −25 | **−4 to +2** |
|  | AndreasHad04's count | −11 to −23 | **0 to +5** |
| PHerc0139, slices 900–8300 | jury's joined count | −13 to −23 | **0 to +1** |
| PHerc0139, slices 10700–19200 | sheetwalk's count | −21 to −46 | **−5 to −14** |
|  | AndreasHad04's count | −19 to −46 | **−2 to −11** |

[sheetwalk](https://github.com/musicowololo-source/sheetwalk) is made without a spiral fit and without the winding model. AndreasHad04's unrolls ([PHerc1451](https://github.com/AndreasHad04/voluta-pherc1451), [PHerc0139](https://github.com/AndreasHad04/pherc139-unrolled))
use no villa fit either, but the same winding model as ours. [jury](https://github.com/RaduGoga/jury) by RaduGoga joins four published counts of PHerc0139 into one; our unroll is one of the four, villa's fit is not.

**How far you can trust the numbers.** On PHerc1451 sheetwalk and AndreasHad04 agree all the way out, so the 1 to 4 windings we are behind there are most likely our mistake. On slices 900–11000 of PHerc0139 sheetwalk's, AndreasHad04's and our numbers are the same up to our winding 72.
Further out they drift apart: against jury's joined count our numbers run up to 3 too high and sheetwalk's up to 4. As far as we know nobody has counted these windings by hand, so do not rely on a number beyond winding 72. [Every window](docs/test.md#which-count-is-right)

Our winding numbers on PHerc0139 are mostly 8 or 9 higher than the names of the team's segments, which begin at other angles than ours: most of their w059 is our w067 ([segment by segment](docs/names_PHerc0139.csv); [how the numbers of all projects relate](docs/test.md#which-count-is-right)).

Place by place, the repaired unroll and sheetwalk are at most one winding apart on 89 % of PHerc1451 (slices 9000–12000) and 94 % of PHerc0139 (slices 900–5600), villa's fit on 24 % and 25 %. (The curve of PHerc0139 is from slices 8000–11000, where sheetwalk's count helped us to choose one setting. PHerc1451 is independent.)

**The team's own segments say the same.** We drew lines outwards from one published segment of PHerc0139 to another and counted the windings
that each unroll has on the way:

| PHerc0139 | windings on the segments | villa's fit | **fit + repair** | sheetwalk |
|---|---|---|---|---|
| w023 to w040, slices 1860–5300 ★ | 17 | 15 (4.6 %) | **17 (95.5 %)** | 17 (92.5 %) |
| w023 to w059, slices 5320–7480 | 35 | 32 (0.0 %) | **35 (90.7 %)** | 35 (90.9 %) |

Windings on a typical line and, in brackets, the share of lines with exactly the right number. ★ Clean test: written down first, run once.
[Every height and stretch](docs/test.md#counting-windings).

![A cut through PHerc0139 where the sheets are pressed together, with the sheets of three unrolls](images/lost_windings.jpg)

One such place (slice 6400, 4 mm wide). On the dashed line the team's segments have 9 windings, villa's fit 6, the repaired fit 9.

Where a scroll is crushed the sheets touch, and two sheets look like one. A fit follows the majority of this evidence and closes the gap.
The repair solves all winding numbers of a window at once, takes a missed sheet for the more likely mistake, and trusts the evidence
less the closer the sheets lie. So the places where the sheets can be told apart decide how many there are.

## Does the repair help?

A papyrus fibre lies in one sheet, so a correct unroll keeps all of it on one winding. We test on hand-traced fibres that no step has used:

![Windings each unroll drifts away from the four longest held-out fibres of PHerc0139](images/fibres_PHerc0139.png)

The four longest held-out fibres of PHerc0139, whatever they show ([the same for PHerc1451](images/fibres_PHerc1451.png)). A flat line in the grey band:
the unroll stays on the fibre's sheet. A jump of one winding: it has changed to a neighbouring sheet. The share of the length that stays within a quarter
of a winding is in [the table above](#how-it-compares).

- **Against the fit it starts from**, the repair helps on both scrolls it was built on: PHerc0139 +8.0 points, 95 % range 6.5 to 9.6, PHerc1451 +5.3 points, 95 % range 3.9 to 6.8.
- **On PHercMANB, which is pressed much flatter, it cannot be shown to help** at a quarter of a winding (+0.8 points, 95 % range -1.1 to 2.6). Within 42 µm of the fibre's own sheet it is 56.8 % against 51.5 %. Version 1.0 even made that scroll worse; [what went wrong and what we changed](docs/test.md#a-third-scroll).
- **On Scroll 1, which we had never used before, it helps** (+7.5 points, 95 % range 5.1 to 9.7). On the team's own fit of that scroll, which people guided by hand, it does harm: [use it on automatic fits only](#limits). [Details](docs/test.md#scroll-1).
- [Every number, and how it was measured](docs/test.md). One scorer reads all unrolls the same way (`python -m spiralrepair.score`).

![One place of PHerc0139 on the team's segment, on villa's fit and on the repaired fit](images/letters_w056.jpg)

**Lines of writing stay on one sheet better.** 6 cm of PHerc0139 as one public ink model shows it on three surfaces. Pink: the surface lies on another sheet than the team's segment.
Halfway along this line villa's fit changes to another sheet; the repaired fit follows the line. We chose this place because the difference is large. [Here are all 35 places](images/letters_all.jpg), good and bad,
one per segment, fixed by the team's own ink map before we had made any: on average one winding of the fit lies on the team's sheet over 60 % of a place, one of the repaired fit over 75 % (better in 25 places, worse in two, about the same in 8).
The repair keeps 3.8 points more of the writing together than the fit alone (95 % range 1.7 to 6.3, whole segments drawn again). The team's own segments stay well ahead; the letters counted are the ones found on them. [How we counted](docs/test.md#lines-of-writing). It is not a new reading.

## Rows of writing

A rule written down first picked the ten places from our winding 60 outward where the ink map has the clearest rows. Eight of them lie outside the segments that the team has published, two on the team's w058 and w059. Six of the ten, five of them outside, passed all three checks: an ink model that has never seen this scroll shows the same rows, the marks lie on fibres and cracks no more often than known letters do, and nothing is mirrored. It is not a new reading: AndreasHad04's ink pictures show these places too and came out first, and as far as we know nobody has read them. **[All ten places and checks](docs/rows.md)**

![Winding 92 of PHerc0139, slices 3120–6248: the scan, two ink models on our sheet, and AndreasHad04's picture of the same place](images/rows/rows_01_w092.jpg)

<sub>Our winding 92 (outside the published segments), slices 3120–6248, 40 × 30 mm. Ink models: [Argus V3](https://huggingface.co/ruiconte/argus-v3) (trained on parts of this scroll), [TequilaYuen's models](https://huggingface.co/TequilaYuen/vesuvius-ink-9um-cross-scroll) (never saw this scroll), Studio by Priyank Aranke in [AndreasHad04's picture](https://github.com/AndreasHad04/pherc139-unrolled) (CC BY-NC 4.0).</sub>

## Run it on a whole scroll

Run the windows one after the other, then join them (`python -m spiralrepair join`) and export (`python -m spiralrepair export`).
[docs/inputs.md](docs/inputs.md) explains every entry of a job file and how to make each input. The release holds the inputs of all our windows, for example
`python -m spiralrepair run jobs/PHerc1451_z09000.json`, so every number here can be made again without a GPU, except for the fits themselves.

- **Memory and time:** about 9 GB of RAM for a 3 cm window of PHerc1451 (10 GB for PHerc0139). Everything runs on the CPU except for reading the fit through
  villa's own code, which uses the graphics card if there is one (2 minutes; without a card about 45 minutes for PHerc1451 and 70 for PHerc0139).
- **The CT** is read from the public bucket as the jobs are written: about 23 GB for one window of PHerc1451, which took us about 45 minutes. With a local copy
  (`ct` in the job file) the last step takes about 3.
- **Automatic fibre traces** are optional. `python -m spiralrepair.fibres` makes them from the published fibre predictions on the CPU. Without them 66 % of the gain is left (PHerc1451, slices 9000–12000, tuning fibres).
- **Look at the solved numbers:** `python -m spiralrepair lines my_job.json windings.json` writes them as VC3D point collections, 1,200 lines across the sheets, every
  point with its winding.
- **Check the installation:** `python -m spiralrepair test` compares the solver with brute force and runs the sheet step on a made-up fit with too few windings.

## Better input for villa's own fit

You can also give the solved numbers to villa's own fit. villa's code stays as it is: one path and four settings change.

**For PHerc1451 and PHerc0139 it is one download.** `PHerc1451_rays_solved.zip` and `PHerc0139_rays_solved.zip` on the
[release page](https://github.com/TAUIL-Abd-Elilah/spiral-fit-repair/releases) hold the winding-model rays of all twelve windows with solved numbers. Let
`winding_inference` in the input manifest of your fit point to them, add the four settings that lie beside them, and run `fit_spiral.py` as usual.

**For another scroll it is one command, before any fit:**

```
python -m spiralrepair rays my_job.json better_input
```

It reads the rays of the winding model and the surface tracks, needs no graphics card, and took 9 minutes for a window of PHerc1451. The four settings are
the number of windings and the first distance between them. They matter: the usual way to count asks for too few windings, for example 57 on the lowest window
of PHerc0139, where the solve finds 85.

Where a scroll is crushed, fit once as usual and take `refit` instead of `rays`: the first fit still helps the solve there. On one window of PHerc0139 the solve
without it lost one winding of 108; on PHerc1451 both ways agree on 99.6 % of the rays (80 windings without a fit, 79 with it). [docs/inputs.md](docs/inputs.md#better-input-for-villas-own-fit) explains both.

**What it brings, in four windows** (one fit each, same seed, villa's code unchanged):

| villa's own fit: usual input → our rays | windings short at the outside | hand fibres kept, quarter winding | within 42 µm |
|---|---|---|---|
| PHerc0139, slices 5300–8300 | 3 → 1 | 35 → 40 % | 42 → 51 % |
| PHerc0139, slices 8000–11000 | 12 → 4 | 35 → 34 % | 43 → 44 % |
| PHerc0139, slices 10700–13700 | 21 → 9 | 33 → 29 % | 41 → 40 % ° |
| PHerc1451, slices 9000–12000 | 8 → 5 | 30 → 31 % ° | 35 → 38 % ° |

Windings short: in the first row between the team's segments w023 and w059 (35 windings), in the others compared with sheetwalk's count. ° = the difference may be chance (its 95 % range includes zero). The last row counts the 85 held-out fibres. On all 290 hand-traced fibres of that window it is 34.9 → 35.1 % (may be chance) and 39.8 → 41.3 % (a small gain).

So expect about half of the lost windings back (here 40 to 70 %), and do not count on more. The hand fibres are followed clearly better in the first window only. In the second and the fourth they stay about where they were. In the third fewer of them stay within a quarter of a winding, because the windings lie closer together there with our rays; measured in µm nothing changes. We wrote down a rule for the second, third and fourth window before each fit, and two of the three were not met ([all numbers](docs/test.md#villas-own-fit-with-the-solved-numbers)). On the first window the lines of writing hold together better too, by 2.8 points (95 % range 0.9 to 5.3), nearly all of it in the outer windings ([pictures](docs/test.md#lines-of-writing)).

For segments, take the repaired unroll. On slices 5300–8300 it needs no second fit and keeps 48 % (58 % within 42 µm), and 91 % of the lines from w023 to w059 have the right number of windings, 35; with our rays villa's fit gets 11 % of them right.

`refit` also writes winding lines. With them on top villa's fit has the right number on 73 % of the lines, but the strong pull costs exactness (27 % of the fibres kept). Take them only where the number of windings is what you need.

**Others do this too, and with patches it goes further.** [scrollturns](https://github.com/NikhilGogu/scrollturns) by Nikhil Gogu (25 December) counts the turns of a whole scroll without a fit
and writes rays, patches and turn numbers for villa's fitter. On PHerc0332 its README gives 68.2 and 68.4 % of the points on hand-traced test lines within a quarter turn when its
rays and patches are added to the team's inputs, against 60.0 % for the team's best published fit. Its rays alone gave no gain on these lines, the patches did. That fits what we
see above: corrected rays bring windings back, but do little for where the sheets lie. [sheetwalk](https://github.com/musicowololo-source/sheetwalk) and
[turncount](https://github.com/YKZidan/turncount) write input for villa's fit as well.

## What you get

- One tifxyz segment per winding, in the layout of villa's own exports: outer end on the left, top of the scroll up.
  [Which end of PHerc1451 is up?](docs/test.md#which-end-of-pherc1451-is-up)
- `support.tif` next to it: how much evidence stands behind each place of the sheet. Use it to see where to trust the unroll. On
  PHerc1451, 55 % of the hand-fibre length stays on its winding where the support is strongest and 27 % where it is weakest.
- A flat picture of the papyrus on every winding, 38.4 µm a pixel, same layout as the segment.
- **Did you download the segments of version 1.2?** Take those of 1.3. The sheets, their numbers and the scores are the same, but on the old ones the papyrus stands slanted, by about 10 degrees.
  `python -m spiralrepair flatten SEGMENTS OUT` straightens segments that you made with an older version yourself.
- Only windings with evidence are written, and they end where the papyrus ends. The crushed core within 2 mm of the centre is left out.

## Open a whole scroll in VC3D

1. In VC3D: `File` → `Open Data Catalog…`, choose the scroll, `Create Project...`, tick the scan (20260319101107 for PHerc1451, 20260102150214 for
   PHerc0139) and name a new `.vcobj` file. Then close VC3D.
2. Unzip the segments and the winding lines from the [release page](https://github.com/TAUIL-Abd-Elilah/spiral-fit-repair/releases) and import them with villa's own tool (2 minutes for PHerc1451, 7 for the large part of PHerc0139; the project file grows to 4 and 11 GB):

```
vc_object_ingest --db my_project.vcobj --author YOU --derive-uuids NAMESPACE --volume-uuid 20260319101107 --scale-factor 1 \
    --surface PHerc1451_segments_v1.3 --point-collections PHerc1451_winding_lines.json
```

`NAMESPACE` is any UUID. For PHerc0139 take volume 20260102150214, the folder `PHerc0139_segments_z00900-16250_v1.3` (its three zips unpack into one folder) and
`PHerc0139_winding_lines_z00900-16250.json`. The segments and the winding numbers then lie on the scan, and you can correct them there or go on tracing from them.

All our segments lie in the 2.4 µm scans. They do not fit the 9.4 µm volumes of PHerc0139 as they are, neither the older ones nor the new one of 23 December. For the step from an older 9.4 µm
volume to the new ones there is AndreasHad04's [HARMOS](https://github.com/AndreasHad04/vctomo-align); we have not tried it on ours.

## How it works

1. **Cut the evidence into short pieces.** Four crossings of a winding-model ray, 1 mm of a surface track, 2 mm of an automatic
   fibre trace. Each piece gets one unknown whole number: its winding.
2. **Link the pieces.** Neighbouring rays that cross the same sheets, a track or fibre that runs through a crossing, consecutive
   pieces of one track or fibre, consecutive pieces of one ray (with what it costs to have missed a sheet or counted one twice),
   and the winding the fit gives, so weakly that it only breaks ties. Below a sheet distance of 20 voxels (about 180 µm) every link counts less,
   with the fourth power of the distance: there one merged surface makes many wrong links at once, and they would outvote the good places.
3. **Solve all windings at once, exactly.** Finding the whole numbers that break the least total link weight is a minimum-cost flow
   problem. For PHerc1451 that is 1.3 million unknowns and 6.5 million links per 3 cm window, solved to the proven optimum in
   5 to 16 minutes on the CPU, depending on what else the PC does. There is no starting point to get stuck at.
4. **Correct the sheets.** The solution votes for where each sheet of the fit has to move, the votes are made coherent over the
   sheet, and the windings are kept in order, so they never cross. How far a sheet may move grows in steps (2, 6, 12 and 24
   windings) until no more than 10 % of the solved points ask for more. If more than 10 % ask for more than 12, the whole fit is first numbered anew, so
   that the corrections lie evenly on both sides. Many points asking for much means that the fit has the wrong number of windings.
5. **Snap to the papyrus.** Each sheet moves by up to 5 voxels to where the CT looks like the middle of a sheet.
6. **Lay it flat.** Every winding gets a grid with as little stretch as possible, so that the papyrus lies straight, and a picture of it. The sheet itself does not move.
   [More](docs/path.md#5-flat-segments-of-the-whole-scroll)

Neighbouring windows share a 3 mm overlap. The next window takes over the winding numbers found there, so a whole scroll gets one
numbering. Plain fits of neighbouring windows do not fit together: in the overlaps of PHerc1451 they put the same winding on the same sheet on at most
29 to 47 % of the places, whatever whole number one adds. The repaired windows do on 61 to 68 %.

## Limits

- **It is not for a fit that people guided by hand.** The team's published fit of Scroll 1 was made with hand-traced fibres. The repair does not read them and made it worse: 65.0 → 41.7 % of
  their length within a quarter of a winding ([details](docs/test.md#scroll-1)). `init` warns when a fit used patches, fibres or point collections.
- **It can cut short pieces of writing.** On 4,000 strokes of ink in Scroll 1, 0.5 to 6 mm across, villa's fit keeps 59.3 % within a quarter of a winding, the repaired fit 56.0 %: repaired sheets
  have more steps ([details](docs/test.md#scroll-1)).
- Most fibre length is still not on one winding. In the crushed parts the winding model itself loses count.
- In the crushed core it does not help. The title of PHerc0139 lies there. With a public ink model (Argus V3) about half of its letter area
  shows up on the fit and on the repaired sheets alike: single letters, no word.
- 90 % of the sheet nodes lie on papyrus after snapping (68 % before); the rest is in gaps and holes.
- It corrects a fit, it does not replace one: a wrong umbilicus will not be saved by it. The number of windings you ask the fit for matters too. Count at a
  fixed angle around the umbilicus, not along the sheet normal: we got this wrong at first (119 windings on PHerc1451, where the fixed angle gives 75). Where the
  sheets are pressed together even the fixed angle gives too few; `rays` and `refit` write the number that the solve finds.
- Tested on five scrolls, on four of them with hand-traced fibres. The settings were tuned on the middle parts of PHerc1451 and PHerc0139; the rule for corrections of more than two
  windings was found on one part of PHercMANB.
- On PHerc0125 (one window, slices 9580–12420, version 1.2, read once) it brought no gain. There are no public hand-traced fibres of it, so we asked how much of the area of
  154 automatic patches (ATLAS-15k) stays on one winding: 71.3 % on the fit and 70.4 % on the repaired sheets at a quarter winding, 37 % and 45 % at a tenth. The public
  rays of that scroll are five times sparser than on PHerc0139.
- PHerc0139 is cut at slice 16250. In the overlap of the two windows that meet there only 57 % of the places with evidence lie on the same sheet; our rule asks for 60 %.
  The lowest 2.8 cm of the scroll are a part of their own: a winding number there may stand for another sheet than above.

## Built on

[villa](https://github.com/ScrollPrize/villa) (spiral fit, surface tracks, fibre and surface predictions, winding surface model v3), the ray recipe of
LynnHenry's S4 (MIT) and OR-tools. Solving whole winding numbers exactly was done before us, by Matt Watts in
[lattice-unroll](https://github.com/mrwatts88/lattice-unroll), and [vc-fold-repair](https://github.com/matticusfinch/vc-fold-repair) by matticusfinch already moved
the sheets of finished villa fits in folded parts, without changing their numbers. What is different here: it starts from the villa fit you have and gives it back repaired,
it solves rays, tracks, fibre traces and the fit together, and it is tested on hand-traced fibres. [Related work, tool by tool](docs/related.md).

MIT licence for the code. The segments, pictures and input files on the release page are made from the scans and data of the
[Vesuvius Challenge](https://scrollprize.org/data) and stay under their licence, CC BY-NC 4.0.

Generated with help of [Claude Code](https://claude.com/claude-code) under my direction.
