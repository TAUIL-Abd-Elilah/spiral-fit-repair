"""Moves sheets onto the papyrus surface, in one pass over the CT.

At every 4th voxel of every winding the CT is read along the outward normal and compared with the mean profile across a sheet, measured at the
crossings of the winding model (`sheet_profile`). Semi-global matching picks a displacement of -5 .. 5 voxels that follows the papyrus and
changes smoothly over the sheet. Several unrolls of one window can share the pass. Of the CT only the flat images are stored: the grey values on
the snapped surface (mean of 3 voxels across it), one image per winding, 4 fit voxels (38 um) a pixel, laid out like the segments.
"""

import json
import os
import time
from concurrent.futures import ThreadPoolExecutor
import numba as nb
import numpy as np
import tifffile
from scipy.ndimage import gaussian_filter1d, map_coordinates
from .ct import CT
from .geometry import TW, axis
from .segments import layout
from .sheets import Flat

CH, RNG, P1, P2, PRIOR, S0, STEP, OV, MR, NT = 128, 5, 0.3, 1.0, 0.05, 10.0, 4, 16, 24, 2160
OFF = np.arange(-RNG - 8, RNG + 7).astype(np.float64)
LAB = np.arange(-RNG, RNG + 1)


@nb.njit(nogil=True, cache=True)
def _response(p, h, lab, c0, s0):
    # correlation of the profile p with the template h for every displacement, damped where the CT is flat
    H, W, _ = p.shape
    L = len(lab)
    n = len(h)
    o = np.empty((H, W, L), np.float32)
    for i in range(H):
        for j in range(W):
            for l in range(L):
                b = c0 + lab[l] - 8
                m = 0.0
                v = 0.0
                s = 0.0
                for q in range(n):
                    x = float(p[i, j, b + q])
                    m += x
                    v += x * x
                    s += h[q] * x
                m /= n
                v = max(v / n - m * m, 0.0)
                o[i, j, l] = s / (np.sqrt(n * v) + s0 * np.sqrt(n))
    return o


@nb.njit(nogil=True, cache=True)
def _match(C, P1, P2):
    # semi-global matching over 8 directions; one step costs P1, any jump P2
    H, W, L = C.shape
    S = np.zeros((H, W, L), np.float32)
    cur = np.empty((W, L), np.float32)
    prev = np.empty((W, L), np.float32)
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)):
        ys = range(H) if dy >= 0 else range(H - 1, -1, -1)
        for y in ys:
            xs = range(W) if dx >= 0 else range(W - 1, -1, -1)
            for x in xs:
                yy, xx = y - dy, x - dx
                if yy < 0 or yy >= H or xx < 0 or xx >= W:
                    for l in range(L):
                        cur[x, l] = C[y, x, l]
                else:
                    q = cur[xx] if dy == 0 else prev[xx]
                    mn = q[0]
                    for l in range(1, L):
                        mn = min(mn, q[l])
                    for l in range(L):
                        b = min(q[l], mn + P2)
                        if l > 0:
                            b = min(b, q[l - 1] + P1)
                        if l < L - 1:
                            b = min(b, q[l + 1] + P1)
                        cur[x, l] = C[y, x, l] + b - mn
                for l in range(L):
                    S[y, x, l] += cur[x, l]
            prev[:] = cur
    return S


@nb.njit(nogil=True, cache=True)
def _best(S, lab):
    # winner with a parabola between the displacements
    H, W, L = S.shape
    o = np.empty((H, W), np.float32)
    for i in range(H):
        for j in range(W):
            m = 0
            for l in range(1, L):
                if S[i, j, l] < S[i, j, m]:
                    m = l
            d = 0.0
            if 0 < m < L - 1:
                a, b, c = S[i, j, m - 1], S[i, j, m], S[i, j, m + 1]
                e = a - 2 * b + c
                d = 0.5 * (a - c) / e if e > 1e-9 else 0.0
            o[i, j] = lab[m] + min(max(d, -0.5), 0.5)
    return o


