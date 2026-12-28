# Twenty places of PHerc1451 where two unrolls disagree

[AndreasHad04's unroll of PHerc1451](https://github.com/AndreasHad04/voluta-pherc1451) (v1.0) and ours (version 1.2) give many places different winding numbers. At each such place
at least one of the two has changed to a neighbouring sheet.
**[The pictures, with both names](https://tauil-abd-elilah.github.io/spiral-fit-repair/places/)** and [all positions as a CSV](https://tauil-abd-elilah.github.io/spiral-fit-repair/places/PHerc1451_20_places.csv) (z, y, x in full voxels of the 2.4 µm scan)

**The question.** A raw horizontal cut through the scan carries three marks. At P both unrolls lie on the same sheet. Further along the winding they are one number or more apart: from
P one unroll leads to the mark "AndreasHad04", the other to the mark "Abd Elilah". Which of the two lies on the same sheet of papyrus as P, or can you not tell (or neither)?

## How the places were picked

The rule was written down before any picture was made, and it treats both unrolls the same way.

1. Both unrolls are read from their published tifxyz files and cut at 275 planes, 0.46 mm apart (slices 1800 to 14970 of the 9.6 µm volume). A constant offset between the two surfaces (7 µm) is taken out.
   The two are *together* where they lie within 24 µm of each other.
2. A *place* is where two stretches of at least 0.75 mm follow each other within 3 mm along a winding, the two unrolls are together on both, and the difference of their winding numbers is not the same.
   On the second stretch both sheets in question are sheets of both unrolls.
3. We walked along our sheets and along theirs. Only the places that both walks find are used: 1,204.
4. P lies 0.4 mm before the end of the first stretch, the two marks 0.4 mm after the start of the second. Each mark is the mean of the two unrolls' positions.
5. The scan decides the rest: P and both marks must lie on papyrus, and there must be a gap between the two marks, so that they are two sheets to the eye.
6. A random list with a fixed seed is taken from the top, places nearer than 5 mm to one already taken are left out. The first 38 of the list gave the 20 places: 2 were too near, 3 had a mark off the
   papyrus, 13 had no gap between the two marks. Nobody dropped a place by eye.

## The names

At first the marks carried the letters a and b, drawn by lot for every place, and the key was closed. [The page of that time](https://github.com/TAUIL-Abd-Elilah/spiral-fit-repair/blob/8316980/docs/blind_PHerc1451.md) gives its SHA-256.

**On 26 December 2026 the names were put on the pictures, before AndreasHad04 had answered.** Abd Elilah decided this. The reason: AndreasHad04 goes through the places in the scan and has their own unroll at hand,
so they can look up their own mark at any time. A closed key would have hidden nothing from them. So we do not call these answers blind. The 20 places are the same as before.

**How AndreasHad04 then looked,** as they wrote on the same day (07:20 and 08:04 UTC): a script shuffled the two marks for them, so that they did not see whose is whose while they looked, and they wrote their answers down before they
opened the key. At places 1, 10 and 16 they could guess it.

The key with its random salt is [here](places_PHerc1451_key.json). Its SHA-256 is still the one published before:

```
fd4fbd0cea0048602a62f007da593cfebc2307fc69808d1dec0edd90f0dce35b
```

Two sets of answers were saved while the key was closed. We held them back until AndreasHad04 had answered, so that nobody was led by them.

| Answers by | saved on 26 December | SHA-256 of the file |
|---|---|---|
| sheetwalk's published mesh: which mark does it put on the sheet of P? A program, not a person, and we compared our unroll with it while we made version 1.2 | 02:26 UTC | `b4bf870c4f6fe8dc64b66fd5744db149808e46bf1f20c1457dfd8de0541f3421` |
| Claude, the AI assistant that works on this project, by eye from the pictures alone | 07:05 UTC | `5fcf93522a159901a667573edac3b2e027711cc2333709cf789bde99245ef3c3` |

## The long lists

Rules 1 to 4 without the look into the scan, as CSV files in the same format, with the winding numbers of both unrolls at every mark. Nobody has looked at these places by eye.

- [PHerc1451](https://tauil-abd-elilah.github.io/spiral-fit-repair/places/PHerc1451_all_places.csv): 1,195 places, the first 20 are the ones above. 9 of the 1,204 were left out because a mark was not clearly on its own unroll's sheet.
- [PHerc0139](https://tauil-abd-elilah.github.io/spiral-fit-repair/places/PHerc0139_all_places.csv): 9,811 places against [AndreasHad04's unroll of PHerc0139](https://github.com/AndreasHad04/pherc139-unrolled), version 1.1. These meshes lie in the 9.362 µm volume,
  so they were moved into the 2.4 µm scan first, and *together* means within 38 µm here. The file gives the positions in both volumes. 363 places were left out for the same reason as above.

## What will be counted

For everyone who answers: at how many places our unroll kept the sheet, at how many AndreasHad04's did, and how many were left open. Each set of answers has its own row, they are not added up.
All 20 places are published with all answers, whoever is right. We say that one of the two is ahead only if a two-sided sign test on the decided places gives p < 0.05. A second row leaves out the places that one of
the two unrolls marks as doubtful itself: our `support.tif` is 0 at one of the marks (no evidence, 26 % of our area), or their `mark.tif` is 2, 3 or 4 (17 % of their area).
Nothing is tuned on these places.

## Results

**AndreasHad04's unroll is ahead.** They went through all 20 places in the scan on 26 December. Their unroll stays on the sheet of P at 10 places and ours at 1, place 18. At the other 9 they could not tell.
Thank you for the work!

| Answers by | theirs stays on the sheet | ours stays | open | sign test |
|---|---|---|---|---|
| AndreasHad04, by eye in the scan | 10 | 1 | 9 | p = 0.012 |
| the same without places 10 and 16, where they could guess the names (this row was not in the rule) | 8 | 1 | 11 | p = 0.039 |
| sheetwalk's mesh, a program, key closed | 12 | 3 | 5 | p = 0.035 |
| [OneSheet](https://github.com/praysimanjuntak/onesheet/blob/main/docs/unwrapping.md#a-referee-between-two-unrollings)'s `follow_sheet.py`, a program, run and published by its author | 12 | 1 | 7 | p = 0.003 |
| Claude, by eye from the pictures, key closed | 12 | 5 | 3 | p = 0.14, no difference shown |

**OneSheet** by praysimanjuntak follows the sheet from P and knows nothing of the two unrolls. Its author tried it on these places the same day and wrote the rule down before the run; AndreasHad04's answers were already public then.
At the 11 places that AndreasHad04 decided it gives the same answer at 9 and never the opposite. We took the answers from [its table](https://github.com/praysimanjuntak/onesheet/blob/main/results/follow-referee-PHerc1451.csv) (CC BY-NC 4.0) and did not run the program.

At two of the open places (11 and 15) two programs of theirs say that their unroll is right. They could not decide them by looking and asked to keep them apart, so they count as open.
Without the places that one of the two unrolls marks as doubtful itself, only 6 are left: theirs 5, ours 0 (AndreasHad04), 3 and 1 (sheetwalk), 4 and 2 (Claude). That is too few to say anything.

These are only places where the two unrolls differ. The count says who is right where they differ, not how much of either unroll is right.

**Where our unroll leaves the sheet.** We followed our sheet from P through every step of the tool. At all 10 places where theirs stays, the change is already in the corrected winding numbers; moving the sheets onto the papyrus made none of them.
At 4 of them (6, 12, 16, 20) villa's fit had the jump before and the repair kept it. At 2 (4 and 5) the fit was right and our correction made the jump. At the other 4 it is not clear which sheet the fit follows.
Over all 1,195 places of PHerc1451, where nobody has checked yet who is right: the fit already went the way of our unroll at 349, the way of theirs at 230, and at 616 it is not clear which sheet the fit follows.
(Clear means: the fit passes within 48 µm of P and of one mark, and at least twice as far from the other.)

**What a third unroll says at all places.** sheetwalk's unroll is by another author and made in another way. At every place of both full lists we asked its mesh which of the two marks lies on the winding of P, by the same rule as for the 20 places:

| | places | theirs stays | ours stays | can't tell |
|---|---|---|---|---|
| PHerc1451 | 1,195 | 559 | 291 | 345 |
| PHerc0139, slices 900–10700 | 4,443 | 2,208 | 1,066 | 1,169 |
| PHerc0139, slices 10700–19200, where our winding numbers are known to be wrong | 5,368 | 2,894 | 975 | 1,499 |

sheetwalk can be wrong too, and places next to each other are not independent, so there is no error range here. The [page with all places](https://tauil-abd-elilah.github.io/spiral-fit-repair/places/all/) shows this answer at each place and can filter by it.
As files: [PHerc1451](https://tauil-abd-elilah.github.io/spiral-fit-repair/places/PHerc1451_all_places_sheetwalk.csv), [PHerc0139](https://tauil-abd-elilah.github.io/spiral-fit-repair/places/PHerc0139_all_places_sheetwalk.csv).

**What hand-traced fibres say.** A fibre lies in one sheet. So where a fibre that people traced runs from P to one of the marks, that mark is on the sheet of P. In the team's fibre stores of 24 December this happens at 94 places of the two lists (none of the 20 above):

| | places decided | fibre goes with theirs | fibre goes with ours |
|---|---|---|---|
| PHerc1451 | 21 | 11 | 10 |
| PHerc0139 | 73 | 40 | 33 |

So here it is about even, while their eye, OneSheet and sheetwalk go their way more often. The rule: the fibre passes P within 40 µm across and 0.3 mm along the sheet and one mark within 28 µm and 0.22 mm, and it stays at least 66 µm away from the other mark. With other
limits at P (28 and 220 µm, 80 and 300 µm, 60 and 500 µm) it is 11 : 4, 16 : 13 and 18 : 19 on PHerc1451, and 22 : 22, 50 : 47 and 63 : 64 on PHerc0139, theirs first. People trace fibres where they can see them, so these are not the hardest places. AndreasHad04 used the fibres of PHerc0139 to choose between settings, as their page says; we used a small part of them.
[The 94 places with the names of the fibres](https://tauil-abd-elilah.github.io/spiral-fit-repair/places/places_fibres_through_P.csv): a small test set with known answers for any tool that follows sheets. praysimanjuntak had the idea to let fibres decide on this list first, in [OneSheet](https://github.com/praysimanjuntak/onesheet/blob/main/docs/unwrapping.md#a-referee-between-two-unrollings). Its [hundred places on PHerc0139](https://github.com/praysimanjuntak/onesheet/blob/main/src/winding/plans/follow-hundred.md) were picked by a different rule; 16 of them are also in our list, and both give the same answer at all 16.

**Correction (27 December).** praysimanjuntak [measured](https://github.com/praysimanjuntak/onesheet/blob/main/results/follow-referee-his-starts.csv) how far the fibre passes from the sheet through P at the other 78 places. At 50 it is more than 20 µm, and at 21 of them the scan shows a clear gap between the two. There the fibre says nothing about the sheet of P, so our limit of 40 µm was too wide. At the 28 places where both lie on one sheet it is 16 for AndreasHad04 and 12 for us, about as even as before. On the 78 places OneSheet's own answers were right at 28 of 51, so its author now calls them a hint and not a referee. Read the OneSheet column below the same way.

Place by place, whose unroll stays on the sheet of P (– = could not tell; the number is how sure they are, from 0 to 1). The notes are AndreasHad04's own words:

| Place | AndreasHad04 | sheetwalk | OneSheet | Claude | AndreasHad04's note |
|---|---|---|---|---|---|
| 1 | –, could guess the names | ours | – | ours | P lies on the border between two sheets |
| 2 | – | – | theirs | theirs | the layers are too blurred here to follow one |
| 3 | – | theirs | theirs | – | one line runs along the lower edge of the band of P, the other inside it |
| 4 | theirs (0.65) | theirs | theirs | ours | the line of Abd Elilah crosses a gap on two of three planes, on the third a thin skin leads over |
| 5 | theirs (0.70) | ours | – | theirs | the layer of P goes on with the line of AndreasHad04, the other one comes to a loose thin sheet |
| 6 | theirs (0.88) | theirs | theirs | theirs | the sheet of P dips and rises again, the line of Abd Elilah goes on to the next one there |
| 7 | – | theirs | – | – | the sheet is torn between P and the marks |
| 8 | theirs (0.98) | theirs | theirs | theirs | the line of Abd Elilah crosses an open gap |
| 9 | theirs (0.90) | theirs | theirs | theirs | the line of Abd Elilah crosses the gap on one side of the sheet |
| 10 | theirs (0.90), could guess the names | – | – | theirs | all layers of P go through a narrow spot, the line of Abd Elilah stays outside of it |
| 11 | – (two programs of theirs: theirs) | theirs | theirs | theirs | the sheet ends in two thin lines and both unrolls cross a gap, not decided by looking |
| 12 | theirs (0.85) | – | theirs | theirs | the line of Abd Elilah changes to the neighbour where the two touch |
| 13 | – | – | – | theirs | a loose piece lies between two sheets here |
| 14 | theirs (0.95) | theirs | theirs | theirs | the line of Abd Elilah drops to the next sheet |
| 15 | – (two programs of theirs: theirs) | theirs | theirs | theirs | P lies where a band splits in two, not decided by looking |
| 16 | theirs (0.85), could guess the names | theirs | theirs | ours | the line of Abd Elilah climbs along a thin thread to the next sheet, on three planes |
| 17 | – | theirs | – | – | too many layers in between, I lost the sheet |
| 18 | ours (0.85) | ours | ours | ours | the line of AndreasHad04 changes to the next sheet where the two touch |
| 19 | – | theirs | – | theirs | sharp bend |
| 20 | theirs (0.65) | – | theirs | ours | the sheet goes on between two gaps, the line of Abd Elilah sinks into a damaged piece |

As a file: [PHerc1451_20_answers.csv](https://tauil-abd-elilah.github.io/spiral-fit-repair/places/PHerc1451_20_answers.csv). The two sets that were saved while the key was closed, as they were saved, with letters: [sheetwalk](places_PHerc1451_sheetwalk.json), [Claude](places_PHerc1451_claude.txt).
Four people or programs have looked so far. More answers are welcome: [the pictures](https://tauil-abd-elilah.github.io/spiral-fit-repair/places/) keep the answers hidden until you ask for them.
