"""Segments that are really flat. segments.py cuts a sheet into slices (rows) and scroll angles (columns). On that grid only the length along
the sheet is right, so papyrus fibres and letters stand slanted, by 40 degrees where a scroll is crushed. Here the same surface gets a new grid
with as little stretch as possible:

1. straight columns: from row to row a column goes on at a right angle to the row, and along a row it counts the length (least squares);
2. as rigid as possible (Sorkine and Alexa 2007, Liu et al. 2008): small triangles keep their shape, only the way they are laid side by side changes;
3. where the sheet jumps to and fro between two layers of papyrus, the flat layout can fold over itself and show a place twice. Then it is made again
   from a smoothed copy of the sheet, as little smoothed as needed.

The surface does not move. Rows are no slices any more; x.tif, y.tif and z.tif say where every point lies.
"""

import csv
import glob
import json
import os
import warnings
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import tifffile
from numba import njit
from scipy.ndimage import gaussian_filter
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import splu

WEAK = 1e-3  # weight of the springs that hold the grid together where there is no papyrus
SMOOTH = (0, 2, 3, 5, 8, 12)  # steps of the grid over which the sheet is smoothed for the layout, until nothing folds


def _factor(i, j, w, n):
    """Laplace matrix of springs w between points i and j"""
    L = coo_matrix((np.r_[w, w, -w, -w], (np.r_[i, j, i, j], np.r_[i, j, j, i])), (n, n)).tocsc()
    L[0, 0] += WEAK
    return splu(L, permc_spec="MMD_AT_PLUS_A", diag_pivot_thresh=0.0, options=dict(SymmetricMode=True))


def _edges(rows, cols):
    n = np.arange(rows * cols).reshape(rows, cols)
    return np.r_[n[:, :-1].ravel(), n[:-1].ravel()], np.r_[n[:, 1:].ravel(), n[1:].ravel()]


def straight(X, rows=8, cols=4):
    """X: grid of points in units of the grid step, nan where there is no sheet. Returns the new column of every point."""
    H, C = X.shape[:2]
    P = X[..., :2]
    dz = float(np.nanmedian(np.abs(np.diff(X[..., 2], axis=0))))
    ds = np.linalg.norm(np.diff(P, axis=1), axis=-1)
    T = np.gradient(P, axis=1)
    T = np.stack([gaussian_filter(np.where(np.isfinite(T[..., 0]), T[..., i], 0), (1, 2)) for i in (0, 1)], -1)
    T /= np.maximum(np.linalg.norm(T, axis=-1, keepdims=True), 1e-9)
    t = T[1:] + T[:-1]
    # way along the sheet from a point to the foot of the right angle, when one goes one row down in the same column
    side = (np.diff(P, axis=0) * t).sum(-1) / np.maximum(np.linalg.norm(t, axis=-1), 1e-9)
    R = np.unique(np.r_[np.arange(0, H - 1, rows), H - 1])
    K = np.unique(np.r_[np.arange(0, C - 1, cols), C - 1])

    def total(v, other, axis):  # sums between the points R x K, and the share of the way that is papyrus
        g = np.isfinite(v)
        out = []
        for x in (np.where(g, v, other), g.astype(float)):
            x = np.concatenate([np.zeros_like(np.take(x, [0], axis)), np.cumsum(x, axis)], axis)
            x = x[R] if axis == 1 else x[:, K]
            out.append(np.diff(np.take(x, K if axis == 1 else R, axis), axis=axis))
        return out[0], out[1] / (np.diff(K)[None] if axis == 1 else np.diff(R)[:, None])

    a, ga = total(ds, 1.0, 1)
    b, gb = total(side, 0.0, 0)
    la, lb = np.diff(K)[None] * np.ones_like(a), dz * np.diff(R)[:, None] * np.ones_like(b)
    wa = np.gradient(R.astype(float))[:, None] / la * np.where(ga > 0.5, ga, WEAK)
    wb = np.gradient(K.astype(float))[None] / lb * np.where(gb > 0.5, gb, WEAK)
    i, j = _edges(len(R), len(K))
    w, t = np.r_[wa.ravel(), wb.ravel()], np.r_[a.ravel(), b.ravel()]
    n = len(R) * len(K)
    u = _factor(i, j, w, n).solve(np.bincount(j, w * t, n) - np.bincount(i, w * t, n)).reshape(len(R), len(K))
    v = np.stack([np.interp(np.arange(C), K, x) for x in u])
    f = np.interp(np.arange(H), R, np.arange(len(R)))
    k = np.minimum(f.astype(int), len(R) - 2)
    p = (f - k)[:, None]
    return np.maximum.accumulate(v[k] * (1 - p) + v[k + 1] * p + 1e-6 * np.arange(C), 1)


