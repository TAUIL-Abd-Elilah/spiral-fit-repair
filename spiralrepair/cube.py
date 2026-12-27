"""A cube of the scan with the winding numbers of the sheets in it, cut from tifxyz segments (one folder per winding, wNNN).

labels.tif       uint8, z y x: 0 = no sheet of the segments, otherwise the winding number; a sheet is about three voxels thick
                 with other unrolls to compare: only where all of them follow the same sheet, 255 = a sheet is here, but unchecked
all_sheets.tif   with other unrolls to compare: the numbers everywhere, also where nobody confirms them
confirmed.tif    with other unrolls to compare: 1 = nobody else confirms the sheet here, 2 = one other unroll, 3 = two
segments/wNNN    the pieces of the sheets inside the cube, for VC3D
windings.csv     area, slices and confirmed share of every sheet
"""

import csv
import json
import os
import re
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import tifffile
from scipy.spatial import cKDTree

FINE = 12  # points between two nodes of a segment
UNCHECKED = 255  # label of a sheet that not every other unroll confirms
NEAR = 20  # voxels of level 0 between two sheets that are the same papyrus


def _segment(folder, lo, hi, margin, factor=1.0):
    """the part of a segment that can touch the box lo .. hi (x y z, voxels of level 0), or None"""
    z = tifffile.imread(f"{folder}/z.tif") * factor
    keep = (z > 0) & (z >= lo[2] - margin) & (z <= hi[2] + margin)
    if not keep.any():
        return None
    r = np.flatnonzero(keep.any(1))
    r = slice(r[0], r[-1] + 1)
    P = np.stack([tifffile.imread(f"{folder}/{c}.tif")[r] for c in "xy"] + [z[r] / factor], -1).astype(np.float32)
    P[~(P > 0).all(-1)] = np.nan
    P *= factor
    with np.errstate(invalid="ignore"):
        near = ((P >= lo - margin) & (P <= hi + margin)).all(-1)
    if near.sum() < 9:
        return None
    a, b = (np.flatnonzero(near.any(i)) for i in (1, 0))
    a, b = slice(a[0], a[-1] + 1), slice(b[0], b[-1] + 1)
    return np.where(near[a, b, None], P[a, b], np.nan)


def names_in(folder):
    """{winding: folder} of one unroll: the number is the last one in the name of the folder"""
    d = {n: re.findall(r"\d+", n) for n in sorted(os.listdir(folder)) if os.path.exists(f"{folder}/{n}/x.tif")}
    return {int(v[-1]): f"{folder}/{n}" for n, v in d.items() if v}


def nodes(folder, lo, hi, factor=1.0, margin=100.0):
    """points, normals and winding numbers of another unroll around the box; factor: its voxels to voxels of level 0"""
    out = []
    with ThreadPoolExecutor(4) as pool:
        for w, P in pool.map(lambda q: (q[0], _segment(q[1], lo, hi, margin, factor)), names_in(folder).items()):
            if P is None or min(P.shape[:2]) < 2:
                continue
            n = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1))
            L = np.linalg.norm(n, axis=-1)
            ok = np.isfinite(L) & (L > 0) & np.isfinite(P[..., 0])
            out.append((P[ok], n[ok] / L[ok][:, None], np.full(ok.sum(), w)))
    return tuple(np.concatenate(q) for q in zip(*out)) if out else None


def agree(P, w, other, turn):
    """for every point of the piece P of winding w: does the other unroll follow the same sheet here? It does when one of its sheets
    lies within NEAR and the difference of the two numbers is the usual one of this piece in this sector of 10 degrees"""
    ok = np.isfinite(P[..., 0])
    A = np.zeros(ok.shape, bool)
    if other is None or not ok.any():
        return A
    X, n, k, tree, gap = other
    q = P[ok]
    d, j = tree.query(q, k=16, distance_upper_bound=gap, workers=4)
    g = np.isfinite(d)
    j = np.where(g, j, 0)
    h = np.where(g, np.abs(((q[:, None] - X[j]) * n[j]).sum(-1)), np.inf)
    b = h.argmin(1)
    i = np.arange(len(q))
    near = h[i, b] <= NEAR
    diff = w - k[j[i, b]]
    sector = np.floor(turn(q) * 18 / np.pi).astype(int)
    same = np.zeros(len(q), bool)
    for s in np.unique(sector[near]):
        m = near & (sector == s)
        u, c = np.unique(diff[m], return_counts=True)
        same |= m & (diff == u[c.argmax()])
    A[ok] = same
    return A


