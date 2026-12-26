"""Flat pictures of segments: the grey values of the scan on the papyrus, one image per segment. First row and first column are those of the
segment, so row and column of a pixel times pixel / step give the place in x.tif, y.tif and z.tif. Every pixel is the mean of three layers half a
voxel apart, the sheet in the middle. The scan is read once, from top to bottom, whatever the number of segments; one level coarser than
the fit is enough (an eighth of the download).
"""

import json
import os
import re
import tempfile
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import tifffile
from .ct import CT
from .layers import slope
from .snap import _profiles

EDGE = 4  # slices of the chunks above and below that are kept
WIDE = 512  # pixels along the sheet worked on at a time


class _Segment:
    """the points of a segment on the disk, in the voxels of one level of the scan"""

    def __init__(s, folder, file, level, pixel):
        P = np.stack([tifffile.imread(f"{folder}/{c}.tif") for c in "xyz"], -1).astype(np.float32)
        P[~(np.isfinite(P).all(-1) & (P >= 0).all(-1))] = np.nan
        P /= 2.0**level
        scale = json.load(open(f"{folder}/meta.json"))["scale"]  # points per level-0 voxel
        s.step = pixel * scale[1], pixel * scale[0]  # points per pixel
        s.shape = tuple(int((n - 1) / d + 1e-6) + 1 for n, d in zip(P.shape[:2], s.step))
        z = np.where(np.isfinite(P[..., 2]), P[..., 2], np.inf)
        s.low = z.min(1)
        s.high = np.where(np.isfinite(z), z, -np.inf).max(1)
        s.P = np.lib.format.open_memmap(file, "w+", P.dtype, P.shape)
        s.P[:] = P
        s.image = np.zeros(s.shape, np.uint8)

    def rows(s, z0, z1):
        """pixel rows that can touch the slices z0 .. z1, and the points they need"""
        i = np.flatnonzero((s.high >= z0 - 2) & (s.low <= z1 + 2))
        if not len(i):
            return None
        a, b = max(0, i[0] - 1), min(len(s.low), i[-1] + 2)
        v = np.arange(int(np.ceil(a / s.step[0])), min(s.shape[0], int((b - 1) / s.step[0]) + 1))
        return (v, a, b) if len(v) else None

    def points(s, v, a, b, u):
        """points and normals of the pixel rows v and columns u; a .. b: rows of points around them"""
        x = u * s.step[1]
        c, d = max(0, int(x[0]) - 1), min(s.P.shape[1], int(x[-1]) + 3)
        a = max(0, a - 1)
        G = np.array(s.P[a : min(s.P.shape[0], b + 1), c:d])
        if min(G.shape[:2]) < 2 or not np.isfinite(G[..., 0]).any():
            return None
        N = np.cross(slope(G, 1), slope(G, 0))
        y = v * s.step[0] - a
        x = x - c
        i, j = np.minimum(y.astype(int), G.shape[0] - 2), np.minimum(x.astype(int), G.shape[1] - 2)
        p, q = (y - i)[:, None, None], (x - j)[None, :, None]
        i, j = i[:, None], j[None]
        at = lambda A: (A[i, j] * (1 - q) + A[i, j + 1] * q) * (1 - p) + (A[i + 1, j] * (1 - q) + A[i + 1, j + 1] * q) * p
        P, N = at(G), at(N)
        with np.errstate(invalid="ignore", divide="ignore"):
            N = N / np.linalg.norm(N, axis=-1, keepdims=True)
        P[~np.isfinite(N).all(-1)] = np.nan
        return P, N


