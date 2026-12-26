"""The layers of the scan around a segment, as a zarr (layers, rows, columns) for villa's ink programs.

The geometry is that of villa's vc_render_tifxyz with --scale 1: one pixel per voxel of the scan level that is read, layers one voxel apart, the sheet
in the middle of the stack. The layers follow each other along d(point)/d(column) x d(point)/d(row). In segments laid out like villa's that direction
points out of the scroll; `inward` turns the order round (villa: --flip-normals).
"""

import json
import os
import re
import warnings
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import tifffile
from .ct import CT
from .snap import _profiles

TILE = 128  # pixels along a chunk of the zarr


def slope(P, axis):
    """step from point to point along an axis: the mean of the steps before and after a point, or the one that exists"""
    d = np.diff(P, axis=axis)
    gap = np.full_like(np.take(P, [0], axis), np.nan)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")  # points without a neighbour give nan
        return np.nanmean([np.concatenate([d, gap], axis), np.concatenate([gap, d], axis)], 0)


class Segment:
    """a tifxyz segment in the voxels of one level of the scan"""

    def __init__(s, folder, level):
        P = np.stack([tifffile.imread(f"{folder}/{c}.tif") for c in "xyz"], -1).astype(np.float32)
        P[~(np.isfinite(P).all(-1) & (P >= 0).all(-1))] = np.nan
        f = 2.0**level
        sx, sy = json.load(open(f"{folder}/meta.json"))["scale"]  # grid points per level-0 voxel
        s.P, s.step = P / f, (f * sy, f * sx)  # grid rows and columns per pixel
        s.N = np.cross(slope(s.P, 1), slope(s.P, 0)).astype(np.float32)
        s.shape = tuple(int(round((n - 1) / d)) + 1 for n, d in zip(P.shape[:2], s.step))

    def points(s, rows, cols):
        """points (x, y, z) and unit normals at these pixels; nan where the segment has a hole"""
        v, u = rows * s.step[0], cols * s.step[1]
        i = np.clip(v.astype(int), 0, s.P.shape[0] - 2)
        j = np.clip(u.astype(int), 0, s.P.shape[1] - 2)
        a, b = np.clip(v - i, 0, 1)[:, None, None], np.clip(u - j, 0, 1)[None, :, None]
        g = (
            lambda A: (A[i][:, j] * (1 - b) + A[i][:, j + 1] * b) * (1 - a)
            + (A[i + 1][:, j] * (1 - b) + A[i + 1][:, j + 1] * b) * a
        )
        P, N = g(s.P), g(s.N)
        with np.errstate(invalid="ignore", divide="ignore"):
            N = N / np.linalg.norm(N, axis=-1, keepdims=True)
        P[~np.isfinite(N).all(-1)] = np.nan
        return P, N