def _triangles(X):
    """triangles of a grid of points and their flat shape: first point at 0, second on the x axis"""
    n = np.arange(X.shape[0] * X.shape[1]).reshape(X.shape[:2])
    I = np.concatenate(
        [
            np.stack([n[:-1, :-1], n[:-1, 1:], n[1:, :-1]], -1).reshape(-1, 3),
            np.stack([n[1:, 1:], n[1:, :-1], n[:-1, 1:]], -1).reshape(-1, 3),
        ]
    )
    P = X.reshape(-1, 3)
    good = np.isfinite(P[I]).all((1, 2))
    a, b, c = (P[I[good, i]] for i in range(3))
    e, f = b - a, c - a
    l = np.maximum(np.linalg.norm(e, axis=1), 1e-9)
    x, y = (e * f).sum(1) / l, np.linalg.norm(np.cross(e, f), axis=1) / l
    o = np.zeros(len(l))
    flat = np.stack([np.stack([o, o], 1), np.stack([l, o], 1), np.stack([x, y], 1)], 1)
    keep = y * l > 1e-6
    return I, I[good][keep], flat[keep]


def rigid(X, start, step, most=60, enough=0.05):
    """X: points of a coarse grid, start: their places in the plane. Returns places where the triangles keep their shape as well as possible."""
    H, C = X.shape[:2]
    n = H * C
    _, I, P = _triangles(X)
    sides = ((0, 1, 2), (1, 2, 0), (2, 0, 1))
    w = []
    for a, b, c in sides:  # half the cotangent of the angle opposite to the side
        u, v = P[:, a] - P[:, c], P[:, b] - P[:, c]
        w.append(np.clip((u * v).sum(1) / np.maximum(np.abs(u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]), 1e-9), 0.05, 20) / 2)
    i, j = _edges(H, C)
    U = start.reshape(-1, 2).astype(float)
    d = WEAK * (U[i] - U[j])
    rest = np.stack([np.bincount(i, d[:, x], n) - np.bincount(j, d[:, x], n) for x in (0, 1)], 1)
    rest[0] += WEAK * U[0]
    S = _factor(
        np.concatenate([I[:, a] for a, _, _ in sides] + [i]),
        np.concatenate([I[:, b] for _, b, _ in sides] + [j]),
        np.concatenate([*w, np.full(len(i), WEAK)]),
        n,
    )
    used = np.unique(I)
    for _ in range(most):
        T = U[I]
        M = sum(k[:, None, None] * (T[:, a] - T[:, b])[:, :, None] * (P[:, a] - P[:, b])[:, None] for (a, b, _), k in zip(sides, w))
        t = np.arctan2(M[:, 1, 0] - M[:, 0, 1], M[:, 0, 0] + M[:, 1, 1])  # best turn of every triangle
        c, s = np.cos(t), np.sin(t)
        f = rest.copy()
        for (a, b, _), k in zip(sides, w):
            e = P[:, a] - P[:, b]
            for x, v in enumerate((k * (c * e[:, 0] - s * e[:, 1]), k * (s * e[:, 0] + c * e[:, 1]))):
                f[:, x] += np.bincount(I[:, a], v, n) - np.bincount(I[:, b], v, n)
        V = np.stack([S.solve(f[:, 0]), S.solve(f[:, 1])], 1)
        move = np.abs(V[used] - U[used])
        move = np.quantile(np.abs(move - np.median(move, 0)).max(1), 0.99) / step
        U = V
        if move < enough:
            break
    return U.reshape(H, C, 2)


