# The inputs of a job

A job file names what one window of a scroll needs. `python -m spiralrepair init` writes it from the checkpoint of your fit. Paths are
relative to the job file. Heights are in **fit voxels**, the voxels villa's
spiral fit works in (level 2 of a 2.4 um scan, 9.6 um; level 0 of a 9 um scan, see `fit_volume_level`). Points in files are in level-0
voxels unless said otherwise.

| key | what it is |
|---|---|
| `name`, `z` | name and height range of the window, for example `[9000, 12000]` |
| `sense` | +1 or -1: does the winding number go up or down when the sheet passes the scroll angle -pi / +pi? +1 on PHerc1451, -1 on PHerc0139. With the wrong sign the solve breaks far more links; try both on a new scroll and keep the lower `broken weight` |
| `umbilicus` | villa's `umbilicus.json` |
| `checkpoint` | `checkpoint_fitted.ckpt` of the finished spiral fit |
| `villa` | a villa checkout; the fit is read with its own `spiral-fitting` code (tested at commit 3f7e0de5) |
| `site` | optional: folder with villa's built native modules, if they are not installed |
| `rays` | the winding-inference store the fit reads (sheet crossings along rays) |
| `tracks` | output of villa's `extract_surface_tracks.py` |
| `fibres` | optional: output of `python -m spiralrepair.fibres` |
| `ct` | level 2 of the CT zarr (level 0 of a 9 um scan), a folder or the public URL |
| `fit_volume_level` | optional: the same value as in the fit; 2 (default) for a 2.4 um scan, 0 for a 9 um scan |
| `rmax` | radius in fit voxels that holds the whole scroll (2060 on PHerc1451, 3300 on PHerc0139) |
| `work` | folder for everything this job writes |
| `neighbour`, `borrowed_rays` | for a scroll in several windows, see below |
| `papyrus_threshold`, `sheet_profile` | optional: measured from the CT when missing |
| `largest_correction` | optional: how many windings a sheet may move. When missing it is 2, or 6 when more than 10 % of the solved points ask for more than 2 |
| `weights` | optional: other link weights than `spiralrepair/weights.json` |
| `volume` | optional: `scroll`, `volume` and `voxel_um` for the tifxyz segments, and `z_top_to_bottom` (true or false): does z run from the top of the scroll to its bottom? |

The segments use the layout of villa's own exports: the outermost end of a winding is in column 0 and the top of the scroll in row 0, so
text reads the right way round. The catalogue says that z runs downwards on PHerc0139 and leaves it open for PHerc1451. All scrolls are
wound the same way seen from their top, and PHerc1451 winds the other way round in its volume, so its z must run upwards (`false`).

## How ours were made

- **Rays.** There was no public store for PHerc1451 and PHerc0139. We ran the team's winding surface model v3 on the CT along rays with
  the recipe of LynnHenry's S4 fit (one ray per 58.5-voxel grid point along the sheet normal, their crossing rule), unchanged.
  To make them for another scroll: `python -m kfit.winding` in [fibre-fit](https://github.com/TAUIL-Abd-Elilah/fibre-fit). It writes the
  store, the outer shell and the winding count.
- **Tracks.** `extract_surface_tracks.py` with its default settings on the published surface predictions at 9.6 um.
- **Fit.** villa's `fit_spiral.py` with the settings in `jobs/fit_config_*.json`: rays, tracks and outer shell, 10,000 steps on PHerc1451 and
  20,000 on PHerc0139. The number of windings is counted **at a fixed angle** around the umbilicus: for each angle, the crossings per
  voxel of radius are summed from the umbilicus to the outer shell, and the median over the angles is taken (75 and 111). On a scroll that is
  pressed very flat this count is too low: on PHercMANB it gave 41, and the solve finds 50. The tool prints both numbers
  (`windings at the outer edge`); if they differ by several windings, try a new fit with the higher number (we have not tested yet how much that helps).
- **Check the normals after every fit start.** villa packs the lasagna normals once per dataset and keeps using that pack when you
  download more rows for the next window. Nothing warns you; only the log shows it: `lasagna normals: resident pool X/Y bricks`. On our
  windows X was 60 to 90 % of Y when all was well and under 1 % when the pack was old. Rebuild it with
  `pack_resident_pools.py MANIFEST --cache CACHE --what normals --force`.
- **Fibre traces (optional).** Without them a little more than half of the gain is left. `python -m spiralrepair.fibres` on the fibre
  predictions of 1 August 2026, whose model was trained on Scroll 1 only.
  The newer predictions of 15 September were trained on the hand-traced fibres of these two scrolls, so we did not use them.

## A scroll in several windows

Fit windows that overlap (ours share 300 fit voxels, 2.9 mm). Solve one window first. For the next one, put the neighbour's rays of
the overlap into its ray store instead of its own, list their numbers in the neighbour's store in an `.npy` file (`borrowed_rays`), and
name the neighbour's job file (`neighbour`). Those rays then keep the winding numbers found in the neighbour, and the whole fit is
shifted to match. `python -m spiralrepair join` blends the sheets in the overlaps.
