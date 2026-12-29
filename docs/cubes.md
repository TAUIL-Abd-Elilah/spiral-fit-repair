# Cubes with numbered sheets

Labelling the windings of a cube on one slice is doable by hand; following 30 to 60 sheets through 500 slices is not. These cubes start you off: **512 × 512 × 512 voxels, each of our sheets with one number through all the slices**, and marks that say where to check first.

![One slice of a cube: left each sheet in its own colour with its number, right the same sheets in green, yellow and red](../images/cube.jpg)

<sub>PHerc1451, middle slice of the cube at z 7744, y 2832, x 1754. Left: the numbers. Right: green = two other public unrolls follow the same sheet, yellow = one of them, red = none.</sub>

| Cube (first voxel on level 2, 9.6 µm) | Size | Sheets | both follow it | one | none |
|---|---|---|---|---|---|
| [PHerc0139, z 5744, y 2546, x 3786](https://github.com/TAUIL-Abd-Elilah/spiral-fit-repair/releases/download/v1.3/cube_PHerc0139_z5744_y2546_x3786.zip) | 18 MB | 28 | 90 % | 5 % | 4 % |
| [PHerc0139, z 7744, y 3446, x 3007](https://github.com/TAUIL-Abd-Elilah/spiral-fit-repair/releases/download/v1.3/cube_PHerc0139_z7744_y3446_x3007.zip) | 20 MB | 33 | 66 % | 19 % | 15 % |
| [PHerc0139, z 9244, y 2524, x 2158](https://github.com/TAUIL-Abd-Elilah/spiral-fit-repair/releases/download/v1.3/cube_PHerc0139_z9244_y2524_x2158.zip) | 24 MB | 45 | 56 % | 36 % | 8 % |
| [PHerc1451, z 10244, y 1742, x 1965](https://github.com/TAUIL-Abd-Elilah/spiral-fit-repair/releases/download/v1.3/cube_PHerc1451_z10244_y1742_x1965.zip) | 23 MB | 45 | 71 % | 20 % | 9 % |
| [PHerc1451, z 5744, y 2329, x 2823](https://github.com/TAUIL-Abd-Elilah/spiral-fit-repair/releases/download/v1.3/cube_PHerc1451_z5744_y2329_x2823.zip) | 31 MB | 42 | 59 % | 30 % | 11 % |
| [PHerc1451, z 7744, y 2832, x 1754](https://github.com/TAUIL-Abd-Elilah/spiral-fit-repair/releases/download/v1.3/cube_PHerc1451_z7744_y2832_x1754.zip) | 37 MB | 59 | 65 % | 24 % | 11 % |

In every zip:

- `labels.tif`: the winding number where both other unrolls follow the sheet, **255 where a sheet is unchecked** (leave it out of training, or check it), 0 elsewhere
- `all_sheets.tif`: the numbers of all sheets, `confirmed.tif`: how many other unrolls follow them
- `segments/`: the same sheets as surfaces for VC3D
- `windings.csv`, a picture, and a README with the three lines of Python that load the matching scan

**Need more cubes?** [KOLLEMA 2](https://github.com/AndreasHad04/kollema/blob/main/kollema2/README.md) by AndreasHad04 (26 December) has 100 of them, the same size, from 29 papyri. There the winding model numbers the sheets inside each cube, and every step where the count may be one off is marked. Ours are cut out of a whole scroll, so a sheet has the same number in the cube and in the [segments](https://github.com/TAUIL-Abd-Elilah/spiral-fit-repair/releases).

## How good are they?

We tested on 24 other cubes, 12 per scroll, at random places that have hand-traced fibres, with the rule written down before. A fibre lies on one sheet, so its number should not change inside a cube. The test was: green has to reach 70 % and 90 %.

| Sheet next to the fibre | hand fibres | number stays within a quarter winding | within half a winding |
|---|---|---|---|
| **green** | 87 cm | **74 %** | **92 %** |
| yellow | 30 cm | 57 % | 80 % |
| red | 16 cm | 40 % | 63 % |

**So use the green sheets, and check the others.** We first wanted to offer all sheets as labels, but only if their numbers stayed within a quarter of a winding for 60 % of the fibre length. It was 49 % on the whole of PHerc1451 and 58 % on PHerc0139 (58 % and 64 % where our sheets reach the fibre), so we do not.

All these fibres had been used before in this project. One of the two other unrolls uses the same winding model as ours, so the two can share a mistake; the other, sheetwalk, does not.

## Any other cube

Download the segments of [PHerc1451 or PHerc0139](https://github.com/TAUIL-Abd-Elilah/spiral-fit-repair/releases/tag/v1.3) and give the first voxel, z y x:

```
python -m spiralrepair cube PHerc1451_segments_v1.3 my_cube 7744 2832 1754
```

This takes about half a minute and gives the numbers of all sheets. To keep only confirmed ones, add other unrolls that have tifxyz surfaces in the same scan, here [sheetwalk](https://github.com/musicowololo-source/sheetwalk), whose voxels are four times as large, and the axis of the scroll:

```
python -m spiralrepair cube PHerc1451_segments_v1.3 my_cube 7744 2832 1754 --other sheetwalk/windings 4 --axis umbilicus/PHerc1451.json
```

`labels.tif` then keeps what every `--other` follows; with only one it is less certain than in the ready cubes, where there were two. It works with the segments of any tool, one folder per winding, with the winding number at the end of its name.

**No time for that? [Open an issue](https://github.com/TAUIL-Abd-Elilah/spiral-fit-repair/issues) with the scroll and the first voxel of your cube, and we cut it for you.**

## Limits

- An automatic unroll, not finished labels. Even green sheets jump to a neighbour in places.
- The numbers count from the centre of our unroll. On PHerc0139 they are wrong in places from slice 10700 on (of 19200), because the unroll has too few windings there.
- A sheet is drawn about three voxels thick on the surface that the unroll follows, not as thick as the papyrus. Where sheets are pressed together, neighbours touch.
- Not all papyrus has a number: 0 means that our unroll has no sheet there, not that there is no papyrus.
- Across a gap or a hole the surface goes straight on, also where there is no papyrus.

The other two unrolls are [sheetwalk](https://github.com/musicowololo-source/sheetwalk) by musicowololo-source and those of AndreasHad04 ([PHerc1451](https://github.com/AndreasHad04/voluta-pherc1451), [PHerc0139](https://github.com/AndreasHad04/pherc139-unrolled)). The cubes hold only the comparison with them, not their sheets. Scan: Vesuvius Challenge. Licence of the cubes: CC BY-NC 4.0.