@nb.njit(nogil=True, cache=True)
def _profiles(vol, z0, y0, x0, P, Nn, off, out):
    # trilinear CT at P + off * N; heights outside the block take its first or last slice
    nz, ny, nx = vol.shape
    for i in range(P.shape[0]):
        for j in range(P.shape[1]):
            if not np.isfinite(P[i, j, 0]):
                out[i, j] = 0
                continue
            for m in range(len(off)):
                o = off[m]
                z, y, x = (
                    P[i, j, 2] + o * Nn[i, j, 2] - z0,
                    P[i, j, 1] + o * Nn[i, j, 1] - y0,
                    P[i, j, 0] + o * Nn[i, j, 0] - x0,
                )
                b, d = int(np.floor(y)), int(np.floor(x))
                a = min(max(int(np.floor(z)), 0), nz - 2)
                if b < 0 or d < 0 or b >= ny - 1 or d >= nx - 1:
                    out[i, j, m] = 0
                    continue
                f, g, h = min(max(z - a, 0.0), 1.0), y - b, x - d
                c0 = (vol[a, b, d] * (1 - h) + vol[a, b, d + 1] * h) * (1 - g) + (
                    vol[a, b + 1, d] * (1 - h) + vol[a, b + 1, d + 1] * h
                ) * g
                c1 = (vol[a + 1, b, d] * (1 - h) + vol[a + 1, b, d + 1] * h) * (1 - g) + (
                    vol[a + 1, b + 1, d] * (1 - h) + vol[a + 1, b + 1, d + 1] * h
                ) * g
                out[i, j, m] = int(c0 * (1 - f) + c1 * f + 0.5)


def _radii(m, k, zz, t):
    a = m.W[k][0]
    u = np.clip((zz - m.z0) / m.dz, 0, a.shape[0] - 1.001)
    i = u.astype(int)
    f = (u - i)[:, None]
    s = (t - m.th[0]) / (TW / m.nt)
    j = np.clip(np.floor(s).astype(int), 0, a.shape[1] - 2)
    g = (s - j)[None]
    return (a[i][:, j] * (1 - g) + a[i][:, j + 1] * g) * (1 - f) + (
        a[i + 1][:, j] * (1 - g) + a[i + 1][:, j + 1] * g
    ) * f


def _nodes(m, k, zz, t):
    # positions, outward unit normals, |cos| between normal and radius
    R = _radii(m, k, zz, t)
    ax, ay = axis(m.U, zz)
    c, s = np.cos(t), np.sin(t)
    P = np.stack([ax[:, None] + R * c, ay[:, None] + R * s, np.broadcast_to(zz[:, None], R.shape)], -1)
    n = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1))
    l = np.linalg.norm(n, axis=-1, keepdims=True)
    n /= np.where(l > 1e-6, l, 1.0)
    q = n[..., 0] * c + n[..., 1] * s
    return (
        P.astype(np.float32),
        (n * np.where(q < 0, -1.0, 1.0)[..., None]).astype(np.float32),
        np.abs(q).astype(np.float32),
    )


def _at(H, x):
    # values between the displacements
    x = np.clip(x, 0, 2 * RNG - 0.001)
    i = x.astype(int)
    f = x - i
    return (
        np.take_along_axis(H, i[..., None], 2)[..., 0] * (1 - f)
        + np.take_along_axis(H, i[..., None] + 1, 2)[..., 0] * f
    )


