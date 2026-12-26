"""Geometry shared by all steps.

Points are x, y, z in FIT VOXELS (level 2 of a 2.4 um scan or level 0 of a 9 um scan), the frame in which villa's spiral fit works. The
umbilicus is kept in QUARTER fit voxels (the level-0 voxels of a 2.4 um scan), so every function that works around it gets `4 * points`.

Winding numbers: every winding ("wrap") is cut at the scroll angle -pi / +pi seen from the umbilicus. Going once around, wrap k at +pi
continues as wrap k + sense at -pi; `sense` is +1 or -1 and belongs to the scroll."""

import json
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree

TW = 2 * np.pi


def umbilicus(path, level=2):
    """control points of a villa umbilicus.json (level-0 voxels of the scan) as rows z, y, x in quarter fit voxels, sorted by height;
    level = zarr level of the scan at which the fit works"""
    p = json.load(open(path))["control_points"]
    return np.array(sorted([(q["z"], q["y"], q["x"]) for q in p]), float) * 2.0 ** (2 - level)


def angle(U, p):
    """scroll angle of points x, y, z (quarter fit voxels) around the umbilicus"""
    return np.arctan2(p[:, 1] - np.interp(p[:, 2], U[:, 0], U[:, 1]), p[:, 0] - np.interp(p[:, 2], U[:, 0], U[:, 2]))


def axis(U, z):
    """x and y of the umbilicus at heights z, all in fit voxels"""
    return np.interp(z * 4, U[:, 0], U[:, 2]) / 4, np.interp(z * 4, U[:, 0], U[:, 1]) / 4


def load_rays(folder, band=None):
    """The sheet crossings of the winding surface model, in the store format that villa's spiral fit reads (`winding_inference_crossings`).
    A ray is a straight line through a few sheets; `t` are its crossings with sheets, `l` the sheet count along the ray (starting anywhere). band = first
    and last slice: only the rays that start there.
    """
    d = Path(folder)
    m = json.loads((d / "manifest.json").read_text())
    K = ("ray_origin_zyx", "ray_step_zyx", "crossing_t", "crossing_level")
    A = [{k: np.load(d / h["name"] / f"{k}.npy") for k in K + ("crossing_offsets",)} for h in m["shards"]]
    a = A[0]
    if len(A) > 1:
        n = np.concatenate([np.diff(q["crossing_offsets"]) for q in A])
        a = {k: np.concatenate([q[k] for q in A]) for k in K}
        a["crossing_offsets"] = np.concatenate([[0], np.cumsum(n)])
    if band:
        z, n = a["ray_origin_zyx"][:, 0], np.diff(a["crossing_offsets"])
        g = (z >= band[0]) & (z < band[1])
        a = {k: a[k][g if k.startswith("ray") else np.repeat(g, n)] for k in K}
        a["crossing_offsets"] = np.concatenate([[0], np.cumsum(n[g])])
    return dict(
        o=a["ray_origin_zyx"][:, ::-1].astype(float),
        s=a["ray_step_zyx"][:, ::-1].astype(float),
        off=a["crossing_offsets"],
        t=a["crossing_t"].astype(float),
        l=a["crossing_level"].astype(float),
    )


def ray_turns(st, U, sense):
    """Crossings of all rays: ray index, position, scroll angle, level with the seam taken out, whole turns taken out.
    With W(ray) = the unknown whole number of a ray, the crossing lies on wrap W(ray) + level."""
    r = np.repeat(np.arange(len(st["o"])), np.diff(st["off"]))
    X = st["o"][r] + st["t"][:, None] * st["s"][r]
    th = angle(U, X * 4)
    f = th[st["off"][:-1]][r]
    d = th - f
    tn = np.round(((d + np.pi) % (2 * np.pi) - np.pi - d) / (2 * np.pi))
    return r, X, th, st["l"] + sense * tn, tn


class Curves:
    """Curves given as points (fit voxels, x y z) with curve ids 0 .. n-1 in blocks: arclength, unwrapped scroll angle, division into pieces."""

    def __init__(s, U, P, I, piece):
        s.P, s.I, s.piece_length = P, I, piece
        b = np.r_[0, np.flatnonzero(np.diff(I)) + 1, len(I)]
        d = np.linalg.norm(np.diff(P, axis=0), axis=1).astype(float)
        d[b[1:-1] - 1] = 0
        G = np.r_[0, np.cumsum(d)]
        s.S = G - G[b[:-1]][I]
        s.L = s.S[b[1:] - 1]
        a = angle(U, P.astype(float) * 4)
        w = np.diff(a)
        w = (w + np.pi) % (2 * np.pi) - np.pi
        w[b[1:-1] - 1] = 0
        c = np.r_[0, np.cumsum(w)]
        s.A = c - c[b[:-1]][I] + a[b[:-1]][I]
        s.np = np.maximum((s.L // piece).astype(int), 1)
        s.base = np.r_[0, np.cumsum(s.np)]
        s.b = b

    def piece(s, j):
        i = s.I[j]
        return s.base[i] + np.minimum((s.S[j] // s.piece_length).astype(int), s.np[i] - 1)


def hits(C, X, nrm, th, m, sense, lat=8.0, tol=4.0, chunk=40000):
    """Where curves pass through the sheet of a ray crossing: within `lat` voxels sideways and `tol` voxels along the normal.
    Returns crossing, curve point, sideways distance, offset along the normal, and v = winding(curve piece) - winding(ray).
    """
    T = cKDTree(C.P)
    out = []
    for c in range(0, len(X), chunk):
        L = T.query_ball_point(X[c : c + chunk], (lat**2 + tol**2) ** 0.5, workers=5, return_sorted=False)
        q = np.fromiter((len(x) for x in L), int, len(L))
        x = np.repeat(np.arange(c, c + len(L)), q)
        j = np.concatenate([np.array(y, np.int64) for y in L if y]) if q.sum() else np.zeros(0, int)
        e = C.P[j] - X[x]
        nd = (e * nrm[x]).sum(1)
        la = np.sqrt(np.maximum((e * e).sum(1) - nd * nd, 0))
        ok = (np.abs(nd) < tol) & (la < lat)
        x, j, nd, la = x[ok], j[ok], nd[ok], la[ok]
        o = np.lexsort((la, C.I[j], x))
        x, j, nd, la = x[o], j[o], nd[o], la[o]
        f = np.r_[True, (np.diff(x) != 0) | (np.diff(C.I[j]) != 0)] if len(x) else np.zeros(0, bool)
        x, j, nd, la = x[f], j[f], nd[f], la[f]
        tn = np.round((C.A[j] - th[x]) / (2 * np.pi))
        out.append((x, j, la.astype(np.float32), nd.astype(np.float32), (m[x] - sense * tn).astype(np.int16)))
    return tuple(np.concatenate([o[i] for o in out]) for i in range(5))
