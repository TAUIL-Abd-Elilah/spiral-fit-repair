"""How much of the length of hand-traced fibres does an unroll keep on one winding?

python -m spiralrepair.score FIBRES UMBILICUS.json Z0 Z1 NAME=SHEETS [NAME=SHEETS ...] [--only LIST.json] [--unit 8.64] [--out RESULT.json]
  FIBRES     the hosted store of hand-traced fibres (.vcobj, opened read-only), or an .npz with one array of x y z points per fibre, in voxels of
             the 2.4 um scan
  Z0 Z1      heights in fit voxels (9.6 um); only fibre length inside counts
  SHEETS     a file of this package (.npz) or a folder of tifxyz segments with windings.csv (first column = winding number)
  --unit     working voxel in um: 8.64 for PHerc1451 and 9.362 for PHerc0139, the voxels of the scans in which the public unrolls of these scrolls
             were made, so that all unrolls are read with the same reach

A fibre runs in one sheet, so a perfect unroll keeps all of it on one winding. Every 77 um the fibre is read between the two sheets that enclose it
(at most 27 working voxels away): winding = inner sheet + share of the gap. Kept = within 0.25 winding (also .1, .5 and 1) of the median of its fibre.
Samples without a sheet on both sides count as not kept. Whole turns are counted at the best of 36 cut angles, for every unroll alike.
"""

import contextlib
import csv
import json
import sqlite3
import sys
import time
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from scipy.spatial import cKDTree
from .geometry import umbilicus
from .sheets import load, smooth

LIMITS = (0.1, 0.25, 0.5, 1.0)
CELL = 16
SCAN = 2.4  # um per voxel of the fibres


def store_fibres(file):
    """name and line points of every live fibre of a VC3D object store"""
    c = sqlite3.connect(f"file:{file}?mode=ro", uri=True)
    get = lambda h: c.execute("select data from geometry_chunks where hash=?", (bytes.fromhex(h),)).fetchone()
    q = "select o.name, o.geometry_manifest from objects o join fibers f on f.object_id=o.id where o.kind='fiber' and o.state=0"
    for name, m in c.execute(q).fetchall():
        a = json.loads(m)["arrays"].get("line_points") if m else None
        d = [get(h) for h in a["chunks"]] if a else [None]
        if all(d):
            yield name, np.frombuffer(b"".join(x[0] for x in d), a["dtype"]).reshape(a["shape"])


def fibres(file, z0, z1, only=None):
    F = []
    with np.load(file, allow_pickle=True) if str(file).endswith(".npz") else contextlib.nullcontext() as Z:
        for f, p in store_fibres(file) if Z is None else ((f, Z[f]) for f in Z.files):
            if only is not None and f not in only:
                continue
            p = np.asarray(p, float)
            if p.ndim != 2 or len(p) < 2:
                continue
            s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
            q = np.r_[True, np.diff(s) > 0]
            u = np.arange(0, s[-1], 32.0)
            x = np.stack([np.interp(u, s[q], p[q, i]) for i in range(3)], 1)
            z = x[:, 2] / 4
            x = x[(z > z0 + 20) & (z < z1 - 20)]
            if len(x) >= 20:
                F.append((f, x))
    return F


class Near:
    """collects the mesh nodes close to the fibres, with their normals"""

    def __init__(s, P):
        cc = np.unique(np.floor(P / CELL).astype(int), axis=0)
        off = np.stack(np.meshgrid(*[np.arange(-2, 3)] * 3, indexing="ij"), -1).reshape(-1, 3)
        s.B = np.array([1 << 40, 1 << 20, 1])
        s.cc = np.unique(np.unique((cc[:, None] + off).reshape(-1, 3), axis=0) @ s.B)
        s.lo, s.hi = P[:, 2].min() - 40, P[:, 2].max() + 40

    def take(s, G, w, rows=None):
        """G: rows x columns x (x, y, z) of winding w, -1 where missing; rows: range of rows that may give nodes (the others only serve the normals)"""
        ok = (G > 0).all(-1)
        m = ok & (G[..., 2] > s.lo) & (G[..., 2] < s.hi)
        if rows is not None:
            m[: rows[0]] = False
            m[rows[1] :] = False
        r, c = np.nonzero(m)
        if not len(r):
            return None
        X = G[r, c].astype(float)
        k = np.floor(X / CELL).astype(int) @ s.B
        i = np.searchsorted(s.cc, k).clip(0, len(s.cc) - 1)
        k = s.cc[i] == k
        r, c, X = r[k], c[k], X[k]
        if not len(r):
            return None

        def step(ax):
            lo, hi = [r.copy(), c.copy()], [r.copy(), c.copy()]
            lo[ax] = np.maximum(lo[ax] - 2, 0)
            hi[ax] = np.minimum(hi[ax] + 2, G.shape[ax] - 1)
            v = G[tuple(hi)].astype(float) - G[tuple(lo)].astype(float)
            v[~(ok[tuple(lo)] & ok[tuple(hi)])] = np.nan
            return v

        n = np.cross(step(0), step(1))
        l = np.linalg.norm(n, axis=1)
        g = np.isfinite(l) & (l > 0)
        n[g] /= l[g, None]
        return X[g].astype(np.float32), n[g].astype(np.float32), np.full(g.sum(), w, np.int32)


