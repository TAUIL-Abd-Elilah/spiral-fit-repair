# Related work

The public unrolls we compare with are by GreenTomato5, ufsm, [AndreasHad04](https://github.com/AndreasHad04/pherc139-unrolled) and sheetwalk.

**The team's own pipeline.** Since 29 December villa holds the team's whole [fibre winding pipeline](https://github.com/ScrollPrize/villa/blob/main/vesuvius/docs/wgraph-unwrap-pipeline.md), as used for Scroll 1. It traces millions of fibres through a scan,
asks a classifier at every crossing how many windings lie between the two fibres (0, 1, 2, 3, or 4 and more), and solves one winding number for every fibre ([vc_wgraph](https://github.com/ScrollPrize/villa/blob/main/vesuvius/docs/wgraph-quickstart.md)).
With it the team numbered all of Scroll 1 without any manual input. What is published ends with the numbers of the fibres and, as a look at them, the flattened fibres and short sections of the sheet; a full scroll it "does not yet unwrap". Tracing Scroll 1 took 82 hours with 112 workers, and one step of its small test needs about 260 GB of memory.
Ours is the same kind of solve with another start and another end: it takes a villa spiral fit that is already there, needs no fibre tracing of the whole scan, runs on one PC, and writes the repaired sheets as flat segments. We have not compared the two.

**Earlier work on the same idea.** [lattice-unroll](https://github.com/mrwatts88/lattice-unroll) by Matt Watts (November, MIT) solved whole winding
numbers exactly before us: from the surface tracks alone, without a fit, and it writes one surface per winding.
[vc-fold-repair](https://github.com/matticusfinch/vc-fold-repair) by matticusfinch (October, MIT) repaired finished villa fits before us: in the folded parts of Scroll 1 it moves the
sheets onto the line of the surface prediction that its winding count picks, and there it cuts the share of badly placed pieces by about 40 %. By its own README it does not change which
winding a sheet belongs to; that is the part we solve.
[wraplink](https://github.com/rotem4997/wraplink) by rotem4997 solves winding steps between surface pieces and gives them **to** the fit.
[winding-field](https://github.com/LimeGS/winding-field) by LimeGS and [HercUnwrap](https://github.com/jimmylomro/hercUNet) by JaimeLomRo go from a
continuous winding field to sheets instead of fitting a spiral, and AndreasHad04 numbers the tiles of the winding model with minimum
cuts ([PHerc0139](https://github.com/AndreasHad04/pherc139-unrolled), [PHerc1451](https://github.com/AndreasHad04/voluta-pherc1451)); on the hand fibres these unrolls are ahead of ours. Since 29 December there is one of [PHercMANB](https://github.com/AndreasHad04/voluta-phercmanb), too, 48 turns: with our scorer AndreasHad04 finds 65.1 % of the hand-traced fibre length within a quarter of a winding (whole scroll, settings chosen with these fibres; we have not measured it). What is different here: the solve uses winding-model rays, tracks, fibre traces and the fit together, with
weights measured from the data; it corrects a villa fit, so every winding stays one whole sheet; and it is tested on hand-traced fibres.

**Tools of this month that count windings without a spiral fit.** [sheetwalk](https://github.com/musicowololo-source/sheetwalk) works without a fit: it cuts a winding field out of the
team's surface and density maps with exact minimum cuts, on 19 scrolls, gives a confidence with it, and also writes numbered patches and lines for villa's
fit. [turncount](https://github.com/YKZidan/turncount) by Youssef Zidan numbers the pieces of the surface prediction with minimum cuts, tests which numbers are
sure, and writes winding lines for the fit. [HerculeX](https://github.com/adambetka2/herculex) by Adam Betka solves whole winding numbers slab by slab, stitches them
into one strip and reads the ink. [SpiraFolia](https://github.com/saksham-loonker/SpiraFolia) by saksham-loonker (25 December) numbers patches of the surface prediction with a minimum cut, writes flat pieces and winding constraints for
villa's fit. By its own rule 91.5 % of the points it covers on the team's traces of PHerc0139 lie on the right turn, against 88.8 % for sheetwalk; it has not measured ours. [scrollturns](https://github.com/NikhilGogu/scrollturns) by Nikhil Gogu gives every place of a scroll one turn number, writes the surfaces of all
turns (PHerc0332, PHerc1667 and five sixths of Scroll 1), and also rays, patches and turn numbers for villa's fit. With its rays and patches added, villa's fit of PHerc0332 brings 68.2 %
of the points on hand-traced test lines within a quarter turn, against 60.0 % for the team's best published fit; its rays alone gave no gain there.
[windvote](https://github.com/Polymindefinitivo/windvote) by Polymindefinitivo (26 December) gives every place a winding number by an exact vote of the winding maps and fibres, on two processor cores, lays the whole sheet of
PHerc0332 and PHerc1667 flat, writes rays for villa's fit and lists the places where a mesh changes sheet. On the same lines of PHerc0332 it brings 65.3 % of the points within a quarter turn; its README says that part of it was tuned on them.
[vesuvius-wraps](https://github.com/axquiles/vesuvius-wraps) by axquiles (25 December) numbers every line of the surface prediction in one solution for the whole scroll and writes the winding
store for villa's fit from it; on 3,072 slices of Scroll 1, 93.1 % of the neighbouring sheets that people counted come out one apart.
[DETOUR](https://github.com/let-the-dreamers-rise/detour) by let-the-dreamers-rise (25 December) numbers the turns of a closed scroll without hand marks, finds the papyrus that the published layers leave out and reads the ink on it. By our scorer its unroll of the whole PHerc0139 keeps 39.6 % of the
fibre length on most of the height, the same as our repaired fit, and less than it on two smaller parts (45.3 against 48.4 % and 40.0 against 51.5 %).
[sheetrays](https://github.com/hau1123/sheetrays) by hau1123 (25 December) numbers every visible sheet from the surface prediction, lays whole windings flat without a fit and writes villa's inputs, on the processor.
[max-unroll](https://github.com/SuperOptimizer/max-public) by SuperOptimizer (24 December) reads the team's winding model at two scales, solves one winding field for the whole scroll and links the sheets with minimum cuts; the author's [folder](https://dl.ash2txt.org/community-uploads/forrest/) has whole
flat surfaces with ink maps of most prize scrolls and also of PHerc0139 and PHerc1451, which we have not measured.
[pelurus](https://github.com/neimasilk/pelurus) by neimasilk (31 December) solves one count for a window from the team's winding model and gives villa's fitter rays, patches, turn numbers and an outer shell. With our scorer its author finds its own surfaces ahead of our repaired fits:
41.7 against 35.9 % at the first reading on slices 9000–12000 of PHerc1451, 61.8 against 55.6 % on slices 4200–7200 of PHercMANB.
[TurnLinks](https://github.com/marttibot/turnlinks) by marttibot (27 December) solves the numbers of a whole scroll again within seconds after every fibre that somebody traces in VC3D and shows the corrected sheet there. It lives from a person who traces; ours runs without one.
Ours starts from the villa fit you have and gives it back repaired.

**Others that repair a finished fit.** [restack](https://github.com/mucunfo/scroll-tools/tree/main/restack) by mucunfo (25 December) has the same aim as ours: it works out from the surface prediction which winding every piece of papyrus belongs to and moves each winding of the fit back onto its own sheet, on the processor.
On the published fit of PHerc0814 the share of reference points on their own winding goes from 20.6 to 46.3 % (a tuned result on a mostly automatic reference, as the author says). [rollcall](https://github.com/passhatk/rollcall) by passhatk (30 December) moves every winding of a fit to the written side of a sheet near it and shows
the sheets that have no winding. It keeps the winding numbers, so it could follow our repair; nobody has tried that. We have compared ours with neither. [RectoBridge](https://github.com/sqa2022/rectobridge) by sqa2022 (27 December) fills gaps in finished surfaces from their geometry and the scan;
by our scorer its edition of AndreasHad04's unrolls keeps 2 to 4 points more of the fibre length.
Tools for single segments: [layercount](https://github.com/arandomhooman/layercount) numbers all sheets around one click and lays the clicked one flat, [layerslip](https://github.com/cwklurks/layerslip) finds and undoes sheet switches, [turnsplice](https://github.com/NunoPais04/turnsplice)
puts the right piece of the neighbouring segment where one has changed sheets, [herculaneum-first-pass-sheets](https://github.com/ArcheyChen/herculaneum-first-pass-sheets) has sheetwalk's windings of eight more scrolls and a tool to repair the places where such a sheet jumps, [papyrus-ridge-tracer](https://github.com/waleed2247/papyrus-ridge-tracer) repairs GrowPatch patches just past a checked edge where two tracers disagree, [sheet-guard](https://github.com/archie-fox/sheet-guard)
repairs tifxyz segments, and [SheetSnap](https://github.com/Ranashubham19/vesuvius-sheetsnap) moves a finished mesh onto the papyrus
without letting it cross itself, the same kind of step as our snapping. [tifxyz-remesh](https://github.com/SCDO-MEL/tifxyz-remesh) by SCDO-MEL (26 December) gives a tifxyz segment an even grid with an as-rigid-as-possible layout. Our `flatten` does the same with the same known method, and theirs was out first.
[REFINA](https://github.com/abrahambohorquez/refina-vesuvius) by Abraham Bohorquez (26 December) solves that step exactly, as one minimum cut, and tested it on two scrolls we have never worked on: the share of ATLAS-15k points within 2 voxels of the surface
goes from 40.4 to 57.5 % on PHerc1203 and from 37.8 to 55.0 % on PHerc1218. It leaves the winding numbers as they are, takes any tifxyz and could therefore also run on repaired sheets; we have not tried that.
Four more that work on surfaces: [sheetlock](https://github.com/Lishishui/sheetlock) by Lishishui (25 December) traces several neighbouring windings together so that they cannot cross, [scroll-logismos](https://github.com/bianhai-111/scroll-logismos) by bianhai-111 (27 December)
mends holes, crossings and doubled windings of tifxyz segments, [SheetFlow](https://github.com/James-Dunn/SheetFlow) by James-Dunn (26 December) grows a patch from one point and shows the second candidate beside it, and [sheet-follower](https://github.com/mtom123/sheet-follower) by mtom123 (29 December) follows one sheet from a point through crushed places, guided by the team's DINOvol network, and writes points of the same winding for the fit.

**Several counts joined into one.** [jury](https://github.com/RaduGoga/jury) by RaduGoga (26 December) lets published winding counts vote on the steps between neighbouring points: four counts of Scroll 1, and four of PHerc0139, **where our unroll is one of them**. On five slabs of Scroll 1 that had no part in its settings
the joined count is right on 87.9 % of the pairs in rows that people counted and on 92.1 % on verified patches, each better than the best single count (85.3 and 85.4 %). On PHerc0139 the gain is less than a point. It also publishes how many turns to add at every point of our sheets, and
[that says where our numbers run too high](test.md#which-count-is-right).

**Patches for the fit that nobody had to check by hand.** [OneSheet](https://github.com/praysimanjuntak/onesheet) by praysimanjuntak grows patches from the team's surface tracks, leaves out those that lie
on two sheets and numbers the windings between the others with lattice-unroll. On three windows of Scroll 1 villa's fit then has 66 to 80 % of the points that people marked on the right winding, against 56 to 75 % with
patches checked by people. [sheetvote](https://github.com/samvsnvsn/sheetvote) by samvsnvsn traces every place several times and cuts the traces where they disagree. In the mean of the same three windows it reports 76.5 % with sheetwalk's winding numbers and 71.3 % with a count of its own, against 68.3 % with patches checked by people, and it has such an input ready for all 13 prize scrolls. Both work before the
fit, ours after it. We have not tried them together. Its `follow_sheet.py` follows one sheet from a point; the author [ran it on our 20 places](places_PHerc1451.md#results), where it mostly goes with AndreasHad04's unroll and not with ours. OneSheet also found that villa's fit throws away the surface tracks near every patch unless `track_exclusion_radius` is set to 0.

**Better settings and patches for villa's own fit.** [protonjls](https://github.com/protonjls/villa/tree/pherc0332-flow-resolution/wsm_v3/patch_snap) (26 December) fits PHerc0332 with a finer flow lattice (16 instead of 32) and moves the patches by at most 5 voxels onto the ridges of the winding model before the fit: 57 → 64 % of the points
on 51 lines that people traced lie within a quarter winding, with two seeds. On a window of Scroll 1 the patch step brought no clear gain in winding accuracy, as the author says.
[spiral-refine](https://github.com/ahs19/spiral-refine) by ahs19 (29 December) also repairs a finished villa fit, on the processor: it solves winding numbers for the surface tracks and shifts the fit smoothly towards them, without new weights.
On PHerc0332 the points within a quarter turn on the same 51 lines go from 60.0 to 63.4 %, and there are less than half as many jumps. It is made for that one fit; ours takes any villa fit and writes the sheets as flat segments. We have not compared the two.

Related work, different place in the pipeline: [vesuvius-windsync](https://github.com/mevlanayalcin/vesuvius-windsync) turns
rays into a smooth winding field that is given **to** the fit; [cohomowind](https://github.com/ScrollPrize/villa/issues/3098) solves
windings on surface-prediction sheetlets; [windcon](https://github.com/praysimanjuntak/windcon) and
[wsm-v3-bridge](https://github.com/ToukoUrsin/wsm-v3-bridge) make the rays such a fit needs. [winding-bridges](https://github.com/NicholasWierenga/vesuvius-winding-bridges)
by NicholasWierenga proposes pairs of points that belong on one winding; in 30 villa fits on two slabs of PHerc0139 they put 5.4 and 6.0 points more of the withheld trace length within a quarter turn than horizontal
traces alone. [gyre](https://github.com/conjfrnk/gyre) by conjfrnk (29 December) counts the turns between points without a winding model and writes them as relative windings; with them villa's fit of 5.5 mm of Scroll 1 gets 96 % of 286 marks that people set right, without them 71 %. [curlwind](https://github.com/Lishishui/curlwind) by Lishishui (25 December) makes such rays on the processor, without a neural model, from the surface prediction and the scan. In villa's fit of 256 slices of Scroll 1 (three seeds),
its rays mixed half and half with the team's got 32.7 % of the winding steps that people counted exactly right, the team's alone 31.5 %. wsm-v3-bridge also read the winding direction of a scroll before any fit, four days before our `direction` command.
It replaces the repair step of our October tool [winding-audit](https://github.com/TAUIL-Abd-Elilah/spiral-winding-audit), which moved
single nodes onto the nearest predicted sheet without deciding which winding that sheet belongs to.

**Numbered sheets to train on.** [KOLLEMA](https://github.com/AndreasHad04/kollema) by AndreasHad04 (25 and 26 December, MIT) numbers the sheets of 58,228 crops of 192 voxels from 40 papyri and of 100 cubes of 512 voxels from 29 papyri, starting from the team's winding model, and marks where the count may be one off. [Our six cubes](cubes.md) are cut out of two repaired whole scrolls.

**Other tools that score a fit.** [spiralfiteval](https://github.com/jo-tud/spiralfiteval) by Johannes Pfeffer (October, MIT) scores finished spiral fits from their meshes: slips to a neighbouring winding on the winding chains that people marked on Paris 4,
two windings on one sheet, and the distance to the team's evaluation fibres. Our scorer reads any unroll, also one made without a spiral fit, and measures along hand-traced fibres of any scroll that has them.
