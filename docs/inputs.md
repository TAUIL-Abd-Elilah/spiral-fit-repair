# The inputs of a job

A job file names what one window of a scroll needs. `python -m spiralrepair init` writes it from the checkpoint of your fit. Before a first fit,
for the command `rays`, write it by hand: `name`, `z`, `sense`, `umbilicus`, `rays`, `tracks` and `work` are enough. Paths are
relative to the job file. Heights are in **fit voxels**, the voxels villa's
spiral fit works in (level 2 of a 2.4 um scan, 9.6 um; level 0 of a 9 um scan, see `fit_volume_level`). Points in files are in level-0
voxels unless said otherwise.

| key | what it is |
|---|---|
| `name`, `z` | name and height range of the window, for example `[9000, 12000]` |
| `sense` | +1 or -1: does the winding number go up or down when the sheet passes the scroll angle -pi / +pi? +1 on PHerc1451, -1 on PHerc0139. `init` takes it from the fit. On a new scroll `python -m spiralrepair direction my_job.json` finds it from the rays and tracks ([how](path.md#2-evidence-for-the-fit)). Versions before 25 December 2026 read fits with -1 wrongly |
| `umbilicus` | villa's `umbilicus.json` |
| `checkpoint` | `checkpoint_fitted.ckpt` of the finished spiral fit |
| `villa` | a villa checkout; the fit is read with its own `spiral-fitting` code (tested at commit 3f7e0de5; read with the code of 24 December, 61a1a0b, and [on Linux](https://github.com/TAUIL-Abd-Elilah/spiral-fit-repair/actions/workflows/villa-linux.yml) with that of 29 December, 521da2e, the same fit gives the same numbers) |
| `fit_grid` | instead of `checkpoint` and `villa`: the winding of the fit on a grid, an `.npz` with `V` (radius, height, scroll angle; the angle runs from -pi to +pi, cell centres), `r0`, `dr`, `z0`, `dz` in fit voxels and, if `V` holds whole numbers, `unit`. The example uses it. `run` writes such a grid as `work/fit_volume.npz` |
| `site` | optional: folder with villa's built native modules, if they are not installed |
| `rays` | the winding-inference store the fit reads (sheet crossings along rays) |
| `tracks` | output of villa's `extract_surface_tracks.py`, as the `.dbm` or as the packed `.vctracks` folder |
| `fibres` | optional: output of `python -m spiralrepair.fibres` |
| `ct` | level 2 of the CT zarr (level 0 of a 9 um scan), a folder or the public URL |
| `fit_volume_level` | optional: the same value as in the fit; 2 (default) for a 2.4 um scan, 0 for a 9 um scan |
| `rmax` | radius in fit voxels that holds the whole scroll (2060 on PHerc1451, 3300 on PHerc0139) |
| `work` | folder for everything this job writes |
| `neighbour`, `borrowed_rays` or `lent_rays` | for a scroll in several windows, see below |
| `papyrus_threshold`, `sheet_profile` | optional: measured from the CT when missing |
| `largest_correction` | optional: how many windings a sheet may move. When missing it is the smallest of 2, 6, 12 and 24 that no more than 10 % of the solved points exceed |
| `made_by_hand` | written by `init` when the fit was also made with patches, fibres or point collections. The repair does not read those, so check the result with `score`: on the team's fit of Scroll 1 it made things [worse](test.md#scroll-1) |
| `weights` | optional: other link weights than `spiralrepair/weights.json`. `{"fit": 0.4, "scale": 4, "missed": 1, "twice": 1, "close": 0}` gives the weights of version 1.1 |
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
  20,000 on PHerc0139. villa asks for the number of windings. We counted it as others do: for each angle around the umbilicus, the crossings
  per voxel of radius are summed up to the outer shell, and the median over the angles is taken (70 to 75 on PHerc1451, 57 to 111 on PHerc0139).
  **This count is often too low**, because rays miss sheets where the scroll is pressed together. `rays` and `refit` (below) count with the
  solved numbers instead and find 73 to 79 on PHerc1451 and 85 to 122 on PHerc0139.
- **Check the normals after every fit start.** villa packs the lasagna normals once per dataset and keeps using that pack when you
  download more rows for the next window. Nothing warns you; only the log shows it: `lasagna normals: resident pool X/Y bricks`. On our
  windows X was 10 to 90 % of Y when all was well and under 1 % when the pack was old. Rebuild it with
  `pack_resident_pools.py MANIFEST --cache CACHE --what normals --force`.
- **Fibre traces (optional).** Without them two thirds of the gain is left (PHerc1451, slices 9000–12000). `python -m spiralrepair.fibres` on the fibre
  predictions of 1 August 2026, whose model was trained on Scroll 1 only.
  The newer predictions of 15 September were trained on the hand-traced fibres of these two scrolls, so we did not use them.

## A scroll in several windows

Fit windows that overlap (ours share 300 fit voxels, 2.9 mm). Solve one window first, the one whose sheets are least pressed together:
[a window solved on its own can lose a winding](test.md#counting-windings). For the next one, put the neighbour's rays of
the overlap into its ray store instead of its own, list their numbers in the neighbour's store in an `.npy` file (`borrowed_rays`), and
name the neighbour's job file (`neighbour`). Those rays then keep the winding numbers found in the neighbour, and the whole fit is
shifted to match. If you solve the windows in the other order, so that the neighbour's store ends with copies of this window's rays, give
the same list as `lent_rays` instead. `python -m spiralrepair join` blends the sheets in the overlaps.

## Better input for villa's own fit

villa's code stays as it is. You change one path of the input manifest and four settings.

**Before a first fit:** `python -m spiralrepair rays my_job.json better_input`. It needs only the rays and the tracks (and fibre traces, if you
have them), no graphics card and no fit. On a window of PHerc1451 it took 9 minutes.

**After a fit:** `python -m spiralrepair refit my_job.json better_input` does the same from the finished repair and also writes winding lines.

Both give nearly the same numbers where the scroll is in good order: on PHerc1451, slices 9000–12000, 99.6 % of the rays get the same ones
(80 windings without a fit, 79 with it). Where it is crushed the first fit helps: on PHerc0139, slices 5300–8300, one winding of 108 is
lost without it.

1. `better_input/rays` is your winding-inference store with the solved numbers. Left out are crossings that are not connected to the main
   solution, rays that run inwards, and rays with fewer than four crossings. Name this folder as `winding_inference` in the input manifest.
2. `better_input/settings.json` goes into `FIT_SPIRAL_CONFIG_OVERRIDES`: the number of windings that the solve found
   (`shell_outer_winding_idx`, `model_gap_expander_num_windings`, `model_gap_expander_capacity_windings`) and a first spacing that fits it
   (`model_initial_dr_per_winding`).

`refit` also writes `better_input/winding_lines.json`: relative winding annotations, lines from the core outwards with one point on every sheet and
the number of its winding. With them the fit gets the number of windings right, but it lies on the sheets less exactly, so we do not
recommend them for an unroll. To try them: copy the object store of your first fit, so that the tracks and the outer shell stay in it, and add
the lines with `vc_object_ingest` as in the README (`VOLUME` is the `volume_uuid` of the manifest, `NAMESPACE` any UUID; the points are in voxels
of the full-resolution scan, therefore `--scale-factor 1`). Their two settings are in `settings_lines.json`.

Tested with villa at commit 3f7e0de5. The numbers are in the README and in [test.md](test.md#villas-own-fit-with-the-solved-numbers).