def _fine(P):
    """points FINE times as dense, only between four neighbours that are all there; and the node each belongs to"""
    q = np.isfinite(P[..., 0])
    i, j = np.nonzero(q[1:, 1:] & q[1:, :-1] & q[:-1, 1:] & q[:-1, :-1])
    t = (np.arange(FINE) + 0.5) / FINE
    for u in t:
        for v in t:
            X = (P[i, j] * (1 - v) + P[i, j + 1] * v) * (1 - u) + (P[i + 1, j] * (1 - v) + P[i + 1, j + 1] * v) * u
            yield X, i + (u > 0.5), j + (v > 0.5)


def cut(segments, z, y, x, size=512, level=2, others=(), axis=None):
    """labels, confirmed (or None) and the pieces {winding: (points, confirmed)}; z y x: first voxel of the cube on `level`
    others: point sets from `nodes` in voxels of level 0; axis: z, y, x of the scroll's axis (umbilicus) at some slices, level 0"""
    f = 2.0**level
    lo = np.array([x, y, z], float) * f
    hi = lo + size * f
    if others:
        assert axis is not None, "a comparison needs the axis of the scroll"
        turn = lambda q: np.arctan2(q[:, 1] - np.interp(q[:, 2], axis[:, 0], axis[:, 1]), q[:, 0] - np.interp(q[:, 2], axis[:, 0], axis[:, 2]))
        T = [(*o, cKDTree(o[0])) if o else None for o in others]
        T = [(*o, 1.3 * np.median(o[3].query(o[0][:: max(1, len(o[0]) // 5000)], k=2)[0][:, 1])) if o else None for o in T]
    labels, con = np.zeros((size,) * 3, np.uint8), np.zeros((size,) * 3, np.uint8)
    pieces, crossed = {}, 0
    names = names_in(segments)
    assert 0 < min(names) and max(names) < UNCHECKED, "winding numbers 1 to 254"
    with ThreadPoolExecutor(4) as pool:
        got = list(pool.map(lambda w: _segment(names[w], lo, hi, 3 * f), names))
    for w, P in zip(names, got):
        if P is None:
            continue
        A = sum(agree(P, w, o, turn).astype(np.uint8) for o in T) if others else None
        own = np.zeros(labels.shape, bool)
        for X, i, j in _fine(P):
            v = np.floor((X - lo) / f).astype(int)
            ok = ((v >= 0) & (v < size)).all(1)
            v = v[ok]
            own[v[:, 2], v[:, 1], v[:, 0]] = True
            if A is not None:
                con[v[:, 2], v[:, 1], v[:, 0]] = 1 + A[i[ok], j[ok]]
        if not own.any():
            continue
        crossed += int((own & (labels > 0)).sum())
        labels[own & (labels == 0)] = w
        inside = ((P >= lo) & (P < hi)).all(-1)
        pieces[w] = np.where(inside[..., None], P, np.nan), A
    thin = int((labels > 0).sum())
    for axis in (1, 2):  # three voxels thick, into empty voxels only
        for s in (1, -1):
            m = np.roll(labels, s, axis)
            c = np.roll(con, s, axis)
            edge = [slice(None)] * 3
            edge[axis] = 0 if s > 0 else -1
            m[tuple(edge)] = 0
            new = (labels == 0) & (m > 0)
            labels[new], con[new] = m[new], c[new]
    return labels, con if others else None, pieces, crossed / max(thin, 1)


def write(segments, out, z, y, x, size=512, level=2, others=(), axis=None):
    labels, con, pieces, crossed = cut(segments, z, y, x, size, level, others, axis)
    names = names_in(segments)
    os.makedirs(out, exist_ok=True)
    if con is None:
        tifffile.imwrite(f"{out}/labels.tif", labels, compression="zlib")
    else:
        sure = np.where((labels > 0) & (con <= len(others)), np.uint8(UNCHECKED), labels)
        tifffile.imwrite(f"{out}/labels.tif", sure, compression="zlib")
        tifffile.imwrite(f"{out}/all_sheets.tif", labels, compression="zlib")
        tifffile.imwrite(f"{out}/confirmed.tif", con, compression="zlib")
    rows = []
    for w, (P, A) in pieces.items():
        ok = np.isfinite(P[..., 0])
        if ok.sum() < 9:
            continue
        d = f"{out}/segments/w{w:03d}"
        os.makedirs(d, exist_ok=True)
        m = json.load(open(f"{names[w]}/meta.json"))
        a, b = np.flatnonzero(ok.any(1)), np.flatnonzero(ok.any(0))
        a, b = slice(a[0], a[-1] + 1), slice(b[0], b[-1] + 1)
        Q = P[a, b]
        for i, c in enumerate("xyz"):
            tifffile.imwrite(f"{d}/{c}.tif", np.where(np.isfinite(Q[..., 0]), Q[..., i], -1).astype(np.float32))
        e = [q for q in (Q[1:, :-1] - Q[:-1, :-1], Q[:-1, 1:] - Q[:-1, :-1])]
        area = float(np.nansum(np.linalg.norm(np.cross(*e), axis=-1)))
        um = float(m["volume"].split("-")[1][:-2]) if "um" in m.get("volume", "") else None
        tag = f"_z{z}_y{y}_x{x}"
        m.update(uuid=m["uuid"] + tag, name=m["name"] + tag.replace("_", " "), area_vx2=area)
        m["bbox"] = [[float(g(Q[..., i])) for i in range(3)] for g in (np.nanmin, np.nanmax)]
        if um:
            m["area_cm2"] = area * (um * 1e-4) ** 2
        json.dump(m, open(f"{d}/meta.json", "w"), indent=1)
        zs = P[..., 2][ok] / 2**level - z
        c = A[ok] if A is not None else None
        rows.append(
            [w, round(m["area_cm2"], 3) if um else "", int(zs.min()), int(zs.max())]
            + ([round(100 * float((c == i).mean())) for i in (2, 1, 0)] if A is not None else ["", "", ""])
        )
    with open(f"{out}/windings.csv", "w", newline="", encoding="utf-8") as f:
        o = csv.writer(f, lineterminator="\n")
        o.writerow("winding,area_cm2,first_slice,last_slice,percent_both_confirm,percent_one,percent_none".split(","))
        o.writerows(rows)
    json.dump(
        dict(origin_zyx=[z, y, x], size=size, level=level, windings=[r[0] for r in rows], crossed=round(crossed, 5)),
        open(f"{out}/cube.json", "w"),
    )
    return len(rows), crossed


def self_test():
    """two flat sheets 40 voxels apart come back with their numbers, at the right voxels, nothing else is marked"""
    import tempfile

    with tempfile.TemporaryDirectory() as d:
        for w, at in ((5, 100.0), (6, 140.0)):
            u, v = np.meshgrid(np.arange(20) * 20.0 + 10, np.arange(20) * 20.0 + 10)
            os.makedirs(f"{d}/s/w{w:03d}")
            for c, a in zip("xyz", (np.full(u.shape, at), u, v)):
                tifffile.imwrite(f"{d}/s/w{w:03d}/{c}.tif", a.astype(np.float32))
            json.dump(dict(uuid=str(w), name=str(w), volume="1-2.4um", scale=[0.05, 0.05]), open(f"{d}/s/w{w:03d}/meta.json", "w"))
        n, crossed = write(f"{d}/s", f"{d}/o", 10, 10, 10, 64, 2)
        L = tifffile.imread(f"{d}/o/labels.tif")
    assert n == 2 and crossed == 0 and set(np.unique(L)) == {0, 5, 6}, (n, crossed, np.unique(L))
    assert (L[32, 32, 14:17] == 5).all() and (L[32, 32, 24:27] == 6).all() and (L[32, 32] > 0).sum() == 6, L[32, 32]
    # another unroll has the first sheet under another number and leaves the second one half way: 5 stays, half of 6 is unchecked
    with tempfile.TemporaryDirectory() as d:
        u, v = np.meshgrid(np.arange(20) * 20.0 + 10, np.arange(20) * 20.0 + 10)
        for w, at in ((5, 100.0), (6, 200.0)):
            os.makedirs(f"{d}/s/w{w:03d}")
            os.makedirs(f"{d}/o/w{w + 3:03d}")
            for c, a in zip("xyz", (np.full(u.shape, at), u, v)):
                tifffile.imwrite(f"{d}/s/w{w:03d}/{c}.tif", a.astype(np.float32))
                b = np.where(v < 200, a, a + 60) if c == "x" and w == 6 else a
                tifffile.imwrite(f"{d}/o/w{w + 3:03d}/{c}.tif", b.astype(np.float32))
            json.dump(dict(uuid=str(w), name=str(w), volume="1-2.4um", scale=[0.05, 0.05]), open(f"{d}/s/w{w:03d}/meta.json", "w"))
        lo = np.array([40.0, 40.0, 40.0])
        axis = np.array([[0.0, 200.0, -5000.0], [500.0, 200.0, -5000.0]])
        write(f"{d}/s", f"{d}/c", 10, 10, 10, 64, 2, [nodes(f"{d}/o", lo, lo + 256)], axis)
        L, a = (tifffile.imread(f"{d}/c/{n}.tif") for n in ("labels", "all_sheets"))
    assert (L[a == 5] == 5).all() and (L[:32][a[:32] == 6] == 6).all(), "a confirmed sheet lost its number"
    assert (L[48:][a[48:] == 6] == UNCHECKED).all() and (a == 6).any(), "a sheet nobody confirms kept its number"
    print("cube self-test: the sheets come back with their numbers at the right voxels, and only confirmed ones keep them")


if __name__ == "__main__":
    self_test()