class _Unroll:  # one set of sheets on its way through the layers of the CT
    def __init__(s, U, z, out, zz, down=None):
        s.down = down
        s.m = m = Flat(U, z, 1.0)
        s.out, s.zz = str(out), zz
        s.t = {}
        s.sec = {}
        s.C = {}
        s.H = {}
        s.A = {}
        s.cnt = {k: np.zeros(4) for k in m.W}
        s.n = max(m.W) - m.kmin + 1
        s.tt = -np.pi + (np.arange(NT) + 0.5) * TW / NT
        for k, (a, th) in m.W.items():
            n = max(8, int(round(len(th) / STEP)))
            t = np.interp((np.arange(n) + 0.5) * len(th) / n - 0.5, np.arange(len(th)), th)
            s.t[k] = t
            s.sec[k] = np.searchsorted(t, -np.pi + np.arange(5) * np.pi / 2)
            s.sec[k][0], s.sec[k][-1] = 0, n
        s.base = s.done = s.end = 0
        s.tmp = s.out + ".tmp.npy"
        s.R = np.lib.format.open_memmap(s.tmp, "w+", np.uint16, (s.n, len(zz), NT))
        s.flat = {k: np.zeros((len(zz), len(t)), np.uint8) for k, t in s.t.items()}

    def add(s, i):  # room for the rows of a new layer
        assert i[0] == s.end
        s.end = i[-1] + 1
        for k, t in s.t.items():
            z = lambda old, d, v: (
                np.concatenate([old, np.full((len(i), len(t), *d), v[0], v[1])])
                if old is not None
                else np.full((len(i), len(t), *d), v[0], v[1])
            )
            s.C[k] = z(s.C.get(k), (len(LAB),), (0, np.int8))
            s.H[k] = z(s.H.get(k), (len(LAB),), (0, np.uint8))
            s.A[k] = z(s.A.get(k), (), (1, np.float32))

    def sector(s, k, q, i, buf, z0, y0, x0, h):
        a, b = s.sec[k][q], s.sec[k][q + 1]
        if b <= a:
            return
        a1, b1 = max(0, a - 1), min(len(s.t[k]), b + 1)
        j = np.arange(max(0, i[0] - 1), min(len(s.zz), i[-1] + 2))
        P, n, c = _nodes(s.m, k, s.zz[j], s.t[k][a1:b1])
        g = slice(i[0] - j[0], i[0] - j[0] + len(i))
        w = slice(a - a1, a - a1 + b - a)
        P, n, c = P[g, w], n[g, w], c[g, w]
        o = np.zeros((*P.shape[:2], len(OFF)), np.uint8)
        _profiles(buf, z0, y0, x0, P, n, OFF, o)
        r = _response(o, h, LAB, RNG + 8, S0)
        e = i - s.base
        e = slice(e[0], e[-1] + 1)
        s.C[k][e, a:b] = np.clip(r * 100, -127, 127).astype(np.int8)
        s.H[k][e, a:b] = o[..., 8 : 8 + len(LAB)]
        s.A[k][e, a:b] = np.where(np.isfinite(c), c, 1.0)

    def solve(s, k, stop, T0):  # match the rows held, write the rows done .. stop
        c = _match((PRIOR * np.abs(LAB)).astype(np.float32) - s.C[k].astype(np.float32) / 100, P1, P2)
        d = _best(c, LAB)[s.done - s.base : stop - s.base]
        H = s.H[k][s.done - s.base : stop - s.base]
        A = s.A[k][s.done - s.base : stop - s.base]
        v0 = H[..., RNG].astype(np.float32)
        v1 = _at(H, d + RNG)
        s.flat[k][s.done : stop] = (v1 + _at(H, d + RNG - 1) + _at(H, d + RNG + 1)) / 3 + 0.5
        g = v0 > 0
        s.cnt[k] += (g.sum(), (g & (v0 > T0)).sum(), (g & (v1 > T0)).sum(), np.abs(d).sum())
        zz = s.zz[s.done : stop]
        r = _radii(s.m, k, zz, s.tt)
        e = d / np.maximum(A, 0.5)
        x = np.interp(s.tt, s.t[k], np.arange(len(s.t[k])))
        j = np.clip(x.astype(int), 0, len(s.t[k]) - 2)
        b = (x - j)[None]
        r = r + e[:, j] * (1 - b) + e[:, j + 1] * b
        s.R[k - s.m.kmin, s.done : stop] = np.where(
            np.isfinite(r), np.clip(np.round(np.where(np.isfinite(r), r, 0.0) * 16), 1, 65535), 0
        ).astype(np.uint16)
        cut = max(0, stop - MR - s.base)
        s.C[k], s.H[k], s.A[k] = s.C[k][cut:].copy(), s.H[k][cut:].copy(), s.A[k][cut:].copy()

    def finish(s):
        R = np.array(s.R)
        del s.R
        ok = R > 0
        g = np.where(ok, R, 0).astype(np.int32)
        x = np.diff(g[:, ::5, ::7], axis=0) < 0
        x &= ok[1:, ::5, ::7] & ok[:-1, ::5, ::7]
        cross = float(x.sum() / max(1, (ok[1:, ::5, ::7] & ok[:-1, ::5, ::7]).sum()))
        R = np.where(ok, np.maximum.accumulate(R, 0), 0).astype(np.uint16)
        np.savez(s.out, r16=R, kmin=s.m.kmin, sense=s.m.sense, nt=NT, dz=STEP, z0=int(s.zz[0]))
        os.remove(s.tmp)
        d = s.out.removesuffix(".npz") + "_flat"
        os.makedirs(d, exist_ok=True)
        for k, v in s.flat.items():
            v = v[layout(s.m.sense, s.down)]
            tifffile.imwrite(f"{d}/w{k:03d}.tif", np.ascontiguousarray(v), photometric="minisblack", compression="zlib")
        c = np.array(list(s.cnt.values())).sum(0)
        res = dict(
            on_papyrus_before=round(c[1] / c[0], 4),
            on_papyrus_after=round(c[2] / c[0], 4),
            mean_shift_voxels=round(c[3] / c[0], 2),
            crossing_before_ordering=round(cross, 5),
        )
        print(f"   {os.path.basename(s.out)}: windings {min(s.cnt)}-{max(s.cnt)}, {res}", flush=True)
        return res