@njit(cache=True)
def _fill(T, A, out):
    """old place (row, column) of every point of the new grid that lies in a triangle"""
    H, W = out.shape[:2]
    for k in range(len(T)):
        x0, y0, x1, y1, x2, y2 = T[k, 0, 0], T[k, 0, 1], T[k, 1, 0], T[k, 1, 1], T[k, 2, 0], T[k, 2, 1]
        det = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
        if not det > 1e-9:
            continue
        for y in range(max(0, int(np.ceil(min(y0, y1, y2)))), min(H - 1, int(np.floor(max(y0, y1, y2)))) + 1):
            for x in range(max(0, int(np.ceil(min(x0, x1, x2)))), min(W - 1, int(np.floor(max(x0, x1, x2)))) + 1):
                b = ((x - x0) * (y2 - y0) - (x2 - x0) * (y - y0)) / det
                c = ((x1 - x0) * (y - y0) - (x - x0) * (y1 - y0)) / det
                if b >= -1e-6 and c >= -1e-6 and b + c <= 1 + 1e-6:
                    for i in range(2):
                        out[y, x, i] = A[k, 0, i] * (1 - b - c) + A[k, 1, i] * b + A[k, 2, i] * c


def _finer(U, rows, cols, R, K):
    """places of a coarse grid (rows, cols) at the points of a finer one (R, K)"""
    i = np.clip(np.searchsorted(rows, R, "right") - 1, 0, len(rows) - 2)
    j = np.clip(np.searchsorted(cols, K, "right") - 1, 0, len(cols) - 2)
    a = ((R - rows[i]) / (rows[i + 1] - rows[i]))[:, None, None]
    b = ((K - cols[j]) / (cols[j + 1] - cols[j]))[None, :, None]
    return (U[i][:, j] * (1 - b) + U[i][:, j + 1] * b) * (1 - a) + (U[i + 1][:, j] * (1 - b) + U[i + 1][:, j + 1] * b) * a


def area(G):
    """area of a grid of points"""
    return float(np.nansum(np.linalg.norm(np.cross(np.diff(G, axis=1)[:-1], np.diff(G, axis=0)[:, :-1]), axis=-1)))


def folds(P):
    """share of the cells of a new grid that run backwards on the old one, or jump there"""
    a, b = np.diff(P, axis=1)[:-1], np.diff(P, axis=0)[:, :-1]
    ok = np.isfinite(a).all(-1) & np.isfinite(b).all(-1)
    turn = b[..., 0] * a[..., 1] - b[..., 1] * a[..., 0]
    far = np.maximum(np.abs(a).max(-1), np.abs(b).max(-1))
    return float(((turn <= 0.05) | (far > 5))[ok].mean())


def _smooth(G, s):
    """the sheet smoothed over s steps, with the same holes"""
    ok = np.isfinite(G[..., 0])
    w = np.maximum(gaussian_filter(ok.astype(float), s), 1e-6)
    m = G[ok].mean(0)
    out = np.stack([gaussian_filter(np.where(ok, G[..., i] - m[i], 0), s) / w + m[i] for i in range(3)], -1)
    out[~ok] = np.nan
    return out


def places(G, step, grids=((12, 60), (4, 8))):
    """G: grid of points, nan where there is no sheet; step: distance between its points. Returns for every point of the new grid
    its place (row, column) on the old one, nan outside. grids: spacing of the points that are laid out, in steps,
    and rounds on this grid, coarse to fine"""
    whole = area(G)
    for s in SMOOTH:
        P = _places(_smooth(G, s) if s else G, step, grids)
        if area(take(G, P[..., 0], P[..., 1])) <= 1.012 * whole and folds(P) <= 0.01:
            break
    return P


