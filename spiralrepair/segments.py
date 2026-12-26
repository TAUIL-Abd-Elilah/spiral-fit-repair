"""Sheets as tifxyz segments, the format VC3D and villa's tools read: one folder per winding with x.tif, y.tif, z.tif (level-0 voxels) and meta.json.
support.tif, on the same grid, says how much evidence stands behind each place: votes of the solved points for the sheet running there, 0 = none.
The grids have the layout of villa's own exports (spiral-fitting/surface_orientation.py): outermost end in column 0, top of the scroll in row 0.
Every sheet is laid out flat (flatten.py): neighbouring points are one step apart and rows and columns meet at right angles.
"""

import csv
import json
import os
import uuid
import warnings
from collections import deque
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import tifffile
from .flatten import places, take
from .sheets import Flat, radii


def layout(sense, z_top_to_bottom):
    """rows and columns of a grid (heights upwards x scroll angles upwards) in villa's export layout; rows stay when the direction of z is not known"""
    back = slice(None, None, -1)
    return back if z_top_to_bottom is False else slice(None), back if sense > 0 else slice(None)


def _support(s, k, zz, t):
    """votes of winding k at heights zz and scroll angles t"""
    a, nt = s["sup"], int(s["nt"])
    k = k - int(s["kmin"])
    if not 0 <= k < len(a):
        return np.zeros((len(zz), len(t)), np.float32)
    i = np.clip(np.round((zz - int(s["z0"])) / int(s["dz"])).astype(int), 0, a.shape[1] - 1)
    j = np.clip(((t + np.pi) / (2 * np.pi) * nt).astype(int), 0, nt - 1)
    return a[k][i][:, j].astype(np.float32)


def with_evidence(support, least=0.05):
    """(first, last) winding whose mean support over the whole sheet is at least `least`: inside of them lies the crushed core, outside of them air"""
    w = [
        np.where(np.isfinite(r), v, 0).sum(dtype=float) / max(1, np.isfinite(r).sum())
        for r, v in zip(radii(support), support["sup"])
    ]
    e = np.flatnonzero(np.array(w) >= least) + int(support["kmin"])
    return (int(e[0]), int(e[-1])) if len(e) else None