def sheet_profile(job, X, normal, fetch=48):
    """mean CT profile across the sheet (offsets -14 .. 14 voxels, outwards) at the crossings of one CT layer in the middle of the window"""
    ct = CT(job.ct)
    a = int(np.mean(job.z)) // CH
    g = (X[:, 2] > a * CH + 22) & (X[:, 2] < a * CH + CH - 22)
    X, n = X[g], normal[g]
    lo = (X.min(0) - 24).astype(int) // CH
    hi = (X.max(0) + 24).astype(int) // CH + 1
    buf = np.zeros((CH, (hi[1] - lo[1]) * CH, (hi[0] - lo[0]) * CH), np.uint8)

    def put(q):
        v = ct.chunk((a, *q))
        if v is not None:
            buf[:, (q[0] - lo[1]) * CH : (q[0] - lo[1] + 1) * CH, (q[1] - lo[0]) * CH : (q[1] - lo[0] + 1) * CH] = v

    c = (X.max(0) + X.min(0)) / 2
    rad = (X.max(0) - X.min(0))[:2].max() / 2 + 24
    inside = lambda b, d: np.hypot(max(0, abs(b * CH + 64 - c[1]) - 64), max(0, abs(d * CH + 64 - c[0]) - 64)) < rad
    with ThreadPoolExecutor(fetch) as ex:
        list(ex.map(put, [(b, d) for b in range(lo[1], hi[1]) for d in range(lo[0], hi[0]) if inside(b, d)]))
    Q = X[:, None] + np.arange(-14, 15)[None, :, None] * n[:, None]
    return map_coordinates(
        buf, [Q[..., 2] - a * CH, Q[..., 1] - lo[1] * CH, Q[..., 0] - lo[0] * CH], order=1, mode="constant"
    ).mean(0)