def _places(G, step, grids):
    H, C = G.shape[:2]
    ok = np.isfinite(G[..., 0])
    u = straight(G / step)
    lo, hi = u[ok].min(), u[ok].max()
    U = before = None
    for coarse, rounds in grids:
        R = np.unique(np.r_[np.arange(0, H - 1, coarse), H - 1])
        new = lo + np.arange(-coarse, hi - lo + 2 * coarse, coarse)
        c = np.stack([np.interp(new, u[r], np.arange(C)) for r in R])  # old column of these points
        c = np.where(new[None] < u[R][:, :1], new[None] - u[R][:, :1], c)
        c = np.where(new[None] > u[R][:, -1:], C - 1 + new[None] - u[R][:, -1:], c)
        X = take(G, np.repeat(R[:, None], len(new), 1), c)
        start = np.stack(np.meshgrid(new, R.astype(float)), -1) * step
        U = rigid(X, start if U is None else _finer(U, *before, R, new), step, rounds)
        before = R, new
    g = np.isfinite(X[..., 0])
    a, b = start[g] - start[g].mean(0), U[g] - U[g].mean(0)
    t = np.arctan2((b[:, 0] * a[:, 1] - b[:, 1] * a[:, 0]).sum(), (a * b).sum())  # upright: no turn against the start
    U = (U - U[g].mean(0)) @ np.array([[np.cos(t), np.sin(t)], [-np.sin(t), np.cos(t)]]) / step
    U -= U[g].min(0) - coarse / 2
    size = np.ceil(U[g].max(0) + coarse / 2).astype(int) + 1
    every, _, _ = _triangles(X)
    near = g.ravel()[every].any(1)
    out = np.full((size[1], size[0], 2), np.nan)
    old = np.stack([np.repeat(R[:, None], len(new), 1).astype(float), c], -1).reshape(-1, 2)
    _fill(U.reshape(-1, 2)[every[near]], old[every[near]], out)
    keep = np.isfinite(take(np.where(ok, 1.0, np.nan)[..., None], out[..., 0], out[..., 1])[..., 0])
    y, x = np.flatnonzero(keep.any(1)), np.flatnonzero(keep.any(0))
    out[~keep] = np.nan
    return out[y[0] : y[-1] + 1, x[0] : x[-1] + 1]


def take(V, row, col, near=False):
    """values of a grid at these places, between the points or of the nearest one; nan outside and where one of the four points is missing"""
    H, C = V.shape[:2]
    e = 1e-6
    ok = np.isfinite(row) & np.isfinite(col) & (row >= -e) & (col >= -e) & (row <= H - 1 + e) & (col <= C - 1 + e)
    r, c = np.where(ok, np.clip(row, 0, H - 1), 0), np.where(ok, np.clip(col, 0, C - 1), 0)
    if near:
        return np.where(ok, V[np.round(r).astype(int), np.round(c).astype(int)], np.nan)
    i, j = np.minimum(r.astype(int), H - 2), np.minimum(c.astype(int), C - 2)
    a, b = (r - i)[..., None], (c - j)[..., None]
    v = (V[i, j] * (1 - b) + V[i, j + 1] * b) * (1 - a) + (V[i + 1, j] * (1 - b) + V[i + 1, j + 1] * b) * a
    v[~ok] = np.nan
    return v


def quality(G, step):
    """how flat a grid is: angle between rows and columns (difference to 90 degrees) and stretch of the steps; median and 90 % value"""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        a, b = np.diff(G, axis=1)[:-1], np.diff(G, axis=0)[:, :-1]
        la, lb = np.linalg.norm(a, axis=-1), np.linalg.norm(b, axis=-1)
        t = np.degrees(np.arcsin(np.clip(np.abs((a * b).sum(-1)) / (la * lb), 0, 1)))
    s = np.r_[la[np.isfinite(la)], lb[np.isfinite(lb)]] / step
    s = np.maximum(s, 1 / np.maximum(s, 1e-6)) - 1
    t = t[np.isfinite(t)]
    return dict(
        angle=round(float(np.median(t)), 1),
        angle90=round(float(np.quantile(t, 0.9)), 1),
        stretch=round(float(np.median(s)), 3),
        stretch90=round(float(np.quantile(s, 0.9)), 3),
    )


