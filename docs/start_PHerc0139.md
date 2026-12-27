# Five windings of PHerc0139 to start from

The team's published segments of PHerc0139 end at w059, which lies mostly on winding 67 of our numbering. This pack holds the **next five windings, w068 to w072**, ready for VC3D: slices 900 to 10700, 486 cm² of papyrus, and marks that say **where to check first**.

**[Download, 220 MB](https://github.com/TAUIL-Abd-Elilah/spiral-fit-repair/releases/download/v1.3/PHerc0139_start_w068-w072_z00900-10700.zip)**

![Winding 70: the papyrus in the scan, an ink map with rows of writing, and a map that is mostly green](../images/start_w070.jpg)

<sub>w070, about 10 × 10 cm. Green: two other public unrolls lie on the same sheet here, with the same count. Yellow: one of them. Red: none; the large red patch is a hole in the papyrus. Dots: places to check, red ones first.</sub>

| Winding | cm² | both confirm it | one | none | places to check first | other places |
|---|---|---|---|---|---|---|
| w068 | 94 | 82 % | 10 % | 8 % | 5 | 6 |
| w069 | 96 | 81 % | 10 % | 9 % | 4 | 5 |
| w070 | 98 | 72 % | 15 % | 12 % | 19 | 8 |
| w071 | 99 | 64 % | 20 % | 16 % | 33 | 44 |
| w072 | 99 | 46 % | 28 % | 26 % | 39 | 34 |

**What the colours are worth.** We wrote down beforehand that they stay out of the pack unless green is at least 10 points better than red. On these five windings hand-traced fibres stay within a quarter of a winding for 61 % of their length where the map is green (1.3 m), 42 % where it is yellow (0.3 m) and 30 % where it is red (0.15 m).
Green against everything else: +22.8 points, 95 % range 16.4 to 28.8. All these fibres had been used before.

**Why only five.** From w073 on, only about half of a winding is confirmed. Those windings are in [version 1.3](https://github.com/TAUIL-Abd-Elilah/spiral-fit-repair/releases/tag/v1.3), without this check.

**Open it in VC3D:** make a project for scan 20260102150214, close VC3D, unzip the pack and import it with villa's own tool. In our test this took 12 seconds, with 0 problems:

```
vc_object_ingest --db my_project.vcobj --author YOU --derive-uuids NAMESPACE --volume-uuid 20260102150214 --scale-factor 1 \
    --surface segments --point-collections places_to_check.json
```

`NAMESPACE` is any UUID. The 197 places come as three groups of points. `places_to_check.csv` has the same places with the position on both sheets.

**Limits.** Nobody has counted these windings by hand. AndreasHad04's unrolls use the same winding model as ours, so the two can share a mistake; sheetwalk uses neither that model nor a spiral fit. The ink model ([Argus V3](https://huggingface.co/ruiconte/argus-v3) by ruiconte) was trained on parts of this scroll, so this is not a new reading.

**Whose work.** The segments are cut from our version 1.3. The two other unrolls are [sheetwalk](https://github.com/musicowololo-source/sheetwalk) and [AndreasHad04's](https://github.com/AndreasHad04/pherc139-unrolled); the pack holds only the comparison with them, not their sheets. Scan: Vesuvius Challenge. Licence of the pack: CC BY-NC 4.0.

Do you need another part of the scroll like this? Open an issue with the windings and slices.
