# How the test was done

**The measure.** A papyrus fibre runs in one sheet. So a correct unroll keeps a hand-traced fibre on one winding along its whole length.
Every 77 µm the fibre is read between the two sheets that enclose it: winding = inner sheet + share of the gap. "Kept" is the length
within a quarter of a winding of the fibre's median. Where an unroll has no sheet on both sides (within 0.23 mm), the length counts as not kept.
Since version 1.2 the scorer also gives the distance in µm ([why](#the-same-in-micrometres)). VC3D draws the lines on past the last point that a person set; [without these ends](#without-the-ends-that-nobody-set) every row goes up and the repair gains more.
`python -m spiralrepair.score` does this for any unroll, ours or a folder of tifxyz segments.

**The fibres.** The team's hosted hand-traced fibres (`dl.ash2txt.org/other/annotators/fibers_db/`, `objects-hosted-v21.vcobj` of November 2026). In each test window about 30 % of them
were set aside at random before the first fit ([PHerc1451](../results/heldout_PHerc1451.json), 85 fibres, 3.0 m;
[PHerc0139](../results/heldout_PHerc0139.json), 101 fibres, 3.6 m). They were scored once with
version 1.1 and once more with version 1.2, for all rows of the table together. The other hand fibres of these windows are our development
set: we looked at them while we worked. Up to version 1.1 nothing was tuned on them, all settings came from automatic fibre traces; what is new
in version 1.2 (the weak tie to the fit, the prices of a missed and of a doubled sheet, less weight where sheets are close) was chosen on both, and on the winding count at slices 5900–6900 and 8000–11000 ([below](#counting-windings)). For the rest of PHerc1451 every hand fibre outside slices 9000–12000 was used (687 pieces, 27 m), for PHerc0139 at slices
5320–7980 every hand fibre there. These two parts were scored twice; the reason and both results are below.

**The rule, written down before the test.** Three fits per scroll, same inputs, different seeds. The repair counts as better on a scroll
only if all three repaired unrolls are better than all three fits (1 in 20 by luck). The whole-scroll claim holds only if our
unroll is above the fit as it is and above both public unrolls.

**Clean tests of version 1.2.** After its settings were fixed we opened four things for the first time, each once: all hand fibres of PHerc0139 outside
slices 5300–11000, the hand fibres of PHercMANB at slices 4200–7200, one window of PHerc0125 (automatic patches, there are no public hand fibres), and the
number of windings on slices 1000–5300 of PHerc0139 ([below](#counting-windings)). The rule for the first three: the repair helps only if the 95 % range of
its gain over the fit within a quarter of a winding, from drawing whole fibres again, lies above zero. The first and the last came out for the repair, the other two did not.

**The fits.** villa's `fit_spiral.py` at commit 3f7e0de5 with rays of the winding surface model v3 (LynnHenry's S4 recipe), surface tracks
and the outer shell; 10,000 steps on PHerc1451, 20,000 on PHerc0139. Exact settings: `jobs/fit_config_*.json`. The rule for the largest correction (step 4 of [how it works](details.md#how-it-works)) gave 6 windings in
every window of PHerc1451, 12 in those of PHerc0139 and 24 in its lowest one (slices 16100–19200). Two fits of PHerc0139 (from slices 2600 and 16100 on)
were first renumbered as a whole, by 5 and by 4.

## All rows

| Hand fibres | length | fit as it is | **fit + repair** | sheetwalk | AndreasHad04 | GreenTomato5 | ufsm |
|---|---|---|---|---|---|---|---|
| PHerc0139, all other slices ★ | 34.8 m | 31.5 % | **39.6 %** | 46.1 % | 49.6 % | – | – |
| PHercMANB, slices 4200–7200 ★ | 4.7 m | 54.8 % | **55.6 %** | 58.4 % | – | – | – |
| Scroll 1 (PHercParis4), slices 11000–12500 ★ | 11.5 m | 33.5 % | **41.0 %** | 42.3 % | 50.4 % | – | – |
| PHerc1451, slices 9000–12000 | 3.0 m | 30.2 % | **35.9 %** | 30.8 % | 42.8 % | 26.1 % | 16.3 % |
| PHerc1451, all other slices | 27.0 m | 33.1 % | **38.4 %** | 37.1 % | 46.1 % | 27.6 % | 17.3 % |
| PHerc0139, slices 8000–11000 | 3.6 m | 37.8 % | **51.5 %** | 49.6 % | 50.5 % | – | 17.5 % |
| PHerc0139, slices 5320–7980 | 8.6 m | 35.1 % | **48.4 %** | 50.8 % | 55.1 % | – | 16.7 % |
| PHerc1451, new fibres | 2.2 m | 40.9 % | **49.7 %** | 42.2 % | 56.8 % | 40.8 % | 22.1 % |
| PHerc0139, new fibres | 2.5 m | 38.6 % | **50.1 %** | 50.5 % | 50.2 % | – | – |
| PHercMANB, slices 7300–10300, version 1.0 | 5.4 m | 51.8 % | **47.5 %** | 52.8 % | – | – | – |

Slices 9000–12000 and 8000–11000: mean of three fits with different seeds; the other rows: one fit. –: no public mesh there. ★: clean test of version 1.2. AndreasHad04: the unrolls of 25 December, scored after our clean tests; on PHerc0139 (version 1.1) AndreasHad04 used these hand fibres to choose between settings, as their page says. New fibres: traced by the team between 16 and 23 December, first opened when the settings of our first version were fixed; for version 1.2 they are a second look, and no setting was chosen on them. On 28 December the team's public files held one more fibre of PHerc1451 (0.2 m) and none of PHerc0139, too little for a new test.

- **Clean test on PHerc0139** (all hand fibres outside slices 5300–11000, 35 m): the repair helps (+8.0 points, 95 % range 6.5 to 9.6). sheetwalk is ahead of it there (-6.5 points, 95 % range -7.6 to -5.4).
- **Clean test on PHercMANB** (slices 4200–7200, 4.7 m): we cannot say that the repair helps (+0.8 points, 95 % range -1.1 to 2.6). sheetwalk is ahead of it (-2.8 points, 95 % range -4.4 to -1.2).
- On PHerc1451 and PHerc0139 every repaired unroll is better than every fit it came from (the rows with three fits).
- On the rest of PHerc1451 (all hand fibres outside slices 9000–12000, 27 m) our unroll keeps 38.4 %, the fit as it is 33.1 %, GreenTomato5 27.6 %, ufsm 17.3 %. The repair adds 5.3 points (95 % range 3.9 to 6.8). [sheetwalk](https://github.com/musicowololo-source/sheetwalk), published on 24 December, keeps 37.1 % there.
- PHerc0139 has another good public unroll, [AndreasHad04's](https://github.com/AndreasHad04/pherc139-unrolled). In the clean test its version 1.0 keeps 44.3 % of the length and ours 39.6 %: it is ahead of ours there (-4.7 points, 95 % range -6.2 to -3.1). On slices 5320–7980 it keeps 46.3 % and ours 48.4 %, a difference that can be chance (+2.1 points, 95 % range -1.6 to 5.8). It has a sheet on 78 % and 77 % of the length, ours on 90 % and 91 %; where it has one, it is the more exact of the two. AndreasHad04's version 1.1 came out on 25 December, after our test: it keeps 49.6 % and 55.1 % on these two parts and is clearly ahead (-10.0 points, 95 % range -11.2 to -8.8). AndreasHad04 used the hand fibres to choose between settings, as their page says.
- AndreasHad04's [unroll of PHerc1451](https://github.com/AndreasHad04/voluta-pherc1451), also of 25 December, is ahead of ours too: 42.8 % against 35.9 % on slices 9000–12000 and 46.1 % against 38.4 % on the rest (-7.7 points, 95 % range -8.9 to -6.5).
- PHercMANB is a third scroll on which nothing was tuned (5.4 m of hand fibres, scored once): there version 1.0 made the fit worse (-4.3 points, 95 % range -6.4 to -2.6). [What went wrong and what we changed](#a-third-scroll).
- On the new fibres together (80 fibres, 4.7 m) the repair adds 10.2 points (95 % range 6.6 to 13.7).
- The gain is an average, not a promise for every place: on PHerc0139, slices 8000–11000, 58 of the 101 fibre pieces got better and 43 worse, on the rest of PHerc1451 358 of 687 better and 317 worse.

**The clean test of PHerc0139 by height.** We split the one saved reading afterwards; no unroll was read again.

| Slices | length | fit as it is | **fit + repair** | gain in points (95 % range) | sheetwalk | AndreasHad04 |
|---|---|---|---|---|---|---|
| 900–5300 | 10.3 m | 34.0 % | **48.4 %** | +14.4 (10.6 to 17.9) | 51.2 % | 57.2 % |
| 11000–13400 | 9.0 m | 29.0 % | **33.5 %** | +4.5 (2.2 to 7.0) | 40.5 % | 39.9 % |
| 13400–16100 | 11.2 m | 28.9 % | **35.9 %** | +7.0 (4.9 to 9.1) | 45.0 % | 48.7 % |
| 16100–19200 | 4.2 m | 37.7 % | **40.5 %** | +2.8 (−0.9 to 6.6) | 48.5 % | 54.1 % |

On slices 16100–19200 the gain can be chance. On the three lower parts, where windings are still missing at the outside ([how many](#counting-windings)), the repair brings less than at the top.

Where an unroll loses a winding, two sheets share one number and a quarter of its winding is twice as long, so this table is too kind to it. The same
readings with one ruler for all, within 42 µm of the fibre's own sheet (about a quarter of the usual distance between two sheets):

| Within 42 µm of its own sheet | fit as it is | **fit + repair** | sheetwalk |
|---|---|---|---|
| PHerc0139, all other slices ★ | 36.8 % | **48.2 %** | 58.4 % |
| PHercMANB, slices 4200–7200 ★ | 51.5 % | **56.8 %** | 60.2 % |
| PHerc1451, slices 9000–12000 | 35.5 % | **44.4 %** | 40.4 % |
| PHerc1451, all other slices | 36.4 % | **45.1 %** | 44.9 % |
| PHerc0139, slices 8000–11000 | 45.7 % | **61.8 %** | 61.6 % |
| PHerc0139, slices 5320–7980 | 41.8 % | **58.3 %** | 62.5 % |
| PHerc1451, new fibres | 47.2 % | **60.9 %** | 54.4 % |
| PHerc0139, new fibres | 45.4 % | **63.1 %** | 63.3 % |

- "Fit as it is" is the team's own recipe on the same inputs (rays of the winding surface model v3, surface tracks, outer shell). So the
  difference between the first two columns is what the repair adds.
- All settings were chosen on other material: automatic fibre traces, a separate development set of hand fibres, and the number of windings on slices
  5900–6900 and 8000–11000 of PHerc0139. They are the same on every scroll.
- **Rows with a star are clean tests of version 1.2:** we had never opened those fibres before it was finished, and they were scored once. The other rows
  had been scored with version 1.1 before; [both results](#version-11-against-version-12).
- One scorer reads all unrolls the same way (`python -m spiralrepair.score`). [Every number, and how it was measured](#all-scores).

What each step adds, on slices 9000–12000 of PHerc1451 and 8000–11000 of PHerc0139 (mean and range of three fits):

| | PHerc1451 | PHerc0139 |
|---|---|---|
| fit as it is | 30.2 % (30.1–30.3) | 37.8 % (37.7–38.0) |
| fit + snapping only | 29.5 % (29.5–29.6) | 39.8 % (39.1–40.2) |
| fit + solved windings, no snapping | 34.1 % (33.9–34.2) | 50.7 % (50.6–50.8) |
| fit + solved windings + snapping | 35.9 % (35.9–35.9) | 51.5 % (51.3–51.6) |

## All scores

Share of the held-out length within 0.1, 0.25, 0.5 and 1 winding, and the share that lies between two sheets at all (coverage).
The public unrolls are read whole. AndreasHad04's own files mark 17 % of their PHerc1451 surface as doubtful (over a hole, stretched, or the number in doubt); these places are included.
Their page reports 41.4 % and 45.0 % for the same two sets of PHerc1451 (41.8 % and 45.3 % with the second layers), read with the released program, and with that program we get the same 41.4 %.
Our tables read these sheets on a finer grid, which closes small gaps between the nodes and gives AndreasHad04 about one point more.

**PHerc1451, slices 9000–12000** (85 held-out fibres, 3.0 m; three numbers = the three seeds)

| % of the length within ... winding | 0.1 | 0.25 | 0.5 | 1 | coverage |
|---|---|---|---|---|---|
| fit as it is | 12.8 / 12.8 / 12.9 | 30.1 / 30.2 / 30.3 | 52.5 / 52.7 / 52.9 | 76.8 / 76.3 / 76.5 | 93.5 / 93.3 / 93.4 |
| fit + snapping | 13.2 / 13.3 / 13.1 | 29.5 / 29.6 / 29.5 | 49.5 / 48.7 / 49.4 | 73.5 / 72.5 / 73.5 | 93.5 / 93.3 / 93.5 |
| fit + solved windings | 14.9 / 14.7 / 14.9 | 34.1 / 33.9 / 34.2 | 56.7 / 56.6 / 56.9 | 76.0 / 75.9 / 75.9 | 90.2 / 89.9 / 90.1 |
| **fit + repair** | 17.8 / 17.8 / 18.0 | 35.9 / 35.9 / 35.9 | 54.8 / 54.8 / 55.0 | 75.3 / 75.2 / 75.3 | 90.0 / 89.8 / 90.0 |
| GreenTomato5, public | 11.7 | 26.1 | 44.7 | 65.6 | 84.3 |
| AndreasHad04, public | 19.9 | 42.8 | 61.5 | 73.2 | 82.4 |
| sheetwalk, public | 13.1 | 30.8 | 52.9 | 74.4 | 88.2 |
| ufsm, public | 7.0 | 16.3 | 30.1 | 52.4 | 94.7 |

**PHerc0139, slices 8000–11000** (101 held-out fibres, 3.6 m; three numbers = the three seeds)

| % of the length within ... winding | 0.1 | 0.25 | 0.5 | 1 | coverage |
|---|---|---|---|---|---|
| fit as it is | 16.4 / 16.6 / 16.5 | 37.7 / 37.8 / 38.0 | 62.1 / 62.1 / 62.5 | 80.8 / 81.1 / 81.3 | 94.1 / 94.3 / 94.4 |
| fit + snapping | 18.8 / 19.2 / 19.0 | 39.1 / 40.0 / 40.2 | 60.3 / 60.3 / 60.7 | 79.7 / 80.0 / 80.1 | 93.5 / 93.6 / 93.7 |
| fit + solved windings | 24.5 / 24.4 / 24.4 | 50.8 / 50.6 / 50.7 | 71.9 / 71.8 / 71.6 | 84.8 / 84.7 / 84.7 | 93.5 / 93.4 / 93.5 |
| **fit + repair** | 28.7 / 28.6 / 28.7 | 51.3 / 51.6 / 51.5 | 69.1 / 69.2 / 68.8 | 83.2 / 83.2 / 83.2 | 92.7 / 92.7 / 92.7 |
| AndreasHad04, version 1.0 | 21.1 | 42.0 | 57.7 | 68.5 | 74.2 |
| AndreasHad04, version 1.1 | 25.0 | 50.5 | 68.8 | 79.0 | 83.1 |
| sheetwalk, public | 23.9 | 49.6 | 70.8 | 86.4 | 92.4 |
| ufsm, public | 7.5 | 17.5 | 31.5 | 53.0 | 93.2 |

**The rest of PHerc1451** (687 fibre pieces, 27.0 m; seed 1, five windows joined)

| % of the length within ... winding | 0.1 | 0.25 | 0.5 | 1 | coverage |
|---|---|---|---|---|---|
| fit as it is | 14.2 | 33.1 | 55.3 | 74.9 | 90.8 |
| fit + snapping | 15.9 | 33.6 | 54.2 | 74.8 | 91.2 |
| fit + solved windings | 17.0 | 38.0 | 59.1 | 75.9 | 89.5 |
| **fit + repair** | 18.9 | 38.4 | 57.6 | 75.3 | 89.5 |
| sheetwalk, public | 16.6 | 37.1 | 57.9 | 74.8 | 87.4 |
| GreenTomato5, public | 12.0 | 27.6 | 46.3 | 66.8 | 82.5 |
| ufsm, public | 7.3 | 17.3 | 31.0 | 51.8 | 90.3 |
| AndreasHad04, public | 22.0 | 46.1 | 64.1 | 75.1 | 82.9 |

Each window was fitted alone, so the numbers of two neighbouring fits have to be matched by a whole number. We did it twice: with the numbers the solve found, and with the whole number that puts the two fits onto each other best at every overlap. Within a quarter of a winding the fit keeps 33.1 % the first way and 32.6 % the second. The table shows the better one. The snapped fit was only joined the first way.

**PHerc0139, slices 5320–7980** (270 fibre pieces, 8.6 m; seed 1)

| % of the length within ... winding | 0.1 | 0.25 | 0.5 | 1 | coverage |
|---|---|---|---|---|---|
| fit as it is | 15.5 | 35.1 | 56.5 | 76.1 | 91.7 |
| fit + snapping | 18.4 | 36.8 | 54.9 | 75.3 | 91.2 |
| fit + solved windings | 22.1 | 46.5 | 67.3 | 81.7 | 91.3 |
| **fit + repair** | 27.4 | 48.4 | 65.0 | 80.5 | 90.7 |
| sheetwalk, public | 25.0 | 50.8 | 70.3 | 83.2 | 89.7 |
| AndreasHad04, version 1.0 | 23.9 | 46.3 | 61.4 | 71.8 | 77.1 |
| AndreasHad04, version 1.1 | 28.1 | 55.1 | 73.1 | 81.9 | 85.8 |
| ufsm, public | 7.2 | 16.7 | 29.2 | 48.2 | 90.0 |

**The rest of PHerc0139** (755 fibre pieces, 34.8 m; seed 1, seven windows joined)

| % of the length within ... winding | 0.1 | 0.25 | 0.5 | 1 | coverage |
|---|---|---|---|---|---|
| fit as it is | 14.0 | 31.5 | 50.9 | 70.0 | 90.9 |
| fit + snapping | 15.6 | 30.5 | 46.5 | 65.5 | 90.6 |
| fit + solved windings | 18.2 | 38.1 | 55.7 | 71.1 | 90.6 |
| **fit + repair** | 22.1 | 39.6 | 54.5 | 70.3 | 90.1 |
| sheetwalk, public | 22.6 | 46.1 | 64.6 | 79.7 | 89.6 |
| AndreasHad04, version 1.0 | 23.2 | 44.3 | 58.6 | 69.9 | 77.6 |
| AndreasHad04, version 1.1 | 25.3 | 49.6 | 66.5 | 77.6 | 84.7 |

Each window was fitted alone, so the numbers of two neighbouring fits have to be matched by a whole number. We did it twice: with the numbers the solve found, and with the whole number that puts the two fits onto each other best at every overlap. Within a quarter of a winding the fit keeps 29.2 % the first way and 31.5 % the second. The table shows the better one. The snapped fit was only joined the first way.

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
| sheetwalk, public | 24.8 | 52.8 | 73.6 | 84.8 | 90.7 |

**PHercMANB, slices 4200–7200** (168 fibres, 4.7 m; seed 1): the clean test of version 1.2. Nothing of this part had been opened; the part, the settings and the same rule were written down before.

| % of the length within ... winding | 0.1 | 0.25 | 0.5 | 1 | coverage |
|---|---|---|---|---|---|
| fit as it is | 25.4 | 54.8 | 76.0 | 83.0 | 87.9 |
| fit + snapping | 27.4 | 54.3 | 74.9 | 83.3 | 88.4 |
| fit + solved windings | 26.4 | 56.0 | 76.9 | 86.0 | 91.1 |
| **fit + repair** | 28.8 | 55.6 | 75.0 | 85.8 | 91.2 |
| fit + repair, version 1.1 | 29.3 | 56.9 | 76.3 | 85.4 | 90.9 |
| sheetwalk, public | 27.9 | 58.4 | 77.7 | 85.1 | 90.2 |

Gain of the repair over the fit, in points (95 % range): +3.4 (1.8 to 5.0) within 0.1, +0.8 (-1.1 to 2.6) within 0.25, -1.0 (-3.0 to 1.1) within 0.5, +2.7 (0.4 to 5.1) within 1 winding.

**PHerc0125, slices 9580–12420** (version 1.2, seed 1). There are no public hand-traced fibres of this scroll. As a stand-in we took 154 automatic patches of ATLAS-15k (48,270 samples), which no step uses, so this is agreement with automatic patches, not accuracy. Window, settings and the rule (the same as above) were written down before the fit, and it was read once. The rays are the public ones of wsm-v3-bridge: 110,000 in this window against 549,000 in the middle window of PHerc0139. The rule was not met, so the other four windows were not made.

| % of the area within ... winding | 0.1 | 0.25 | 0.5 | 1 | coverage |
|---|---|---|---|---|---|
| fit as it is | 37.4 | 71.3 | 87.8 | 92.9 | 95.6 |
| fit + snapping | 41.6 | 69.8 | 85.5 | 92.8 | 95.8 |
| fit + solved windings | 38.7 | 71.4 | 86.3 | 91.9 | 95.2 |
| **fit + repair** | 44.8 | 70.4 | 84.9 | 91.6 | 95.2 |
| control: half of every patch moved one sheet further out | 14.8 | 32.4 | 53.5 | 87.3 | 95.2 |

Gain of the repair over the fit, in points (95 % range): +7.5 (5.0 to 9.9) within 0.1, -0.9 (-3.5 to 1.7) within 0.25, -2.9 (-5.0 to -0.8) within 0.5, -1.3 (-3.0 to 0.4) within 1 winding.

### New hand fibres

The team's hosted store of 23 December holds fibres that were not in the one of November: 41 on PHerc1451 and 39 on PHerc0139 inside our windows. Before we downloaded it, all settings of our first version were fixed and the rule was written down: the repair helps only if the 95 % range of its gain over the fit, from resampling whole fibres, lies above zero. Each set is scored once for every version; no setting was chosen on them. For the two main windows the row is the mean of the three seeds.

**PHerc1451, new fibres** (41 fibres, 2.2 m)

| % of the length within ... winding | 0.1 | 0.25 | 0.5 | 1 |
|---|---|---|---|---|
| fit as it is | 17.2 | 40.9 | 69.0 | 90.1 |
| fit + snapping | 17.4 | 40.0 | 67.7 | 89.7 |
| fit + solved windings | 20.9 | 48.7 | 76.0 | 91.7 |
| **fit + repair** | 22.8 | 49.7 | 73.8 | 91.2 |
| sheetwalk, public | 18.1 | 42.2 | 68.4 | 89.3 |
| GreenTomato5, public | 17.9 | 40.8 | 65.4 | 87.5 |
| AndreasHad04, 25 December | 25.9 | 56.8 | 80.7 | 89.2 |
| ufsm, public | 9.3 | 22.1 | 39.5 | 64.1 |

**PHerc0139, new fibres** (39 fibres, 2.5 m)

| % of the length within ... winding | 0.1 | 0.25 | 0.5 | 1 |
|---|---|---|---|---|
| fit as it is | 17.4 | 38.6 | 60.1 | 80.0 |
| fit + snapping | 21.8 | 40.6 | 58.5 | 79.1 |
| fit + solved windings | 23.0 | 48.2 | 69.1 | 87.3 |
| **fit + repair** | 28.3 | 50.1 | 67.1 | 86.2 |
| sheetwalk, public | 24.5 | 50.5 | 70.2 | 87.0 |
| AndreasHad04, 25 December | 25.0 | 50.2 | 69.9 | 81.6 |

Gain of the repair over the fit on all of them together, in points (95 % range): +8.4 (5.8 to 11.0) within 0.1, +10.2 (6.6 to 13.7) within 0.25, +6.0 (2.7 to 9.4) within 0.5, +3.8 (1.9 to 5.8) within 1 winding.

### A mistake in our first fits

The first fits of PHerc1451 outside slices 9000–12000 and of PHerc0139 at slices 5300–8300 ran with only 0 to 18 % of the sheet normals they should have had. villa packs the normals once per dataset and keeps using that pack when more rows are downloaded later; only the log shows it (`resident pool X/Y bricks`). We noticed this after these fits had been scored. We fitted the windows again with the same settings and the same seed, changed nothing else, and scored them a second time. The tables above show the second scoring. This was the first (the PHerc0139 rows also carry the mistake described after this one):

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

### A second mistake: we read the fit of PHerc0139 wrongly

When the windings of a scroll run the other way round (`z_direction_is_top_to_bottom: true`, here only PHerc0139), villa works on its mirror image. Up to version 1.1 our program did not take that into account: in two opposite sectors, half of the scroll, it read the winding of the fit one turn off. The fit itself was fine. But its sheets jumped there in our reading, so "fit as it is" looked worse than it is, and the repair started from these sheets. We found this on 25 December, after all sets of PHerc0139 had been scored. We corrected the reading and solved every window again from the same fits, now with version 1.2, and read the same fibres once more. The tables above show the new numbers. These were the old ones:

| % of the length within ... winding | 0.1 | 0.25 | 0.5 | 1 |
|---|---|---|---|---|
| slices 8000–11000, fit as it is (mean of three seeds) | 15.6 | 36.0 | 59.3 | 79.0 |
| slices 8000–11000, fit + repair (mean of three seeds) | 24.4 | 46.2 | 64.7 | 79.8 |
| slices 5320–7980, fit as it is | 16.7 | 37.6 | 60.3 | 79.0 |
| slices 5320–7980, fit + repair | 24.4 | 44.8 | 62.8 | 79.4 |
| new fibres, fit as it is | 15.3 | 35.3 | 58.4 | 80.7 |
| new fibres, fit + repair | 26.6 | 49.2 | 67.3 | 85.8 |

PHerc1451 and PHercMANB are not affected: the corrected program reads their fits bit for bit as before.

### Version 1.1 against version 1.2

On 25 December we also found that the solve held on to villa's fit too strongly. The fits lose windings towards the outside, and version 1.1 copied part of that. Its weight had been chosen on a scale that was too coarse to see it: costs were rounded to a quarter, so every weight below 0.125 meant no tie at all, and that is worse. Version 1.2 rounds to 1/4000 and ties the solve to the fit with 0.01 instead of 0.4. It also takes a missed sheet for the more likely mistake of the winding model (its price is a quarter of what it was, that of a sheet counted twice one and a half times as high), because in crushed places the model misses far more sheets than it counts twice. And links between sheets that lie close together count less: below 20 voxels (about 180 µm) every link is multiplied by (distance / 20 voxels) to the fourth power. Pressed sheets look like one surface, and one such surface makes many wrong links at once. Three links that form a triangle show it, because their numbers must add up to zero: where the sheets are 8.5 to 10 voxels apart 7.5 % of the triangles do not, at 17 to 21 voxels 1.3 %, above 27 voxels none of them. We chose all this on development material of PHerc1451 and PHerc0139 (automatic traces, development fibres, sheetwalk's numbers and the count between w023 and w059 above) and wrote down the rules before the full windows were solved. PHerc1451 with both versions, same fits, same fibres:

| % of the length within ... winding | 0.1 | 0.25 | 0.5 | 1 |
|---|---|---|---|---|
| slices 9000–12000, version 1.1 (mean of three seeds) | 16.8 | 33.7 | 54.5 | 76.2 |
| slices 9000–12000, version 1.2 (mean of three seeds) | 17.9 | 35.9 | 54.9 | 75.3 |
| all other slices, version 1.1 | 17.8 | 36.3 | 56.1 | 74.5 |
| all other slices, version 1.2 | 18.9 | 38.4 | 57.6 | 75.3 |
| new fibres, version 1.1 | 20.5 | 46.7 | 72.2 | 89.5 |
| new fibres, version 1.2 | 22.8 | 49.7 | 73.8 | 91.2 |

### Counting windings

The team's segments of PHerc0139 are pieces of the spiral, each starting where the one before ends. We looked at every place (height and angle, a grid of 6 × 6 points of the segments) where one of the first and one of the last segments of a stretch is present, and took the unroll's winding numbers on both (the nearest sheet within 4 fit voxels). Their difference is the number of windings that the unroll counts between them.

From w023 to w059 there are 36 windings by name, but w050 is only a short piece, about .4 of a turn, between the end of w049 and the start of w051. So a line from the centre outwards crosses 35. On slices 5320–7480 the winding model's rays agree with that. Below slice 5300 they do not settle it: between w040 and w051 some segments lie on their neighbour's sheet (w041 on w042's, w046 on w045's; [layerslip](https://github.com/cwklurks/layerslip) and [turncount](https://github.com/YKZidan/turncount) found the same). So the clean test there uses only stretches where neighbouring segments are one winding apart by a clear majority of the rays at every height: w023 to w040, w051 to w059 and w023 to w034. We changed the test to this before any unroll was read on those slices; the first version would have called 35 right everywhere.

Why windings get lost: between w030 and w036, where the scroll is crushed, the winding model sees all 6 windings on only 45 % of its rays, 5 on 38 % and 4 on 14 %. Taken by majority, one winding is gone. The prices of the two mistakes of the winding model (a missed sheet, a sheet counted twice) and the smaller weight of links between close sheets were chosen on slices 5900–6900 and 8000–11000, so slices 5320–7480 are no test.

| w023 to w059, 35 windings: lines with the right count (median count) | 5320–6040 | 6040–6760 | 6760–7480 | 5320–7480 |
|---|---|---|---|---|
| fit as it is | 0 % (32) | 0 % (32) | 0 % (32) | 0 % (32) |
| **fit + repair** | 97 % (35) | 91 % (35) | 82 % (35) | 91 % (35) |
| sheetwalk, public | 97 % (35) | 91 % (35) | 82 % (35) | 91 % (35) |
| fit + repair, this window solved alone ° | 4 % (34) | 11 % (34) | 16 % (34) | 10 % (34) |

° Our unroll solves neighbouring windows one after the other, and each takes over the winding numbers of the one before. Slices 5300–8300 got them from slices 8000–11000. Solved alone, with the same program and settings, this window loses one winding between w023 and w059 (tried on 28 December).

| slices 5320–7480, used for choosing: w023 to w040, 17 windings | 5320–6040 | 6040–6760 | 6760–7480 | 5320–7480 |
|---|---|---|---|---|
| fit as it is | 0 % (15) | 0 % (15) | 1 % (15) | 0 % (15) |
| **fit + repair** | 93 % (17) | 98 % (17) | 86 % (17) | 94 % (17) |
| sheetwalk, public | 89 % (17) | 96 % (17) | 83 % (17) | 90 % (17) |

| slices 5320–7480, used for choosing: w051 to w059, 8 windings | 5320–6040 | 6040–6760 | 6760–7480 | 5320–7480 |
|---|---|---|---|---|
| fit as it is | 51 % (8) | 43 % (8) | 40 % (7) | 45 % (8) |
| **fit + repair** | 89 % (8) | 66 % (8) | 74 % (8) | 77 % (8) |
| sheetwalk, public | 92 % (8) | 71 % (8) | 78 % (8) | 80 % (8) |

| slices 5320–7480, used for choosing: w023 to w034, 11 windings | 5320–6040 | 6040–6760 | 6760–7480 | 5320–7480 |
|---|---|---|---|---|
| fit as it is | 59 % (11) | 59 % (10) | 48 % (11) | 56 % (10) |
| **fit + repair** | 56 % (12) | 76 % (11) | 52 % (11) | 62 % (11) |
| sheetwalk, public | 62 % (11) | 76 % (11) | 58 % (11) | 66 % (11) |

| **slices 1000–5300, clean test**: w023 to w040, 17 windings | 1860–2720 | 2720–3580 | 3580–4440 | 4440–5300 | 1860–5300 |
|---|---|---|---|---|---|
| fit as it is | 22 % (16) | 1 % (15) | 0 % (15) | 0 % (15) | 5 % (15) |
| **fit + repair** | 95 % (17) | 94 % (17) | 97 % (17) | 96 % (17) | 96 % (17) |
| sheetwalk, public | 90 % (17) | 89 % (17) | 96 % (17) | 94 % (17) | 92 % (17) |

| **slices 1000–5300, clean test**: w051 to w059, 8 windings | 1000–1860 | 1860–2720 | 2720–3580 | 3580–4440 | 4440–5300 | 1000–5300 |
|---|---|---|---|---|---|---|
| fit as it is | 46 % (8) | 35 % (7) | 23 % (7) | 14 % (7) | 5 % (7) | 23 % (7) |
| **fit + repair** | 40 % (9) | 64 % (8) | 80 % (8) | 83 % (8) | 93 % (8) | 74 % (8) |
| sheetwalk, public | 42 % (9) | 63 % (8) | 81 % (8) | 93 % (8) | 98 % (8) | 78 % (8) |

| **slices 1000–5300, clean test**: w023 to w034, 11 windings | 1000–1860 | 1860–2720 | 2720–3580 | 3580–4440 | 4440–5300 | 1000–5300 |
|---|---|---|---|---|---|---|
| fit as it is | 50 % (12) | 63 % (11) | 65 % (10) | 47 % (10) | 55 % (10) | 56 % (11) |
| **fit + repair** | 47 % (12) | 74 % (11) | 91 % (11) | 94 % (11) | 85 % (11) | 80 % (11) |
| sheetwalk, public | 51 % (11) | 72 % (11) | 90 % (11) | 93 % (11) | 88 % (11) | 81 % (11) |

On the lowest band, slices 1000–1860, nobody can be sure: on the short stretches all three find the expected number on about half of the lines or fewer, and from w051 to w059 our unroll and sheetwalk mostly count 9 instead of 8. Either a sheet of the segments is missing there, or both of us count one too many.

The whole way from w023 to w059 on the lower slices, median count only (34 or 35, the segments cannot say which): fit as it is 33, 33, 31, 30, 30, 31; fit + repair 36, 35, 35, 35, 35, 35; sheetwalk, public 36, 35, 35, 35, 35, 35 (slices 1000–1860, 1860–2720, 2720–3580, 3580–4440, 4440–5300, 1000–5300).

### The same in micrometres

Where an unroll loses a winding, two sheets share one number and a quarter of its winding is twice as long, so the tables above are too kind to it. Here the same readings with one ruler for all: the distance in µm between the fibre and the sheet of its own median winding, along the normal. 42 µm is about a quarter of the usual distance between two sheets.

**PHerc1451, slices 9000–12000**

| % of the length within | 17 µm | 42 µm | 84 µm | 168 µm |
|---|---|---|---|---|
| fit as it is | 15.4 / 15.4 / 15.6 | 35.4 / 35.4 / 35.6 | 59.3 / 59.1 / 59.2 | 79.7 / 79.4 / 79.5 |
| **fit + repair** | 24.5 / 24.6 / 24.5 | 44.4 / 44.3 / 44.5 | 63.7 / 63.5 / 63.6 | 79.4 / 79.3 / 79.3 |
| sheetwalk, public | 18.2 | 40.4 | 63.0 | 78.7 |
| GreenTomato5, public | 15.1 | 32.9 | 53.5 | 71.9 |
| ufsm, public | 9.7 | 22.5 | 40.5 | 65.3 |

**PHerc1451, all other slices**

| % of the length within | 17 µm | 42 µm | 84 µm | 168 µm |
|---|---|---|---|---|
| fit as it is | 16.1 | 36.4 | 58.3 | 75.8 |
| **fit + repair** | 23.9 | 45.1 | 64.6 | 79.0 |
| sheetwalk, public | 21.1 | 44.9 | 65.9 | 79.1 |
| GreenTomato5, public | 15.2 | 33.3 | 53.6 | 71.5 |
| ufsm, public | 10.1 | 23.2 | 40.0 | 62.3 |

**PHerc0139, slices 8000–11000**

| % of the length within | 17 µm | 42 µm | 84 µm | 168 µm |
|---|---|---|---|---|
| fit as it is | 20.8 / 21.1 / 21.0 | 45.6 / 45.6 / 46.0 | 69.2 / 69.0 / 69.5 | 84.0 / 84.2 / 84.1 |
| **fit + repair** | 38.0 / 38.0 / 38.1 | 61.8 / 61.8 / 61.9 | 79.2 / 79.1 / 79.0 | 88.5 / 88.4 / 88.3 |
| sheetwalk, public | 31.9 | 61.6 | 81.5 | 90.1 |
| AndreasHad04, version 1.0 | 25.9 | 47.7 | 61.4 | 70.5 |
| ufsm, public | 9.4 | 22.0 | 38.3 | 61.2 |

**PHerc0139, slices 5320–7980**

| % of the length within | 17 µm | 42 µm | 84 µm | 168 µm |
|---|---|---|---|---|
| fit as it is | 19.2 | 41.8 | 63.6 | 79.2 |
| **fit + repair** | 36.5 | 58.3 | 75.1 | 84.7 |
| sheetwalk, public | 33.8 | 62.5 | 79.6 | 86.6 |
| AndreasHad04, version 1.0 | 29.7 | 52.2 | 65.5 | 73.0 |
| ufsm, public | 9.3 | 21.0 | 36.1 | 56.5 |

**PHerc0139, all other slices ★**

| % of the length within | 17 µm | 42 µm | 84 µm | 168 µm |
|---|---|---|---|---|
| fit as it is | 17.0 | 36.8 | 56.7 | 73.2 |
| **fit + repair** | 29.1 | 48.2 | 64.5 | 77.8 |
| sheetwalk, public | 31.6 | 58.4 | 75.8 | 85.1 |
| AndreasHad04, version 1.0 | 28.9 | 49.8 | 63.3 | 72.4 |

**PHercMANB, slices 4200–7200 ★**

| % of the length within | 17 µm | 42 µm | 84 µm | 168 µm |
|---|---|---|---|---|
| fit as it is | 23.4 | 51.5 | 74.8 | 83.5 |
| **fit + repair** | 30.1 | 56.8 | 76.6 | 86.4 |
| fit + repair, version 1.1 | 30.4 | 57.5 | 77.3 | 86.2 |
| sheetwalk, public | 29.3 | 60.2 | 79.5 | 85.9 |

## Without the ends that nobody set

VC3D draws the line of a hand-traced fibre on past the last point that a person set, up to 12 mm at either end. In the team's stores that is 26 to 28 % of the length on PHerc1451 and 19 % on PHerc0139.
The annotators had these ends on the screen, but the computer drew them alone, and our scorer counts them, for every unroll alike. [TurnLinks](https://github.com/marttibot/turnlinks/blob/main/docs/RESULTS.md) found this on 28 December.
So we counted the same readings once more on 31 December, only between the first and the last set point of each fibre. The rule was written down before. The readings are the old ones, only slices 9000–12000 of PHerc1451 were read again, with the released scorer. Pieces shorter than 1.5 mm are dropped as before.
All numbers: share of the length within a quarter of a winding, all of the line → between the set points.

| | fibre length left | fit | fit + repair | gain (95 % range) | AndreasHad04 |
|---|---|---|---|---|---|
| PHerc1451, most of the scroll | 19.7 of 27.2 m | 33.1 → 39.8 % | 38.4 → 47.3 % | +5.3 → +7.5 (+5.8 to +9.2) | 46.1 → 57.7 % |
| PHerc0139, most of the scroll ★ | 27.5 of 34.9 m | 31.5 → 34.9 % | 39.6 → 44.9 % | +8.0 → +10.0 (+8.2 to +11.7) | 49.6 → 56.4 % |
| PHerc1451, slices 9000–12000 (seed 1) | 2.2 of 3.0 m | 30.1 → 36.0 % | 35.9 → 44.5 % | +5.8 → +8.6 (+3.1 to +13.4) | 42.8 → 53.0 % |
| PHerc0139, slices 8000–11000 (seed 1) | 3.0 of 3.6 m | 37.7 → 38.9 % | 51.3 → 53.9 % | +13.6 → +15.0 (+7.4 to +21.4) | 50.5 → 53.3 % |
| PHerc0139, slices 5320–7980 | 7.2 of 8.6 m | 35.1 → 37.7 % | 48.4 → 52.2 % | +13.4 → +14.5 (+10.6 to +18.5) | 55.1 → 59.8 % |
| PHerc0139, newest fibres (seed 1) | 2.0 of 2.5 m | 38.2 → 41.1 % | 50.1 → 53.3 % | +11.9 → +12.2 (+5.4 to +17.6) | 50.2 → 54.8 % |

Every row goes up for every unroll, the order of the three stays, and the repair gains more, not less. The registered numbers stay as they are. The newest fibres of PHerc1451 are missing here, because the readings of the fit were not kept.
`python -m spiralrepair.score ... --set-points` leaves the ends out for any unroll; it needs the store of the fibres. Every fibre of this table: [set_points.json](../results/set_points.json).

## villa's own fit with the solved numbers

`python -m spiralrepair refit` was tried on slices 5300–8300 of PHerc0139, one fit per row, seed 1, 20,000 steps, with villa's code unchanged. We wrote the rules down before each fit. A recipe counts right only if the
fit's own sheets then have 35 windings on the typical line from w023 to w059 and the right number on at least half of the lines: the rays alone did not do it, rays and lines together did. A second stage with weak lines
was to belong to the recipe only if it won the exactness back; it did not. Slices 5900–6900 are among those where we chose one setting of the solve. The hand fibres had been scored before with other unrolls. The solve has
read the automatic traces, so they favour every row that uses its numbers.

| lines with the right number of windings (35), % | slices 5320–6040 | 6040–6760 | 6760–7480 |
|---|---|---|---|
| villa's fit | 0 (typical line: 32) | 0 (typical line: 32) | 0 (typical line: 32) |
| with our rays | 6 (typical line: 34) | 13 (typical line: 34) | 14 (typical line: 34) |
| with our rays and lines | 86 (typical line: 35) | 69 (typical line: 35) | 62 (typical line: 35) |
| the last one, then 10,000 steps with the lines at villa's default weight | 85 (typical line: 35) | 68 (typical line: 35) | 61 (typical line: 35) |
| villa's fit + repair | 97 (typical line: 35) | 91 (typical line: 35) | 82 (typical line: 35) |

| hand fibres, 8.6 m, % kept | 0.1 winding | 0.25 | 0.5 | 1 | 17 µm | 42 µm | 84 µm | 168 µm | coverage |
|---|---|---|---|---|---|---|---|---|---|
| villa's fit | 15.5 | 35.1 | 56.5 | 76.1 | 19.2 | 41.8 | 63.6 | 79.2 | 91.7 |
| with our rays | 18.1 | 40.3 | 63.9 | 81.6 | 23.9 | 50.6 | 72.4 | 84.5 | 93.2 |
| with our rays and lines | 11.6 | 27.3 | 47.7 | 69.7 | 16.3 | 36.6 | 58.4 | 77.9 | 93.8 |
| the last one, then 10,000 steps with the lines at villa's default weight | 11.7 | 27.5 | 47.5 | 69.3 | 16.5 | 36.8 | 58.1 | 77.5 | 93.7 |
| villa's fit + repair | 27.4 | 48.4 | 65.0 | 80.5 | 36.5 | 58.3 | 75.1 | 84.7 | 90.7 |

| 1,000 automatic traces, % kept | 0.1 winding | 0.25 | 0.5 | 1 | 17 µm | 42 µm | 84 µm | 168 µm | coverage |
|---|---|---|---|---|---|---|---|---|---|
| villa's fit | 14.1 | 31.3 | 50.1 | 70.8 | 17.5 | 37.6 | 57.8 | 76.2 | 91.7 |
| with our rays | 16.0 | 35.1 | 55.0 | 74.4 | 20.5 | 43.4 | 64.3 | 80.6 | 93.0 |
| with our rays and lines | 11.9 | 27.4 | 46.5 | 68.7 | 16.4 | 35.9 | 57.6 | 77.8 | 94.4 |
| the last one, then 10,000 steps with the lines at villa's default weight | 12.0 | 27.5 | 46.5 | 68.6 | 16.5 | 36.1 | 57.7 | 77.8 | 94.3 |
| villa's fit + repair | 19.5 | 38.8 | 54.4 | 71.7 | 26.4 | 48.4 | 64.9 | 79.8 | 90.8 |

**The same on a second window** (slices 8000–11000, 122 windings asked for; read on the hand fibres that we use for development): villa's fit 35.2 % within a quarter of a winding and 42.7 % within 42 µm; with our rays 34.0 % within a quarter of a winding and 44.2 % within 42 µm. Against sheetwalk's count villa's fit is 9.9 windings behind at winding 102 and 12.0 at winding 114, with our rays 3.0 and 3.8. The rule for this window (better than villa's fit on the hand fibres at a quarter of a winding and within 42 µm) was not met.

**The same on a third window** (slices 10700–13700, 122 windings asked for, seed 1, 20,000 steps; the 359 pieces, 10.3 m, of hand fibres between slices 11020 and 13400, which had been scored once before with other unrolls). Kept within 0.1, 0.25, 0.5 and 1 winding, and within 17, 42, 84 and 168 µm: villa's fit 14.3; 32.8; 55.8; 78.1 % and 18.6; 40.7; 63.9; 82.3 %, with our rays 12.5; 28.7; 49.3; 74.0 % and 18.5; 40.4; 63.2; 82.3 %. The differences are -4.1 points (95 % range -5.4 to -2.9) at a quarter of a winding and -0.4 points (95 % range -1.6 to 0.9) within 42 µm. The rule for this window (better than villa's fit on both) was not met. With our rays the windings lie closer together, 12.1 voxels instead of 13.9, so a quarter of a winding is a shorter way. Against sheetwalk's count villa's fit is 20.7 windings behind at winding 120, with our rays 8.8. This fit was interrupted once and went on from its saved state of step 12,000.

**The same on a second scroll** (PHerc1451, slices 9000–12000, 79 windings asked for, seed 1, 10,000 steps; the 85 held-out hand fibres, which had been scored before with other unrolls): villa's fit keeps 30.1 % within a quarter of a winding and 35.4 % within 42 µm, with our rays 31.2 % and 37.9 %. The differences are +1.1 points (95 % range -1.4 to 3.7) and +2.5 points (95 % range -0.4 to 5.3). The rule for this scroll (better than villa's fit with the same seed on both) was met, but both ranges include zero. On 1,000 automatic traces the first number changes by -0.4 points (-0.9 to +0.1), the second one by +1.1 (+0.6 to +1.6). Against sheetwalk's count villa's fit is 7.8 windings behind at winding 72, with our rays 4.7, the repaired fit 1.6. Our PC ran out of memory at step 7,667 of this fit; it went on from its saved state of step 7,000.

**How many windings to ask the fit for.** Counted the usual way (rays per angle, median over the angles) and with the solved numbers:

| Slices of PHerc0139 | 900 | 2600 | 5300 | 8000 | 10700 | 13400 | 16100 |
|---|---|---|---|---|---|---|---|
| usual count | 89 | 87 | 94 | 111 | 103 | 88 | 57 |
| with the solved numbers | 94 | 92 | 108 | 121 | 122 | 111 | 85 |

| Slices of PHerc1451 | 1800 | 3600 | 6300 | 9000 | 11700 |
|---|---|---|---|---|---|
| usual count | 72 | 70 | 73 | 75 | 70 |
| with the solved numbers | 75 | 73 | 74 | 79 | 77 |

(First slice of each window. All fits on this page were made with the usual count.)

### Compared with the team's own inputs

The usual input of villa's fit is the team's winding model v3 with surface tracks. The team has two more: traces of its automatic fibre follower, and fibres traced by hand. We gave villa's fit each of them on PHerc1451, slices 9000–12000, villa's code unchanged, one fit per row, seed 1, 10,000 steps:

| Input of villa's fit | windings short | .25 winding | .5 | 1.0 | 17 µm | 42 µm | 84 µm |
|---|---|---|---|---|---|---|---|
| usual: winding model v3, surface tracks | 7.8 | 34.9 % | 58.7 % | 80.4 % | 17.4 % | 39.8 % | 64.3 % |
| usual + 296 traces of the team's automatic fibre follower (10 m) | 8.2 | 35.1 % | 59.2 % | 80.3 % | 17.5 % | 39.9 % | 64.7 % |
| usual + half of the team's hand-traced fibres | 7.9 | 36.8 % | 61.1 % | 82.0 % | 18.4 % | 41.6 % | 66.2 % |
| our corrected rays in place of the model's | 4.8 | 35.1 % | 59.4 % | 80.8 % | 18.2 % | 41.3 % | 66.2 % |
| *for comparison: the usual fit after our repair* | 1.6 | 39.7 % | 59.7 % | 78.9 % | 25.3 % | 48.1 % | 68.2 % |

Only our rays bring more than one winding back. On the hand-traced fibres neither our rays (+0.3 points, 95 % range −0.8 to 1.4) nor the follower's traces (+0.3 points, 95 % range −1.0 to 1.5) are clearly better than the usual input. Our rays against the follower's traces: 0.0 points, 95 % range −1.3 to 1.4. Within 42 µm our rays are ahead of the usual input (+1.5 points, 95 % range 0.3 to 2.8). The repair against the fit with the follower's traces: +4.6 points, 95 % range 2.5 to 6.6; against the fit with our rays: +4.6 points, 95 % range 2.7 to 6.4.

Windings short: our number minus sheetwalk's at its winding 72, middle value over all places. The columns with % are shares of the length of 290 hand-traced fibres (10.6 m); in the third row every fibre is scored in a fit that had not read it. The 296 traces (10.0 m) come from the team's follower at confidence .1, the best of the settings we had tried before ([fibre-fit](https://github.com/TAUIL-Abd-Elilah/fibre-fit)). We looked at these hand-traced fibres for the third time here. The fit with our rays is a second run of the one [above](#villas-own-fit-with-the-solved-numbers), where it was scored on the 85 held-out fibres. The test decides nothing about the tool, and it was written down before the fits.

## Lines of writing

![One place of PHerc0139 on the team's segment, on villa's fit and on the repaired fit](../images/letters_w056.jpg)

6 cm of PHerc0139 (the team's segment w056) as one public ink model shows it on three surfaces. Pink: here the surface lies on another sheet than the
segment (more than 6 voxels, 58 µm, away). We chose this place because the difference is large: 48 % of it lies on the team's sheet on the fit, 73 % on the repaired fit. [The same picture for all 35 segments](../images/letters_all.jpg), good and bad.
These places were fixed by the amount of ink in the team's own map, before any map of ours existed. Each unroll is drawn as one of its windings, the one that carries most of the place. On average 60 % of a place
lies on the team's sheet on the fit and 75 % on the repaired fit: better in 25 places, worse in two, within 2 points in 8. This window was used while we built the tool, so it is not a clean test.

Two corrections of 26 December. Five of the 35 panels (w023, w024, w035, w036, w049) were drawn wrongly until then: half of each was pink on all three surfaces, because the drawing lost the winding number at the cut angle. The table below
does not come from these pictures. And the place we showed here before, [w045](../images/letters_w045.jpg), is one where the repair changes nothing (82 % on both).

We also counted the writing on all 35 segments the team has at slices 5320–7480:

| Surface | letters shown | letters shown and together |
|---|---|---|
| The team's segments (the most this ink model can show) | 78.7 % | 78.2 % |
| **Fit + repair** | **68.6 %** | **60.3 %** |
| Fit as it is | 65.0 % | 56.5 % |
| Repaired fit, one winding further out (control) | 24.3 % | 21.0 % |

The repair keeps 3.8 points more of the writing together than the fit alone (95 % range 1.7 to 6.3, whole segments drawn again). The team's own segments stay well ahead; the letters counted are the ones found on them.

"Together" means: letters on the one winding that carries most of a 10 × 10 mm square. Letters that jump to another sheet are lost to a reader. The ink model
is [Argus V3](https://huggingface.co/ruiconte/argus-v3), chosen on the team's segments before it saw any sheet of ours. It was trained on parts of this
scroll, so it shows where a surface lies on known writing. It is not a new reading.

**On villa's own fit with our rays** (slices 5320–7480 of PHerc0139, places and rule fixed before the run). Of the letter area 56 % lies together on villa's usual fit, 59 % on
villa's fit with our rays, 78 % on the team's segments. The gain is 2.8 points (95 % range 0.9 to 5.3). Seen afterwards: nearly all of it comes from the outer segments, w048 to w059
(45 → 54 %), where the usual fit has lost windings. Further in it hardly changes (61 → 62 %). The three places below were fixed beforehand, by the amount of ink in the team's own map. They lie
further in, and the two fits look the same there.

![Three places of PHerc0139 on the team's segments, on villa's usual fit and on villa's fit with our rays](../images/letters_rays.jpg)

## A third scroll

PHercMANB is pressed much flatter than the other two scrolls. We wrote down the settings and the rule, fitted it and ran version 1.0 once.
The repair made the fit worse: 47.5 % of the fibre length instead of 51.8 % (-4.3 points, 95 % range -6.4 to -2.6).

The reason: the winding count we gave the fit (41) was too low for such a flat scroll. The solve finds 50. So towards the outside the sheets of
the fit were up to five windings off, and version 1.0 could move a sheet by two at most. Now a sheet can move further when many points ask for it. On the same part version 1.1 kept 54.7 % (sheetwalk 52.8 %). We knew
these fibres by then, so this shows that the reason was right; it is not a test.

The test is another part of the scroll that nobody here had opened before, slices 4200–7200 (4.7 m of hand fibres), with everything fixed first
and scored once: 55.6 % with the repair, 54.8 % for the fit alone (+0.8 points, 95 % range -1.1 to 2.6). By our own rule that is no proven gain. Measured with one ruler for all (within 42 µm of the fibre's own sheet) it is
56.8 % against 51.5 % (+5.3 points, 3.4 to 7.2): the repaired unroll has more windings, so a quarter of one is shorter.
sheetwalk is better than ours here (58.4 % and 60.2 %).

### Scroll 1

PHercParis4, slices 11000–12500, 351 hand-traced fibres, 11.5 m. We never used anything of this scroll for the repair or its settings (the team's winding and surface models may have seen parts of it in training, which helps the fit and the repair alike). The part (most fibre length), the settings of version 1.2 and the rule were written down first. The one-command script made
villa's fit from automatic inputs and repaired it; read once. **Within a quarter of a winding the repair helps** (+7.5 points, 95 % range 5.1 to 9.7), and so it does within 42 µm (+7.8 points, 95 % range 5.6 to 9.9).

| % of the length within | 0.1 | 0.25 | 0.5 | 1 winding | 17 | 42 | 84 | 168 µm |
|---|---|---|---|---|---|---|---|---|
| villa's fit as it is | 14.3 | 33.5 | 57.5 | 80.5 | 20.5 | 45.4 | 70.2 | 87.4 |
| villa's fit, moved onto the papyrus | 17.7 | 35.7 | 55.8 | 79.7 | 25.3 | 46.5 | 68.7 | 86.9 |
| **fit + repair** | 21.7 | 41.0 | 60.3 | 81.3 | 30.9 | 53.2 | 74.2 | 87.8 |
| sheetwalk (public unroll) | 19.0 | 42.3 | 65.9 | 85.0 | 27.5 | 57.2 | 79.5 | 90.6 |
| AndreasHad04's unroll (1.1) | 24.4 | 50.4 | 70.5 | 82.5 | 35.4 | 64.1 | 79.7 | 85.3 |
| the team's fit (gen 19) | 37.2 | 65.0 | 76.3 | 81.2 | 41.1 | 69.1 | 79.0 | 82.8 |
| the team's fit + repair | 22.5 | 41.7 | 61.2 | 81.9 | 31.4 | 53.3 | 74.1 | 87.7 |

AndreasHad04 compared versions of their unroll on the hand marks of this scroll, as their page says. The team's fit was made with these fibres as input, so its numbers are an upper mark and no test.

**Sheets that people counted.** On the rows of points that the team numbered by hand there are 319 steps from one counted sheet to another in this window. villa's fit has 61 % of them right, the repaired fit 77 %,
AndreasHad04's unroll 80 % and sheetwalk 88 %. A step is right when both points lie on a sheet of the unroll and the numbers differ by what people counted. The team's own fit, which was made with these counts, has 76 %, after the repair 78 %.

**The repair makes the team's own fit worse.** We also ran it on the team's published fit of this scroll (gen 19): 65.0 → 41.7 % of the length within a quarter of a winding (-23.3 points, 95 % range
-26.5 to -20.1). That fit was made with hand-traced fibres and hand counts. The repair reads rays and surface tracks only, and it gives the old winding numbers almost no weight, so it loses what people
put into the fit. It ends where it also ends from the automatic fit. Use the repair on automatic fits; `init` warns when a fit was made with patches, fibres or point collections.

**A trial that also reads the hand-traced fibres comes out about level, which is not a pass.** We gave a trial version the same hand-traced fibres that went into gen 19. On these fibres it keeps 63.0 % within a quarter of a winding, gen 19 65.0 % (-1.9 points, 95 % range -4.4 to +0.3),
and 73.6 % within 42 µm of the right sheet, gen 19 69.1 % (+4.5 points, 95 % range +2.6 to +6.4). Of the counted steps, which it did not get, 79.9 % are right (gen 19: 76.2 %).
Our rule asked for a clear gain within a quarter of a winding. There is none, so the option is not in the tool.
On the automatic fit the traced fibres also help the papyrus beside them. We gave the repair one half of the fibres and looked at the other half: it goes from 41.0 to 44.7 % within a quarter of a winding (+3.6 points, 95 % range +2.0 to +5.6) and from 53.2 to 56.3 % within 42 µm of the right sheet (+3.1 points, 95 % range +1.6 to +4.8). On two more scrolls the gain was small or within chance ([the repeat](#what-did-not-help)).

**On the writing itself.** The team publishes a 3D prediction of the ink in this scan (student v12A, 26 September 2026; not our model). We drew 4,000 strokes from it, pieces of connected ink 0.5 to 6 mm across, on the same
slices, and asked the same question as for the fibres: how much of a stroke stays on one winding? Written down first: passed when it is at least 3 points more within a quarter of a winding, with a 95 % range above 0. Read once.
On villa's automatic fit the repair keeps less of the writing on one sheet (-3.3 points, 95 % range -4.1 to -2.5): **the test was not passed**. On the team's own fit the repair keeps less of the writing on one sheet (-4.7 points, 95 % range -7.7 to -2.0).

| % of the strokes within | 0.1 | 0.25 | 0.5 winding | 42 µm | covered |
|---|---|---|---|---|---|
| villa's fit as it is | 29.6 | 59.3 | 81.0 | 70.9 | 96.1 |
| **fit + repair** | 29.4 | 56.0 | 74.5 | 69.9 | 92.0 |
| sheetwalk (public unroll) | 29.3 | 56.4 | 74.8 | 68.8 | 89.9 |
| AndreasHad04's unroll (1.1) | 29.5 | 56.2 | 72.7 | 69.4 | 84.7 |
| the team's fit (gen 19) | 29.3 | 55.2 | 73.4 | 63.5 | 89.0 |
| the team's fit + repair | 26.7 | 50.5 | 67.0 | 63.0 | 83.4 |

Part of the loss is coverage: villa's fit covers 96.1 % of the strokes, the repaired sheets 92.0 %. Villa's plain fit is even the best of all six here, and it is by far the smoothest. Before snapping, a sheet of the fit jumps by more than half the distance to the next sheet at 2 % of its nodes along the turn, a repaired
sheet at 7 %. Our reading: a step cuts through a short stroke, while a long fibre gains more from right winding numbers than it loses at the steps. On whole lines of letters of PHerc0139 the repair came out ahead ([lines of writing](#lines-of-writing)).

A second public prediction (v3-78k-fullsup, 28 April), read as a check only: villa's fit 57.5 → 54.9 % (-2.7 points, 95 % range -3.4 to -1.9), the team's fit 53.3 → 49.8 % (-3.5 points, 95 % range -5.8 to -1.4).


## Same places on four unrolls

![The same place of PHerc1451 on four unrolls](../images/region.jpg)

One place of PHerc1451 on four unrolls, with the cut through the sheets below. Two more, taken in the same fixed random order:
[2](../images/region_2.jpg), [3](../images/region_3.jpg).

The places in the README are middle points of hand fibres (not the held-out ones), taken in a fixed random order. A place is used if
all four unrolls cover it. Each unroll is drawn in the scan it was made in: ours in the 2.4 µm scan (read at 9.6 µm), the public ones in the 8.64 µm scan.


## Which end of PHerc1451 is up

The team's catalogue does not
say which end of PHerc1451 is up. We take high z: then the papyrus sheets overlap left over right at their joins, as on PHerc0139, and the few
letters that a public ink map shows stand upright ([picture](../images/PHerc1451_which_way_up.png)).

## Which count is right

Added on 26 December. That afternoon an outside project, [jury](https://github.com/RaduGoga/jury) by RaduGoga, joined four published counts of PHerc0139 into one (sheetwalk, [turncount](https://github.com/YKZidan/turncount), AndreasHad04's and ours)
and published how many turns each count is off. Until then this page compared winding numbers with sheetwalk's count only. We wrote this check down before running it, and no setting depends on it.

The measure is that of the picture in the README: at every twelfth pair of crossings of the winding model's rays, the winding number of an unroll minus that of the other count, median per winding, with the innermost eight windings set to zero.
The table gives the outermost three windings with at least 200 places; − means too few. The yardstick is AndreasHad04's count (version 1.1 on PHerc0139, 1.0 on PHerc1451), in the last three rows jury's joined count.

| Slices | villa's fit | fit + repair | repair, largest on the way | sheetwalk |
|---|---|---|---|---|
| **PHerc1451** | | | | |
| 1800–3900 | −8.5 | −2.8 | −2.9 | −0.1 |
| 3600–6600 | −11.2 | −3.5 | −3.6 | −0.1 |
| 6300–9300 | −12.3 | −4.6 | −4.8 | −0.4 |
| 9000–12000 | −7.9 | −0.2 | −0.5 | +0.8 |
| 11700–14970 | −8.0 | −1.1 | −1.5 | −0.1 |
| **PHerc0139** | | | | |
| 900–2900 | −23.0 | +0.1 | +1.6 | +1.7 |
| 2600–5600 | −19.7 | +0.7 | +3.0 | +3.8 |
| 5300–8300 | −13.4 | +0.6 | +2.9 | +3.8 |
| 8000–11000 | −11.1 | +4.5 | +4.7 | +2.9 |
| 10700–13700 | −19.3 | −2.3 | −3.9 | +2.9 |
| 13400–16400 | −25.4 | −5.6 | −6.6 | +3.0 |
| 16100–19200 | −45.5 | −11.2 | −11.8 | +2.9 |
| **PHerc0139 against jury's joined count** | | | | |
| 900–2900 | −23.0 | +0.3 | +1.6 | +2.0 |
| 2600–5600 | −19.3 | +0.8 | +3.0 | +4.0 |
| 5300–8300 | −13.3 | +0.7 | +3.0 | +4.0 |

- **villa's fit loses 8 to 12 windings on PHerc1451 and 11 to 46 on PHerc0139,** against sheetwalk's count 6 to 11 and 15 to 46.
- **The repaired fit** is 0 to 5 behind on PHerc1451. On slices 900–11000 of PHerc0139 it has the same numbers up to our winding 72 and then runs up to 5 too high; on slices 10700–19200 it is 2 to 11 behind.
- **Corrected the same evening:** our first reading of AndreasHad04's unrolls had used only half of each turn. It said 1 to 3 behind on PHerc1451 and 2 to 9 on slices 10700–19200 of PHerc0139, so we had looked better than we are. The table above uses the whole turns.
- **On PHerc1451 the two other counts agree** (at most one winding apart at 95 to 99 % of the places), although one uses the winding model and the other does not. So what we are missing there is most likely our mistake.
- **On PHerc0139 they do not.** From about our winding 73 on, sheetwalk's numbers and ours are both higher than AndreasHad04's, first by one, further out by up to 5. jury leaves 96 % of AndreasHad04's numbers as they are. As far as we know nobody has counted these windings by hand: the team's published segments end at our winding 67.
- AndreasHad04's unrolls use the same winding model as ours, so they are no independent witness for mistakes of that model.
- **Added on 28 December.** AndreasHad04 has since written where these numbers do not hold. [PHerc0139](https://github.com/AndreasHad04/pherc139-unrolled): one or two too low on turns 91 to 118 above slice 16,500, about two too low on turns 1 to 10 above slice 18,000, and on turns 71 to 90 below slice 9,000 about one fibre in three is one too high.
  [PHerc1451](https://github.com/AndreasHad04/voluta-pherc1451) (their correction of 29 December): below a crack at about plane 34,900 of the 2.4 µm scan one too high on turns 20 to 51, right up to 19 and on 55 to 62, no sure number on 52 to 54 and from 63 on. So at the top of PHerc0139 we may be one or two windings further behind than the table says. We have not checked this ourselves.
- sheetwalk's author looked for the reason of its drift the same evening and comes to the same end: beyond w059 nobody can tell which count is right until people have marked something there ([docs/drift.md](https://github.com/musicowololo-source/sheetwalk/blob/main/docs/drift.md)).
- **We tried hand-traced fibres for that, and they cannot decide it.** Once around along a fibre is exactly one winding, and people traced about 150 turns beyond w059 on which all four unrolls have a number. villa's fit comes out lowest there, 0.33 windings too few per turn, but its 95 % range (−0.85 to +0.21) includes zero. We had written down before that it must lie below zero, or the test does not count.
  The other three lie between +0.19 and +0.50, with ranges just as wide: about two thirds of these fibres change by half a winding or more between their two ends, in every unroll. (Read twice with the same rule, because the first time half of AndreasHad04's turns were missing. The control failed both times.)

**jury's own check** uses pairs of points on the segments that the team has finished, and counts a pair without an answer as wrong. Right number of windings between points side by side: ours 63.8 %, sheetwalk 64.8 %, AndreasHad04 66.2 %, turncount 45.5 %, the four joined 67.1 %.
On ten windings corrected with [layerslip](https://github.com/cwklurks/layerslip): 77.0, 77.7, 80.1, 68.9 and 80.8 %. Ours is third of the four.

**Numbering on PHerc0139, up to our winding 72.** Our numbers are 8 higher than sheetwalk's. They are 9 higher than AndreasHad04's turn numbers on three quarters of the turn and 8 higher on the rest, because those turns begin at another angle. The team's segments are pieces of the spiral that begin at different angles, and [w050 is only part of a turn](#counting-windings),
  so our numbers are mostly 8 or 9 higher than their names. Most of w059 lies on our w067. [Segment by segment](names_PHerc0139.csv), for slices 5320–7480: 92 to 97 % of every segment lie within 42 µm of one of our sheets.

## What did not help

- **Hand-traced fibres as an extra input of the repair.** The sheets do follow the fibres they are given: 12 to 18 points more of those fibres stay on one winding. Does it also help the papyrus **beside** them?
  For every scroll we split the fibres into two halves (by a hash of their names), gave the repair one half and scored it on the other, then the other way round. So no fibre in this table is scored in a run that had read it.

  | Slices | hand-traced fibres | fit + repair | **with the other half of the fibres** | gain in points (95 % range) | within 42 µm of its own sheet | gain in points (95 % range) |
  |---|---|---|---|---|---|---|
  | Scroll 1 (PHercParis4), slices 11000–12500 | 351, 11.5 m | 41.0 % | **44.7 %** | +3.6 (2.0 to 5.6) | 53.2 → 56.3 % | +3.1 (1.6 to 4.8) |
  | PHerc1451, slices 9000–12000 | 290, 10.6 m | 39.7 % | **39.9 %** | +0.2 (−0.2 to 0.6) | 48.1 → 48.2 % | +0.1 (−0.2 to 0.5) |
  | PHerc0139, slices 8000–11000 | 421, 18.2 m | 50.1 % | **51.0 %** | +0.9 (0.3 to 1.6) | 62.2 → 63.1 % | +0.8 (0.3 to 1.4) |

  Scroll 1 was the first try. The other two repeat it under a rule that we wrote down before: a clear gain on both, or the option stays out. PHerc0139 gains a little, on PHerc1451 the gain is within chance. So the option is not in the tool.
  (These fibres had been scored with other unrolls before, so this is a second look. One fit per scroll.)
- **Hand-traced fibres in villa's fit instead.** villa's own fit can take them too. PHerc1451, slices 9000–12000, the same 290 fibres (10.6 m) and the same halves as above, every fibre scored in a run that had not read it:

  | Unroll | who gets the hand-traced fibres | on one winding | within 42 µm of its own sheet |
  |---|---|---|---|
  | villa's fit | nobody | 34.9 % | 39.8 % |
  | villa's fit, moved onto the papyrus | nobody | 35.2 % | 40.5 % |
  | villa's fit | the fit | 36.8 % | 41.6 % |
  | villa's fit, moved onto the papyrus | the fit | 37.4 % | 42.4 % |
  | **villa's fit + repair** | **nobody** | **39.7 %** | **48.1 %** |
  | villa's fit + repair | the repair | 39.9 % | 48.2 % |
  | villa's fit + repair | the fit and the repair | 39.5 % | 48.0 % |

  The repair without any hand-traced fibre keeps more of the length on one winding than villa's fit that had read half of the fibres (+2.9 points, 95 % range 0.6 to 5.2; against the same fit moved onto the papyrus +2.3 points, 95 % range 0.2 to 4.6). The fibres changed villa's fit itself by +1.9 points, 95 % range 1.1 to 2.9. By our rule, written down before: the fibres bring more in the repair than in villa's fit.
  With wider limits the picture changes: within half a winding there is no clear difference between villa's fit with the fibres and the repair without them (61.1 and 59.7 %), within a whole winding villa's fit is ahead (82.0 and 78.9 %).
  The fibres do not bring the lost windings back: compared with sheetwalk's count, villa's fit lacks 7.8 windings at winding 72 without the fibres and 7.9 with them, the repaired fit 1.6.
  One scroll, one fit per row, and a second look at these fibres.
- **Training the team's winding model v3 further** on crushed and split sheets, tested twice, each time against a rule written down before. The first version (28 December, crushed places of six scrolls) passed on PHerc0343P and on a part of PHerc0139 that was not in its training,
  missed the bar on PHerc0172 and Scroll 1, and two scrolls had too few crushed places. With its rays villa's own fit gained nothing on slices 5300–8300 of PHerc0139 (1 % fewer winding errors in crushed places), and our repair made 12 % fewer than the released unroll, under the bar of 15 %.
  The second version (29 December, all places, at heights no model had read) made 30 % fewer errors on PHerc0172 (95 % range −36 to −23 %) and 16 % fewer on Scroll 1, where it had been trained at other heights. On PHerc0343P, which it had to pass too, nothing is shown: 72 → 40 errors, range −82 to +83 %.
  So the tool keeps the team's v3; the second version was not tried inside the repair. [All numbers](winding_model.md), and [the places, to test any winding model on](../winding_test/).
- Feeding the automatic traces to the fit on top of the winding model's rays.
- Giving villa's own fit fewer rays where the sheets are pressed together, with the right number of windings: it still counts 32 where 35 are right
  (PHerc0139, slices 5300–8300, one fit). The same weighting repairs the count in our solve.
- Adding patches to villa's own fit with our rays (PHerc0139, slices 10700–13700, one fit, 12,427 patches). We cut the patches from our own repaired sheets, so this fit was given our result.
  Within a quarter winding it keeps 32.7 % of the hand-traced fibre length, more than with our rays alone (28.7 %) but no more than villa's usual fit (32.8 %); within 42 µm of its sheet 43.8 %, 40.4 % and 40.7 %. At the outside it is
  still 12 windings behind sheetwalk's count (usual fit 21, rays alone 9, the repair itself 5). Our rule asked for a gain over both fits.
- Starting from another public unroll instead of the fit, or averaging ours with it: no better than ours alone. (Both tried with version 1.1.)
- A second round on the three lowest windows of PHerc0139: villa's fit again with our solved rays, then the repair again. The outermost winding then lies 4.5, 8.9 and 12.8 windings behind sheetwalk's count
  instead of 4.8, 10.2 and 13.7 (the usual fit: 21.0, 28.5 and 46.2). We had set 3 windings as the least gain for making new files, so the released files stay as they are.
- Solving the windings from the winding model alone, on small cubes of its output instead of its rays, without surface tracks and without a fit. On PHercMANB (slices 4200–7200, 734 m
  of automatic traces) 57.7 % of the length lies within a quarter winding and 45.7 % within 42 µm of its sheet, against 58.1 % and 45.9 % with version 1.2. No better, but the solve
  takes half a minute instead of 17.
- Giving the surface tracks less weight when the sheets are built. On a small part of PHerc1451 it added 0.9 points within a quarter winding and 1.2 points within 42 µm; our rule asked for
  1.5 points at both.
- Repairing a villa fit that never used the winding model (spacing from the density field instead; the rays were made separately and given to the repair). One fit on each of two scrolls. Both times the length
  gain is there, but the outermost windings are cut away. Our rule asked for the full count too, so `init` still refuses such fits.
  - PHerc1451, slices 9000–12000: 29.8 → 35.1 % within a quarter winding (+5.3 points, range +1.1 to +8.9) and 34.5 → 43.3 % within 42 µm (+8.8, +5.1 to +11.6). The fit is 12 windings short at the outside, and the repair
    allowed corrections of only 6. With `largest_correction` set to 12 by hand the same solve has all windings again (1.2 behind sheetwalk at the outermost one; after the repair of the usual fit it is 1.4). We saw that only
    after the reading, so it is not a passed test.
  - PHerc0139, slices 8000–11000, with the limit at 12 from the start: 37.5 → 50.2 % within a quarter winding (+12.8 points, range +5.9 to +18.5) and 44.9 → 60.1 % within 42 µm (+15.1, +8.5 to +20.9), close to the repair
    of the usual fit (51.3 and 61.8 %). But this fit is 24 windings short at the outside, twice the limit. The repaired sheets end at sheetwalk's winding 110, those from the usual fit at 120.
- Extra evidence from the CT step across a sheet, refitting in small patches, and fitting again with only the higher winding count, without the solved rays (PHercMANB).

## Score your own unroll

It does not matter which tool made it. You need three things:

1. **The unroll** as tifxyz segments, one folder per winding, in voxels of the 2.4 µm scan. Other voxels: write their size behind the folder, `mine=path/to/segments@9.6`. The winding numbers are taken from
   a `windings.csv` (first column number, second column folder) or from the folder names (`w012`, `PHerc1451_t012`, `12`). The program prints which windings it found.
2. **Hand-traced fibres:** the team's store of the scroll, for example
   [`PHerc1451/objects-hosted-v21.vcobj`](https://dl.ash2txt.org/other/annotators/fibers_db/PHerc1451/) (325 MB).
3. **The umbilicus** of the scroll, in [`umbilicus/`](../umbilicus).

```
python -m spiralrepair.score objects-hosted-v21.vcobj umbilicus/PHerc1451.json 9000 12000 mine=path/to/segments
```

The two numbers are the slices to look at (9.6 µm each). You get, for every unroll you name:

- `kept`: share of the fibre length within 0.1, 0.25, 0.5 and 1 winding of the median winding of its fibre. We quote 0.25.
- `kept_um`: share of the length within 17, 42, 84 and 168 µm of the sheet at that winding. We quote 42 µm. An unroll that loses windings looks a little too good in `kept`, but not here.
- `coverage`: share of the length where the unroll has a sheet on both sides at all. Length without a sheet counts as not kept.

Compare unrolls only on the same fibres and the same slices. A fibre that was used to make or to tune an unroll says little about it.

## Make the numbers again

In the folder of this repository, with the villa checkout in it as `villa`, and in [villa's environment with our packages added](../README.md#two-ways-to-use-it):

```
unzip PHerc1451_inputs_z09000.zip -d data          # from https://github.com/TAUIL-Abd-Elilah/spiral-fit-repair/releases/tag/v1.2
python -m spiralrepair run jobs/PHerc1451_z09000.json
python -m spiralrepair.score objects-hosted-v21.vcobj umbilicus/PHerc1451.json 9000 12000 \
    ours=work/PHerc1451_z09000/snapped.npz --only results/heldout_PHerc1451.json
```

For PHerc0139 add `--unit 9.362`, the voxel size of the scan its public unroll was made in.