def layers(folder, out, url, n=28, part=None, inward=False, site=None, fetch=48, say=print):
    """n: number of layers. part: (first row, first column, rows, columns) in pixels, or None for the whole segment.
    url: one level of the scan, a folder or an address that ends in the number of the level"""
    import numcodecs

    m = re.search(r"/(\d+)/?$", str(url).replace("\\", "/"))
    if not m:
        raise SystemExit("the address of the scan must end in the number of a level, for example .../scan.zarr/2")
    ct, S = CT(url, site), Segment(folder, int(m[1]))
    r0, c0, h, w = part or (0, 0, *S.shape)
    h, w = min(h, S.shape[0] - r0), min(w, S.shape[1] - c0)
    if min(r0, c0) < 0 or min(h, w) < 1:
        raise SystemExit(
            f"the segment has {S.shape[0]} rows and {S.shape[1]} columns of pixels at this level of the scan"
        )
    off = (np.arange(n) - (n - 1) / 2) * (-1 if inward else 1)
    codec = numcodecs.Blosc("zstd", 3)
    os.makedirs(out, exist_ok=True)
    json.dump(
        {
            "zarr_format": 2,
            "shape": [n, h, w],
            "chunks": [n, TILE, TILE],
            "dtype": "|u1",
            "compressor": codec.get_config(),
            "fill_value": 0,
            "filters": None,
            "order": "C",
            "dimension_separator": "/",
        },
        open(f"{out}/.zarray", "w"),
        indent=1,
    )
    json.dump(
        {
            "segment": os.path.basename(os.path.normpath(folder)),
            "scan": str(url),
            "first_row": r0,
            "first_column": c0,
            "layers": "outside to inside" if inward else "inside to outside",
        },
        open(f"{out}/.zattrs", "w"),
        indent=1,
    )
    reach = (n - 1) / 2 + 1

    def tile(a, b):
        P, N = S.points(r0 + np.arange(a, min(a + TILE, h)), c0 + np.arange(b, min(b + TILE, w)))
        ok = np.isfinite(P[..., 0])
        if not ok.any():
            return None
        lo = np.maximum(np.floor(P[ok].min(0) - reach).astype(int), 0)[::-1]  # z, y, x
        hi = np.minimum(np.ceil(P[ok].max(0) + reach).astype(int) + 2, ct.shape[::-1])[::-1]
        if (hi - lo < 2).any():
            return None
        return b, P, N, lo, hi, [k for k in np.ndindex(*((hi - 1) // ct.n - lo // ct.n + 1))]

    def cut(a, t, have):
        b, P, N, lo, hi, _ = t
        V = np.zeros(hi - lo, np.uint8)
        for k in keys(t):
            c = have[k].result()
            if c is None:
                continue
            o = np.array(k) * ct.n
            p, q = np.maximum(lo, o), np.minimum(hi, o + ct.n)
            V[tuple(slice(*v) for v in zip(p - lo, q - lo))] = c[tuple(slice(*v) for v in zip(p - o, q - o))]
        O = np.zeros((*P.shape[:2], n), np.uint8)
        _profiles(V, *(int(v) for v in lo), P.astype(float), N.astype(float), off, O)
        if O.any():
            B = np.zeros((n, TILE, TILE), np.uint8)
            B[:, : O.shape[0], : O.shape[1]] = O.transpose(2, 0, 1)
            os.makedirs(f"{out}/0/{a // TILE}", exist_ok=True)
            open(f"{out}/0/{a // TILE}/{b // TILE}", "wb").write(codec.encode(B.tobytes()))
        return int(np.isfinite(P[..., 0]).sum())

    def keys(t):
        first = t[3] // ct.n
        return [tuple(int(v) for v in first + k) for k in t[5]]

    have, done = {}, 0
    with ThreadPoolExecutor(fetch) as web, ThreadPoolExecutor(max(2, (os.cpu_count() or 4) // 2)) as cpu:
        for a in range(0, h, TILE):
            T = [t for t in cpu.map(lambda b: tile(a, b), range(0, w, TILE)) if t]
            need = {k for t in T for k in keys(t)}
            have = {k: have.get(k) or web.submit(ct.chunk, k) for k in need}  # those of the band before stay
            done += sum(cpu.map(lambda t: cut(a, t, have), T))
            say(f"   rows {r0 + a} to {r0 + min(a + TILE, h)} of {r0 + h}")
    return dict(shape=(n, h, w), pixels=done)


def self_test():
    """a scan whose grey value tells the place: x + 2 y in the lower half and z above; a slanted sheet with a hole"""
    import tempfile
    import numcodecs

    with tempfile.TemporaryDirectory() as d:
        z, y, x = np.mgrid[:128, :128, :128].astype(np.float32)
        codec = numcodecs.Blosc("zstd", 1)
        for lev, V in (("A", x / 2 + y), ("B", z)):
            os.makedirs(f"{d}/{lev}.zarr/2")
            json.dump(
                {
                    "shape": [128] * 3,
                    "chunks": [128] * 3,
                    "dtype": "|u1",
                    "compressor": codec.get_config(),
                    "dimension_separator": ".",
                },
                open(f"{d}/{lev}.zarr/2/.zarray", "w"),
            )
            open(f"{d}/{lev}.zarr/2/0.0.0", "wb").write(codec.encode(np.round(V).astype(np.uint8).tobytes()))
        r, c = np.mgrid[:17, :17] * 5.0  # a point every 5 voxels of level 2 = 20 voxels of level 0
        e = np.array([0.6, 0.8, 0.0])  # direction of the columns; the rows run along z
        P = np.array([20.0, 30.0, 20.0]) + c[..., None] * e + r[..., None] * np.array([0, 0, 1.0])
        P = P * 4
        P[3, 4] = -1
        os.makedirs(f"{d}/w001")
        for i, k in enumerate("xyz"):
            tifffile.imwrite(f"{d}/w001/{k}.tif", P[..., i].astype(np.float32))
        json.dump({"scale": [0.05, 0.05]}, open(f"{d}/w001/meta.json", "w"))
        out = {}
        for k in "AB":
            i = layers(f"{d}/w001", f"{d}/{k}_out", f"{d}/{k}.zarr/2", n=9, say=lambda *_: None)
            n, h, w = i["shape"]
            b = np.frombuffer(codec.decode(open(f"{d}/{k}_out/0/0/0", "rb").read()), np.uint8).reshape(n, TILE, TILE)[
                :, :h, :w
            ]
            out[k] = b.astype(float)
        assert (h, w) == (81, 81)
        N = np.cross(e, [0, 0, 1.0])
        q = np.arange(81.0)
        for m in range(9):
            want = (20 + q * e[0] + (m - 4) * N[0]) / 2 + 30 + q * e[1] + (m - 4) * N[1]
            row = out["A"][m, 60]
            assert np.abs(row - want).max() < 1.1, (m, np.abs(row - want).max())
            assert np.abs(out["B"][m, 40:, 60] - (20 + q[40:])).max() < 0.6
        assert (out["A"][:, 11:19, 16:24] == 0).all() and (out["A"][:, 30, 20] > 0).all()
    print("layers around a segment: place, spacing, order and holes right")