def _half(e, axis):
    """twice as many nodes along an axis"""
    return np.moveaxis(
        np.stack(
            [
                (
                    np.take(e, i // 2, axis)
                    if i % 2 == 0
                    else (np.take(e, i // 2, axis) + np.take(e, i // 2 + 1, axis)) / 2
                )
                for i in range(2 * e.shape[axis] - 1)
            ],
            0,
        ),
        0,
        axis,
    )


def nodes_npz(U, f, near, unit):
    """nodes every 6 x 4 fit voxels or closer, whatever the grid of the file; blocks of 500 rows, so that a whole scroll fits in memory"""
    z = load(f)
    R = z["r"]
    kmin, nt, dz, z0, sense = (int(z[k]) for k in ("kmin", "nt", "dz", "z0", "sense"))
    scale = SCAN / unit
    zz = z0 + np.arange(R.shape[1]) * dz
    ax, ay = (np.interp(zz * 4, U[:, 0], U[:, i]) / 4 for i in (2, 1))
    te = -np.pi + (np.arange(-2, nt + 2) + 0.5) * 2 * np.pi / nt
    out = []
    B = 500
    for a in [
        a
        for a in range(0, len(zz), B)
        if zz[a] * 4 * scale < near.hi and zz[min(len(zz) - 1, a + B)] * 4 * scale > near.lo
    ]:
        q0, q1 = max(0, a - 12), min(len(zz), a + B + 12)
        r = np.asarray(R[:, q0:q1], np.float32)
        r = smooth(r, sense, 1.0) if nt < 2000 else r
        zb, bx0, by0 = zz[q0:q1].astype(float), ax[q0:q1], ay[q0:q1]

        def job(k):
            col = lambda kk, j: r[kk][:, j] if 0 <= kk < len(r) else np.full((r.shape[1], len(j)), np.nan)
            E = np.concatenate(
                [col(k - sense, np.array([nt - 2, nt - 1])), r[k], col(k + sense, np.array([0, 1]))], 1
            )  # two columns of the neighbour winding on each side of the seam
            if nt >= 2000:
                R2, t2, z2, s0, s1 = E[:, 1:-1], te[1:-1], zb, a - q0, min(a + B, len(zz)) - q0
            else:
                t2 = np.linspace(te[0], te[-1], 2 * len(te) - 1)[2:-3]
                z2 = np.linspace(zb[0], zb[-1], 2 * len(zb) - 1)
                R2 = _half(_half(E, 0), 1)[:, 2:-3]
                s0, s1 = 2 * (a - q0), 2 * (min(a + B, len(zz)) - q0)
            bx, by = np.interp(z2, zb, bx0), np.interp(z2, zb, by0)
            G = np.stack(
                [bx[:, None] + R2 * np.cos(t2), by[:, None] + R2 * np.sin(t2), np.broadcast_to(z2[:, None], R2.shape)],
                -1,
            ).astype(np.float32) * np.float32(4 * scale)
            G[~np.isfinite(R2)] = -1
            return near.take(G, k + kmin, (s0, s1))

        with ThreadPoolExecutor(4) as ex:
            out += [q for q in ex.map(job, range(len(r))) if q]
    return out


def nodes_tifxyz(folder, near, unit):
    import tifffile

    W = list(csv.reader(open(f"{folder}/windings.csv")))[1:]

    def job(w):
        G = np.stack([tifffile.imread(f"{folder}/{w[1]}/{c}.tif") for c in "xyz"], -1).astype(np.float32)
        G[G > 0] *= np.float32(SCAN / unit)
        return near.take(G, int(w[0]))

    with ThreadPoolExecutor(4) as ex:
        return [q for q in ex.map(job, W) if q]


def between(U, X, n, w, P, reach=27.0):
    """for every fibre sample the nearest sheet on both sides: sample, inner winding, outer winding, distances.  U: umbilicus in working voxels, z x y"""
    c0 = np.stack([np.interp(X[:, 2], U[:, 0], U[:, i]) for i in (1, 2)], 1)
    flip = (n[:, :2] * (X[:, :2] - c0)).sum(1) < 0
    n[flip] *= -1
    tr = cKDTree(X)
    rows = []
    for a in range(0, len(P), 20000):
        for i, l in enumerate(tr.query_ball_point(P[a : a + 20000], reach, workers=6), a):
            if not l:
                continue
            l = np.array(l)
            d = P[i] - X[l]
            nd = (d * n[l]).sum(1)
            side = np.sqrt(np.maximum((d**2).sum(1) - nd**2, 0))
            k = side < 16
            if not k.any():
                continue
            l, nd, side = l[k], nd[k], side[k]
            best = {}
            for j in np.argsort(side):
                best.setdefault(int(w[l[j]]), float(nd[j]))
            inner = [(v, q) for q, v in best.items() if v >= 0]
            outer = [(-v, q) for q, v in best.items() if v < 0]
            if inner and outer:
                di, wi = min(inner)
                do, wo = min(outer)
                rows.append((i, wi, wo, di, do))
    return np.array(rows)


def score(rows, F, th):
    N = np.array([len(x) for _, x in F])
    s0 = np.r_[0, np.cumsum(N)]
    i = rows[:, 0].astype(int)
    wi, wo, di, do = rows[:, 1:].T
    sign = np.sign(np.median(wo - wi))
    fid = np.repeat(np.arange(len(F)), N)[i]
    e = np.searchsorted(fid, np.arange(len(F) + 1))
    w = sign * wi + di / (di + do)
    turn = [np.unwrap(th[s0[f] : s0[f + 1]])[i[e[f] : e[f + 1]] - s0[f]] for f in range(len(F))]

    def kept(f, cut, s):
        if e[f] == e[f + 1]:
            return np.zeros(len(LIMITS), int)
        v = w[e[f] : e[f + 1]] - s * np.floor((turn[f] - cut) / (2 * np.pi))
        d = np.abs(v - np.median(v))
        return np.array([(d < t).sum() for t in LIMITS])

    _, cut, s = max(
        (
            (sum(kept(f, c, s)[1] for f in range(len(F))), c, s)
            for c in np.arange(-np.pi, np.pi, np.pi / 18)
            for s in (-1, 1)
        ),
        key=lambda t: t[0],
    )
    per = np.array([kept(f, cut, s) for f in range(len(F))])
    cov = np.diff(e)
    return dict(
        kept={str(t): round(float(per[:, k].sum() / N.sum()), 4) for k, t in enumerate(LIMITS)},
        coverage=round(float(cov.sum() / N.sum()), 4),
        fibres=len(F),
        samples=int(N.sum()),
        per_fibre=[[F[f][0], int(N[f]), int(cov[f]), *map(int, per[f])] for f in range(len(F))],
    )


def main():
    a = sys.argv[1:]
    opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d
    if len(a) < 5:
        print(__doc__)
        return
    unit = float(opt("--unit", 8.64))
    only = set(json.load(open(opt("--only")))) if opt("--only") else None
    F = fibres(a[0], float(a[2]), float(a[3]), only)
    U = umbilicus(a[1])
    C = np.stack([U[:, 0], U[:, 2], U[:, 1]], 1) * SCAN / unit
    P = np.concatenate([x for _, x in F]) * SCAN / unit
    th = np.arctan2(P[:, 1] - np.interp(P[:, 2], C[:, 0], C[:, 2]), P[:, 0] - np.interp(P[:, 2], C[:, 0], C[:, 1]))
    near = Near(P)
    res = {}
    print(f"{len(F)} fibres, {len(P)} samples", flush=True)
    for q in [q for q in a[4:] if "=" in q]:
        t = time.time()
        name, f = q.split("=", 1)
        Q = nodes_npz(U, f, near, unit) if f.endswith(".npz") else nodes_tifxyz(f, near, unit)
        X, n, w = (np.concatenate([q[i] for q in Q]) for i in range(3))
        del Q
        res[name] = r = score(between(C, X, n, w, P), F, th)
        print(
            name, json.dumps({k: v for k, v in r.items() if k != "per_fibre"}), f"{time.time() - t:.0f} s", flush=True
        )
    if opt("--out"):
        json.dump(res, open(opt("--out"), "w"))


if __name__ == "__main__":
    main()