def pictures(segments, out, url, pixel=16, site=None, fetch=48, say=print):
    """url: one level of the scan, a folder or an address that ends in the number of the level. pixel: size of a pixel in level-0 voxels"""
    m = re.search(r"/(\d+)/?$", str(url).replace("\\", "/"))
    if not m:
        raise SystemExit("the address of the scan must end in the number of a level, for example .../scan.zarr/3")
    ct = CT(url, site)
    n = ct.n
    names = sorted(d for d in os.listdir(segments) if os.path.exists(f"{segments}/{d}/x.tif"))
    os.makedirs(out, exist_ok=True)
    off = np.array([-0.5, 0.0, 0.5])
    with (
        tempfile.TemporaryDirectory(dir=out, ignore_cleanup_errors=True) as tmp,
        ThreadPoolExecutor(fetch) as web,
        ThreadPoolExecutor(max(2, (os.cpu_count() or 4) // 2)) as cpu,
    ):
        S = dict(zip(names, cpu.map(lambda d: _Segment(f"{segments}/{d}", f"{tmp}/{d}.npy", int(m[1]), pixel), names)))
        if not S:
            raise SystemExit(f"no segments in {segments}")
        z = [min(s.low.min() for s in S.values()), max(s.high.max() for s in S.values())]
        have = {}

        def columns(a):
            """chunks of layer a that a sheet touches"""
            K = set()
            for s in S.values():
                r = s.rows(a * n - EDGE, a * n + n + EDGE)
                if r:
                    p = s.P[r[1] : r[2], ::4].reshape(-1, 3)
                    p = p[np.isfinite(p[:, 0])]
                    for o in ((-9, -9), (-9, 9), (9, -9), (9, 9)):  # 4 points of the grid are at most 10 voxels
                        q = ((p[:, 1::-1] + o) // n).astype(int)
                        K |= set(map(tuple, np.unique(q, axis=0)))
            return [(a, b, c) for b, c in K if 0 <= b * n < ct.shape[1] and 0 <= c * n < ct.shape[2]]

        def layer(a):
            if 0 <= a * n < ct.shape[0]:
                for k in columns(a):
                    have[k] = web.submit(ct.chunk, k)

        first, last = int(z[0]) // n, int(z[1]) // n
        layer(first - 1)
        layer(first)
        for a in range(first, last + 1):
            layer(a + 1)
            K = [k for k in have if k[0] in (a - 1, a, a + 1)]
            if K:
                y0, x0 = (min(k[i] for k in K) for i in (1, 2))
                y1, x1 = (max(k[i] for k in K) + 1 for i in (1, 2))
                V = np.zeros((n + 2 * EDGE, (y1 - y0) * n, (x1 - x0) * n), np.uint8)
                for k in K:
                    c = have[k].result()
                    if c is None:
                        continue
                    y, x = (k[1] - y0) * n, (k[2] - x0) * n
                    to = {a - 1: slice(0, EDGE), a: slice(EDGE, EDGE + n), a + 1: slice(EDGE + n, None)}[k[0]]
                    V[to, y : y + n, x : x + n] = {a - 1: c[-EDGE:], a: c, a + 1: c[:EDGE]}[k[0]]

                def part(job):
                    s, (v, p, q), u = job
                    g = s.points(v, p, q, u)
                    if g is None:
                        return
                    P, N = g
                    here = (P[..., 2] >= a * n) & (P[..., 2] < a * n + n)
                    if not here.any():
                        return
                    P[~here] = np.nan
                    O = np.zeros((*P.shape[:2], 3), np.uint8)
                    _profiles(V, a * n - EDGE, y0 * n, x0 * n, P.astype(float), N.astype(float), off, O)
                    o = np.round(O.mean(-1)).astype(np.uint8)
                    s.image[v[0] : v[-1] + 1, u[0] : u[-1] + 1][here] = np.maximum(o[here], 1)

                jobs = []
                for s in S.values():
                    r = s.rows(a * n, a * n + n)
                    if r:
                        jobs += [(s, r, np.arange(c, min(c + WIDE, s.shape[1]))) for c in range(0, s.shape[1], WIDE)]
                list(cpu.map(part, jobs))
            for k in [k for k in have if k[0] < a]:
                del have[k]
            say(f"   pictures: slices up to {min(a * n + n, int(z[1]) + 1)} of {int(z[1]) + 1}")
        for s in S.values():
            s.P._mmap.close()

        def save(d):
            tifffile.imwrite(f"{out}/{d}.tif", S[d].image, photometric="minisblack", compression="zlib")

        list(cpu.map(save, names))
    return {d: s.shape for d, s in S.items()}


def self_test():
    """a scan whose grey value tells the place, a slanted plane in it that crosses the border between two chunks"""
    with tempfile.TemporaryDirectory() as d:
        z, y, x = np.mgrid[:128, :128, :64].astype(np.float32)
        V = np.round(x + y / 2 + z).astype(np.uint8)
        os.makedirs(f"{d}/scan.zarr/3")
        info = {"shape": [128, 128, 64], "chunks": [64] * 3, "dtype": "|u1", "compressor": None}
        json.dump(info, open(f"{d}/scan.zarr/3/.zarray", "w"))
        for k in np.ndindex(2, 2):
            V[tuple(slice(64 * i, 64 * i + 64) for i in k)].tofile(f"{d}/scan.zarr/3/{k[0]}.{k[1]}.0")
        r, c = np.mgrid[:33, :17] * 2.5  # a point every 2.5 voxels of level 3 = 20 voxels of level 0
        e = np.array([0.6, 0.8, 0.0])
        P = np.array([10.0, 12.0, 20.0]) + c[..., None] * e + r[..., None] * np.array([0, 0.6, 0.8])
        G = (P * 8).astype(np.float32)
        G[3, 4] = -1
        os.makedirs(f"{d}/segments/w001")
        for i, k in enumerate("xyz"):
            tifffile.imwrite(f"{d}/segments/w001/{k}.tif", G[..., i])
        json.dump({"scale": [0.05, 0.05]}, open(f"{d}/segments/w001/meta.json", "w"))
        s = pictures(f"{d}/segments", f"{d}/out", f"{d}/scan.zarr/3", say=lambda *_: None)
        I = tifffile.imread(f"{d}/out/w001.tif").astype(float)
        assert I.shape == s["w001"] == (41, 21), I.shape
        q = np.stack(np.meshgrid(np.arange(41) * 2.0, np.arange(21) * 2.0, indexing="ij"), -1)
        want = 10 + q[..., 1] * 0.6 + (12 + q[..., 1] * 0.8 + q[..., 0] * 0.6) / 2 + 20 + q[..., 0] * 0.8
        hole = I == 0
        off = np.abs(I - want)[~hole].max()
        assert hole.sum() in range(1, 12) and off < 1.6, (hole.sum(), off)
        print(f"pictures: {I.size} pixels, largest difference {off:.1f} grey values")
