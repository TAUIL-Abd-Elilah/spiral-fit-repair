# Twenty places of PHerc1451 where two unrolls disagree

[AndreasHad04's unroll of PHerc1451](https://github.com/AndreasHad04/voluta-pherc1451) (v1.0) and ours (version 1.2) give many places different winding numbers. At each such place
at least one of the two has changed to a neighbouring sheet. AndreasHad04 agreed to compare them blind.
**[The pictures, with a button for each answer](https://tauil-abd-elilah.github.io/spiral-fit-repair/blind/)**

**The question.** A raw horizontal cut through the scan carries three marks. At P both unrolls lie on the same sheet. Further along the winding they are one number or more apart: from
P one unroll leads to one mark, the other unroll to the other mark. Which mark lies on the same sheet of papyrus as P: a, b, or can you not tell (or neither)?

## How the places were picked

The rule was written down before any picture was made, and it treats both unrolls the same way.

1. Both unrolls are read from their published tifxyz files and cut at 275 planes, 0.46 mm apart (slices 1800 to 14970 of the 9.6 µm volume). A constant offset between the two surfaces (7 µm) is taken out.
   The two are *together* where they lie within 24 µm of each other.
2. A *place* is where two stretches of at least 0.75 mm follow each other within 3 mm along a winding, the two unrolls are together on both, and the difference of their winding numbers is not the same.
   On the second stretch both sheets in question are sheets of both unrolls.
3. We walked along our sheets and along his. Only the places that both walks find are used: 1,204.
4. P lies 0.4 mm before the end of the first stretch, a and b 0.4 mm after the start of the second. Each mark is the mean of the two unrolls' positions, so its position does not tell whose sheet it is.
5. The scan decides the rest: P, a and b must lie on papyrus, and there must be a gap between a and b, so that they are two sheets to the eye.
6. A random list with a fixed seed is taken from the top, places nearer than 5 mm to one already taken are left out. The first 38 of the list gave the 20 places: 2 were too near, 3 had a mark off the
   papyrus, 13 had no gap between a and b. Nobody dropped a place by eye.

Which letter belongs to which unroll was drawn by lot for every place. The key was written to a file together with a random salt and was not opened. Its SHA-256:

```
fd4fbd0cea0048602a62f007da593cfebc2307fc69808d1dec0edd90f0dce35b
```

## What will be counted

For every person who answers: at how many places our unroll kept the sheet, at how many his did, and how many were left open. All 20 places are published with the key and all answers, whoever is right.
We say that one of the two is ahead only if a two-sided sign test on the decided places gives p < 0.05. A second row leaves out the places that one of the two unrolls marks as doubtful itself: our `support.tif` is 0 at one of the marks (no evidence, 26 % of our area), or his `mark.tif` is 2, 3 or 4 (17 % of his area).
Nothing is tuned on these places.

## Results

Open. AndreasHad04 has not answered yet.