def papyrus_threshold(job, U, radius, blocks=150):
    """grey value between air and papyrus: the valley of the CT histogram in random blocks of the window (only used to report how much of a sheet lies on papyrus)"""
    ct = CT(job.ct)
    rng = np.random.default_rng(0)
    K = set()
    while len(K) < blocks:
        z = rng.uniform(*job.z)
        r = radius * np.sqrt(rng.uniform())
        t = rng.uniform(0, 2 * np.pi)
        K.add(
            (
                int(z // CH),
                int((np.interp(z * 4, U[:, 0], U[:, 1]) / 4 + r * np.sin(t)) // CH),
                int((np.interp(z * 4, U[:, 0], U[:, 2]) / 4 + r * np.cos(t)) // CH),
            )
        )
    H = np.zeros(256)
    with ThreadPoolExecutor(32) as ex:
        for a in ex.map(ct.chunk, sorted(K)):
            H += np.bincount(a.ravel(), minlength=256) if a is not None else 0
    H[0] = 0
    h = gaussian_filter1d(H, 3.0)
    pk = [i for i in range(2, 254) if h[i] > h[i - 1] and h[i] >= h[i + 1] and h[i] > 0.05 * h.max()]
    return pk[0] + int(np.argmin(h[pk[0] : pk[-1] + 1]))


def snap(job, U, profile, threshold, sheets, threads=6, fetch=48):
    """sheets: list of (sheets dict, output file)"""
    ct = CT(job.ct)
    assert ct.n == CH, "expected chunks of 128"
    t = np.asarray(profile, float)[6:21]
    h = t - t.mean()
    h = (h / np.linalg.norm(h)).astype(np.float64)
    t0 = time.time()
    win = job.z
    zz = np.arange(win[0], win[1] + 0.1, STEP)
    J = [_Unroll(U, z, o, zz, job.info.get("z_top_to_bottom")) for z, o in sheets]
    rm = max(np.nanpercentile(v[0], 99.9) for j in J for v in j.m.W.values()) + 24
    ex = ThreadPoolExecutor(fetch)
    wk = ThreadPoolExecutor(threads)
    tail = {}
    layers = range(int(win[0] + 8) // CH, int(win[1] + 8) // CH + 1)
    for a in layers:
        i = np.flatnonzero((zz >= a * CH - 8) & (zz < a * CH + CH - 8))
        q = np.linspace(a * CH - OV, a * CH + CH, 5)
        ax, ay = axis(U, q)
        box = []
        for s in range(4):
            px, py = s in (1, 2), s in (2, 3)
            f = lambda c, pos, n: (
                int(max(0, c.min() - 24)) // CH if pos else int(max(0, c.min() - rm)) // CH,
                min(-(-n // CH), int((c.max() + rm) if pos else (c.max() + 24)) // CH + 1),
            )
            y, x = f(ay, py, ct.shape[1]), f(ax, px, ct.shape[2])
            box.append((*y, *x))
        reach = (
            lambda b, c: np.hypot(max(0, abs(b * CH + 64 - ay.mean()) - 64), max(0, abs(c * CH + 64 - ax.mean()) - 64))
            < rm + abs(ax - ax.mean()).max() + abs(ay - ay.mean()).max()
        )
        K = [[(b, c) for b in range(y0, y1) for c in range(x0, x1) if reach(b, c)] for y0, y1, x0, x1 in box]
        use = {}
        for ks in K:
            for q in ks:
                use[q] = use.get(q, 0) + 1
        keep, new = {}, {}
        for j in J:
            j.add(i)
        for s, (y0, y1, x0, x1) in enumerate(box):  # one quarter of the slice at a time
            buf = np.zeros((OV + CH, (y1 - y0) * CH, (x1 - x0) * CH), np.uint8)

            def put(q):
                b, c = q
                v = keep.get(q)
                if v is None:
                    v = ct.chunk((a, b, c)) if a * CH < ct.shape[0] else None
                    if v is None:
                        v = 0
                    else:
                        new[q] = v[-OV:].copy()
                    if use[q] > 1:
                        keep[q] = v
                sl = (slice((b - y0) * CH, (b - y0 + 1) * CH), slice((c - x0) * CH, (c - x0 + 1) * CH))
                buf[(slice(OV, None), *sl)] = v
                if q in tail:
                    buf[(slice(0, OV), *sl)] = tail[q]
                elif np.ndim(v):
                    buf[(slice(0, OV), *sl)] = v[0]

            list(ex.map(put, K[s]))
            list(
                wk.map(
                    lambda q: q[0].sector(q[1], s, i, buf, a * CH - OV, y0 * CH, x0 * CH, h),
                    [(j, k) for j in J for k in j.t],
                )
            )
            del buf
        tail = new
        stop = len(zz) if a == layers[-1] else max(J[0].done, i[-1] + 1 - MR)
        if stop > J[0].done:
            list(wk.map(lambda q: q[0].solve(q[1], stop, threshold), [(j, k) for j in J for k in j.t]))
            for j in J:
                j.base = max(j.base, stop - MR)
                j.done = stop
        print(f"   layer {a} of {layers[0]}..{layers[-1]}, {time.time() - t0:.0f} s", flush=True)
    return [j.finish() for j in J]