def papyrus_end(sheets, support, least=0.1, reach_mm=3.0, extra=1):
    """A fit goes on outside the papyrus. For every height and angle the last winding is found that has support within `reach_mm` in the sheet.
    Returned on the grid of the sheets: the last winding to keep, `extra` further out.
    """
    from scipy.ndimage import maximum_filter

    a, nt, dz = support["sup"], int(support["nt"]), int(support["dz"])
    hz = int(round(reach_mm / (dz * 0.0096)))
    last = np.full(a.shape[1:], -1, np.int32)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")  # a winding without any node gives nan
        r = np.nanmedian(radii(support)[:, ::20, ::20], (1, 2))
    for k in range(len(a)):
        if not np.isfinite(r[k]):
            continue
        ha = min(nt // 8, max(1, int(round(reach_mm / 0.0096 / (r[k] * 2 * np.pi / nt)))))
        m = maximum_filter(a[k].astype(np.float32), (2 * hz + 1, 2 * ha + 1), mode=("nearest", "wrap")) >= least
        last[m] = k
    last += int(support["kmin"]) + extra
    _, rows, n = (sheets["r"] if "r" in sheets else sheets["r16"]).shape
    zz = int(sheets["z0"]) + np.arange(rows) * int(sheets["dz"])
    i = np.clip(np.round((zz - int(support["z0"])) / dz).astype(int), 0, a.shape[1] - 1)
    j = np.clip(((np.arange(n) + 0.5) / n * nt).astype(int), 0, nt - 1)
    return last[i][:, j]


def flats(U, sheets, sm, ks, end, group=8):
    """flattened windings of a few at a time (all of a scroll at once would need five copies of its radii in memory); one more winding on each
    side, because a winding goes on in its neighbours at the seam"""
    k0, n = int(sheets["kmin"]), len(sheets["r"] if "r" in sheets else sheets["r16"])
    first, last = ks or (k0, k0 + n - 1)
    grid = {k: sheets[k] for k in ("sense", "nt", "dz", "z0")}
    for a in range(max(first, k0), min(last, k0 + n - 1) + 1, group):
        lo, hi = max(a - 1 - k0, 0), min(a + group + 1 - k0, n)
        r = radii(sheets, lo, hi).copy()
        if end is not None:
            for i in range(len(r)):
                r[i][k0 + lo + i > end] = np.nan
        m = Flat(U, {**grid, "r": r, "kmin": k0 + lo}, sm, (a, min(a + group - 1, last)))
        for k in m.W:
            yield k, m


def surface(G, ok):
    """area of a grid of points: every cell with four points as two triangles"""
    q = ok[:-1, :-1] & ok[1:, :-1] & ok[:-1, 1:] & ok[1:, 1:]
    a, b, c, d = G[:-1, :-1][q], G[1:, :-1][q], G[:-1, 1:][q], G[1:, 1:][q]
    half = lambda u, v: np.linalg.norm(np.cross(u.astype(float), v.astype(float)), axis=-1).sum() / 2
    return float(half(b - a, c - a) + half(b - d, c - d))


def write(U, sheets, out, info=None, step=20, sm=1.0, ks=None, support=None, level=2, flat=True, threads=4):
    """step: grid spacing in quarter fit voxels (2.4 um), in height and along the winding. level: zarr level of the scan at which the fit works.
    info: name of the scroll and volume, voxel size in um.
    support: corrected sheets before snapping (they hold the votes); then only windings with evidence are written, and they are cut where
    the papyrus ends
    flat: lay every sheet out flat. Without it every row is one slice and every column one scroll angle, and the papyrus stands slanted
    """
    info = {
        "scroll": "scroll",
        "volume": "",
        "voxel_um": 2.4,
        "source": "villa spiral fit corrected by spiral-fit-repair",
        **(info or {}),
    }
    end = None
    fine = 2.0**level  # level-0 voxels per fit voxel
    if support is not None and "sup" in support:
        ks = ks or with_evidence(support)
        end = papyrus_end(sheets, support)
    h = (sheets["r"] if "r" in sheets else sheets["r16"]).shape[1]
    zz = np.arange(int(sheets["z0"]), int(sheets["z0"]) + (h - 1) * int(sheets["dz"]) + 0.01, step / 4)
    down = info.get("z_top_to_bottom")
    lay = layout(int(sheets["sense"]), down)
    os.makedirs(out, exist_ok=True)

    def one(k, G, v):
        """one winding: points (nan = no sheet), votes"""
        if flat and min(G.shape[:2]) > 16:
            P = places(G, step * fine / 4)
            G, v = take(G, P[..., 0], P[..., 1]), v if v is None else take(v, P[..., 0], P[..., 1], near=True)
        ok = np.isfinite(G).all(-1)
        G = np.where(ok[..., None], np.round(G * 32 / fine) * fine / 32, -1.0).astype(np.float32)  # steps of 0.3 um: smaller files
        name = f"w{k:03d}"
        d = f"{out}/{name}"
        os.makedirs(d, exist_ok=True)
        for i, c in enumerate("xyz"):
            tifffile.imwrite(f"{d}/{c}.tif", G[..., i], photometric="minisblack", compression="zlib")
        have = ""
        if v is not None:
            v = np.where(ok, v, 0).astype(np.float32)
            tifffile.imwrite(f"{d}/support.tif", v, photometric="minisblack", compression="zlib")
            have = round(float((v[ok] > 0).mean()), 2)
        A = surface(G, ok)
        cm2 = A * info["voxel_um"] ** 2 / 1e8
        json.dump(
            {
                "scale": [4 / fine / step, 4 / fine / step],
                "bbox": [G[ok].min(0).tolist(), G[ok].max(0).tolist()],
                "area_vx2": int(A),
                "area_cm2": cm2,
                "format": "tifxyz",
                "type": "seg",
                "uuid": f"{info['scroll']}_{name}_{uuid.uuid4().hex[:8]}",
                "name": f"{info['scroll']} {name}",
                "volume": info["volume"],
                "winding": int(k),
                "grid": "flat" if flat else "slices and scroll angles",
                "grid_orientation": {"z_direction_is_top_to_bottom": down},
                "source": info["source"],
            },
            open(f"{d}/meta.json", "w"),
            indent=1,
        )
        return k, name, *G.shape[:2], have, round(cm2, 2)

    rows, busy = [], deque()
    with ThreadPoolExecutor(threads) as pool:
        for k, m in flats(U, sheets, sm, ks, end):
            th = m.W[k][1]
            n = max(2, int(round(len(th) / (step / 4))))
            t = np.interp((np.arange(n) + 0.5) * len(th) / n - 0.5, np.arange(len(th)), th)
            G = m.points(k, zz, t)[0] * fine
            if not np.isfinite(G).all(-1).any():
                continue
            v = _support(support, k, zz, t)[lay] if support is not None and "sup" in support else None
            busy.append(pool.submit(one, k, np.asarray(G, np.float64)[lay], v))
            if len(busy) > 2 * threads:  # so that not all windings wait in memory
                rows.append(busy.popleft().result())
        rows += [b.result() for b in busy]
    with open(f"{out}/windings.csv", "w", newline="") as o:
        w = csv.writer(o)
        w.writerow(("winding_inner_to_outer", "folder", "rows", "cols", "share_with_support", "area_cm2"))
        w.writerows(rows)
    print(f"   {len(rows)} windings, {sum(r[-1] for r in rows):.0f} cm2 -> {out}", flush=True)
    return rows