def segment(folder, out=None):
    """gives a tifxyz segment a flat grid, in place or in the folder `out`; every other tif on the same grid goes along (nearest point).
    Returns the places of the new points on the old grid and the quality before and after."""
    from .segments import surface

    out = out or folder
    G = np.stack([tifffile.imread(f"{folder}/{c}.tif") for c in "xyz"], -1).astype(np.float64)
    ok = (G > 0).all(-1)
    G[~ok] = np.nan
    info = json.load(open(f"{folder}/meta.json"))
    step = 1 / info["scale"][0]
    P = places(G, step)
    N = take(G, P[..., 0], P[..., 1])
    good = np.isfinite(N[..., 0])
    more = {
        os.path.basename(f): tifffile.imread(f)
        for f in glob.glob(f"{folder}/*.tif")
        if os.path.basename(f) not in ("x.tif", "y.tif", "z.tif")
    }
    os.makedirs(out, exist_ok=True)
    X = np.where(good[..., None], np.round(N * 8) / 8, -1.0).astype(np.float32)  # steps of 0.3 um: smaller files
    for i, c in enumerate("xyz"):
        tifffile.imwrite(f"{out}/{c}.tif", X[..., i], photometric="minisblack", compression="zlib")
    for f, v in more.items():
        if v.shape[:2] == G.shape[:2]:
            w = np.nan_to_num(take(v.astype(np.float64), P[..., 0], P[..., 1], near=True))
            tifffile.imwrite(f"{out}/{f}", np.where(good, w, 0).astype(v.dtype), photometric="minisblack", compression="zlib")
    v = X[good]
    A = surface(X, good)
    if "area_vx2" in info:
        info["area_cm2"] = info["area_cm2"] * A / info["area_vx2"]
        info["area_vx2"] = int(A)
    info["bbox"] = [v.min(0).tolist(), v.max(0).tolist()]
    info["grid"] = "flat"
    json.dump(info, open(f"{out}/meta.json", "w"), indent=1)
    return P, quality(G, step), quality(N, step), X.shape[:2], info.get("area_cm2")


def folder(segments, out=None, threads=4, say=print):
    """every segment of a folder"""
    out = out or segments
    names = sorted(d for d in os.listdir(segments) if os.path.exists(f"{segments}/{d}/x.tif"))
    if not names:
        raise SystemExit(f"no segments in {segments}")
    size = {}
    with ThreadPoolExecutor(threads) as pool:
        for d, (_, a, b, shape, area) in zip(names, pool.map(lambda d: segment(f"{segments}/{d}", f"{out}/{d}"), names)):
            size[d] = (*shape, area)
            say(f"{d}: angle off by {a['angle']} -> {b['angle']} degrees, stretch {a['stretch']:.1%} -> {b['stretch']:.1%}")
    if os.path.exists(f"{segments}/windings.csv"):
        T = list(csv.DictReader(open(f"{segments}/windings.csv", newline="")))
        for r in T:
            if r["folder"] in size:
                r["rows"], r["cols"] = size[r["folder"]][:2]
                r["area_cm2"] = round(size[r["folder"]][2], 2)
        with open(f"{out}/windings.csv", "w", newline="") as o:
            w = csv.DictWriter(o, list(T[0]))
            w.writeheader()
            w.writerows(T)


def self_test():
    """a sheet rolled round a leaning axis, cut into slices, columns pushed to and fro: the new grid must be square again"""
    R, lean, step = 900.0, np.radians(12), 20.0
    z = np.arange(120)[:, None] * step
    a = np.arange(170)[None] * step / R + 0.25 * np.sin(z / 500)  # angle round the leaning axis
    b = (z - R * np.sin(a) * np.sin(lean)) / np.cos(lean)  # way along it
    x, y = R * np.cos(a), R * np.sin(a) * np.cos(lean) - b * np.sin(lean)
    G = np.stack([x, y, np.broadcast_to(z, x.shape)], -1) + 5000
    G[50:58, 60:75] = np.nan
    P = places(G, step, ((8, 60), (4, 10)))
    q0, q1 = quality(G, step), quality(take(G, P[..., 0], P[..., 1]), step)
    assert q0["angle90"] > 15 and q1["angle90"] < 1.5 and q1["stretch90"] < 0.02, (q0, q1)
    more = np.isfinite(P[..., 0]).sum() / np.isfinite(G[..., 0]).sum()
    print(f"flattening: angle off by up to {q0['angle90']} -> {q1['angle90']} degrees, stretch {q0['stretch90']:.1%} -> {q1['stretch90']:.1%}, points x {more:.2f}")
    # the same sheet with a piece that lies 30 steps further out: the plain layout folds, the one that is used must not
    out = np.stack([x - x.mean(), y - y.mean(), np.zeros_like(x)], -1)
    G[40:80, 60:110] += (30 * step * out / np.linalg.norm(out, axis=-1, keepdims=True))[40:80, 60:110]
    plain, used = folds(_places(G, step, ((8, 60), (4, 10)))), folds(places(G, step, ((8, 60), (4, 10))))
    assert plain > 0.02 and used < 0.005, (plain, used)
    print(f"a sheet with a jump: {plain:.1%} of the cells folded, {used:.1%} as it is laid out")
