"""Sheets from a winding field.

A finished spiral fit gives a smooth winding field F; the exact solve gives whole winding numbers at millions of points. For every winding k
a correction c(height, angle) is found such that the sheet lies at F = k - c. Labelled points vote for the correction that puts their own
winding on them, and against corrections that run another winding through them; semi-global matching keeps c coherent over the sheet. Then the
windings are put in order (they cannot cross) and their radii are read from F.

A set of sheets is a dict: r[winding, height, angle] = radius in fit voxels, kmin = number of the first winding, sense, nt = angles per turn,
dz = height step, z0 = first height, and sup = votes for the chosen place."""

import warnings
from concurrent.futures import ThreadPoolExecutor
import numba as nb
import numpy as np
from scipy.ndimage import gaussian_filter
from .geometry import TW, axis
from .spiral import winding

RES = 8  # corrections in steps of 1/8 winding
SETTINGS = dict(
    range=0,  # largest correction in windings; 0 = the smallest of RANGES that no more than FAR_SHARE of the points exceed
    nt=1080,
    dz=6,
    kern=6.0,
    reach=15.0,
    own=1.0,
    other=0.5,
    side=0.0,
    sat=1.0,
    P1=0.1,
    P2=3.0,
    prior=0.002,
    gap=0.2,
    width=1.5,
)


@nb.njit(nogil=True, cache=True)
def _ordered(v, w, out):
    # row-wise pool-adjacent-violators: the closest non-decreasing sequence, weighted
    for i in range(len(v)):
        n = v.shape[1]
        m = np.empty(n)
        s = np.empty(n)
        c = np.empty(n, np.int64)
        k = -1
        for j in range(n):
            if not np.isfinite(v[i, j]):
                continue
            k += 1
            m[k] = v[i, j]
            s[k] = w[i, j]
            c[k] = j
            while k > 0 and m[k - 1] > m[k]:
                m[k - 1] = (m[k - 1] * s[k - 1] + m[k] * s[k]) / (s[k - 1] + s[k])
                s[k - 1] += s[k]
                c[k - 1] = c[k]
                k -= 1
        j = 0
        for q in range(k + 1):
            while j <= c[q]:
                out[i, j] = m[q]
                j += 1
        while j < n:
            out[i, j] = np.nan
            j += 1


@nb.njit(nogil=True, cache=True, parallel=True)
def _field_at(V, r0, dr, z0, dz, sense, r, z, th):
    # winding of the fit at points (radius, height, angle) from the volume, trilinear, across the seam
    n0, n1, n2 = V.shape
    o = np.empty(len(r), np.float32)
    dt = 2 * np.pi / n2
    for i in nb.prange(len(r)):
        a = min(max((r[i] - r0) / dr, 0.0), n0 - 1.001)
        b = min(max((z[i] - z0) / dz, 0.0), n1 - 1.001)
        c = (th[i] + np.pi) / dt - 0.5
        ia, ib, ic = int(a), int(b), int(np.floor(c))
        fa, fb, fc = a - ia, b - ib, c - ic
        s = 0.0
        for q in range(2):
            j = ic + q
            add = 0.0
            if j < 0:
                j += n2
                add = sense
            elif j >= n2:
                j -= n2
                add = -sense
            w = fc if q else 1 - fc
            s += w * (
                add
                + (V[ia, ib, j] * (1 - fb) + V[ia, ib + 1, j] * fb) * (1 - fa)
                + (V[ia + 1, ib, j] * (1 - fb) + V[ia + 1, ib + 1, j] * fb) * fa
            )
        o[i] = s
    return o


@nb.njit(nogil=True, cache=True)
def _votes(k, lo, hi, z, th, rad, kk, d, w, nz, nt, M, z0, dz, own, other, side, kern, reach, width, res, rng):
    # score of every correction for winding k: (height, angle with M columns on each side, correction)
    nl = 2 * rng * res + 1
    S = np.zeros((nz, nt + 2 * M, nl), np.float32)
    dt = 2 * np.pi / nt
    for i in range(lo, hi):
        m = k - kk[i]
        if m < -2 or m > 2:
            continue
        p = own if m == 0 else side if abs(m) == 1 else side * 0.4
        arc = max(rad[i] * dt, 0.5)
        nj = min(int(reach / arc) + 1, 12)
        u = (th[i] + np.pi) / dt - 0.5 + M
        v = (z[i] - z0) / dz
        j0 = int(round(u))
        i0 = int(round(v))
        ni = int(reach / dz) + 1
        c1 = (d[i] + rng) * res
        c2 = (d[i] + m + rng) * res
        for a in range(max(0, i0 - ni), min(nz, i0 + ni + 1)):
            for b in range(max(0, j0 - nj), min(nt + 2 * M, j0 + nj + 1)):
                l2 = ((a - v) * dz) ** 2 + ((b - u) * arc) ** 2
                if l2 > reach * reach:
                    continue
                g = w[i] * np.exp(-np.sqrt(l2) / kern)
                for l in range(max(0, int(np.ceil(c1 - width))), min(nl - 1, int(np.floor(c1 + width))) + 1):
                    S[a, b, l] += g * p * (1 - abs(l - c1) / width)
                if m != 0 and other > 0:
                    for l in range(max(0, int(np.ceil(c2 - width))), min(nl - 1, int(np.floor(c2 + width))) + 1):
                        S[a, b, l] -= g * other * (1 - abs(l - c2) / width)
    return S


@nb.njit(nogil=True, cache=True)
def _match(C, P1, P2):
    # semi-global matching over 8 directions; penalty P1 per step of the correction, at most P2
    H, W, L = C.shape
    S = np.zeros((H, W, L), np.float32)
    cur = np.empty((W, L), np.float32)
    prev = np.empty((W, L), np.float32)
    t = np.empty(L, np.float32)
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)):
        for yy in range(H):
            y = yy if dy >= 0 else H - 1 - yy
            for xx in range(W):
                x = xx if dx >= 0 else W - 1 - xx
                py, px = y - dy, x - dx
                if py < 0 or py >= H or px < 0 or px >= W:
                    for l in range(L):
                        cur[x, l] = C[y, x, l]
                else:
                    q = cur[px] if dy == 0 else prev[px]
                    mn = q[0]
                    for l in range(1, L):
                        mn = min(mn, q[l])
                    t[0] = q[0]
                    for l in range(1, L):
                        t[l] = min(q[l], t[l - 1] + P1)
                    for l in range(L - 2, -1, -1):
                        t[l] = min(t[l], t[l + 1] + P1)
                    for l in range(L):
                        cur[x, l] = C[y, x, l] + min(t[l], mn + P2) - mn
                for l in range(L):
                    S[y, x, l] += cur[x, l]
            prev[:] = cur
    return S


@nb.njit(nogil=True, cache=True)
def _pick(S, V, res, rng):
    # best correction with a parabola, and the votes there
    H, W, L = S.shape
    o = np.empty((H, W), np.float32)
    v = np.empty((H, W), np.float32)
    for i in range(H):
        for j in range(W):
            m = 0
            for l in range(1, L):
                if S[i, j, l] < S[i, j, m]:
                    m = l
            f = 0.0
            if 0 < m < L - 1:
                a, b, c = S[i, j, m - 1], S[i, j, m], S[i, j, m + 1]
                e = a - 2 * b + c
                f = 0.5 * (a - c) / e if e > 1e-9 else 0.0
            o[i, j] = (m + min(max(f, -0.5), 0.5)) / res - rng
            v[i, j] = V[i, j, m]
    return o, v


RANGES, FAR_SHARE = (2, 6, 12, 24), 0.10


def largest_correction(d):
    """2 windings are enough for a fit that is mostly right; a fit with too few windings is further off than that"""
    far = [float(np.mean(np.abs(d) > r)) for r in RANGES]
    return next((r for r, f in zip(RANGES, far) if f <= FAR_SHARE), RANGES[-1]), far[0]


def edge_windings(th, z, rad, w):
    """winding number at the outer edge of the scroll: the outermost 5 % of the points in each of 24 x 8 cells (angle, height), median of all"""
    a = np.minimum((th + np.pi) / TW * 24, 23).astype(int)
    b = np.minimum((z - z.min()) / (np.ptp(z) + 1e-6) * 8, 7).astype(int)
    q = a * 8 + b
    o = np.lexsort((rad, q))
    e = np.cumsum(np.bincount(q, minlength=192))
    n = np.diff(e, prepend=0)
    return float(np.median([np.median(w[o[j - max(m // 20, 1) : j]]) for j, m in zip(e, n) if m]))


def corrected(job, U, points, vol, threads=5, **settings):
    """the sheets of the fit, corrected by the solved winding numbers. points: from Problem.points, vol: from spiral.volume"""
    p = {**SETTINGS, **settings}
    V = vol["V"]
    r0, dr, vz0, vdz = (float(vol[k]) for k in ("r0", "dr", "z0", "dz"))
    s = job.sense
    win = job.z
    X, th, k, conf, kind = points
    g = (X[:, 2] > win[0] - 20) & (X[:, 2] < win[1] + 20)
    X, th, k, conf, kind = X[g], th[g], k[g], conf[g], kind[g]
    ax, ay = axis(U, X[:, 2])
    rad = np.hypot(X[:, 0] - ax, X[:, 1] - ay)
    F = _field_at(V, r0, dr, vz0, vdz, float(s), rad, X[:, 2], th)
    phase = float(np.angle(np.exp(2j * np.pi * F[kind == 0]).mean()) / TW)
    d = (k - (F - phase)).astype(np.float32)
    z, th, k, w = (
        X[:, 2].astype(np.float32),
        th.astype(np.float32),
        k.astype(np.int32),
        (conf * np.where(kind == 1, 0.6, 1.0)).astype(np.float32),
    )
    lowest = lambda phase: max(0, int(np.floor(float(V[0].min()) - phase)) - 1)
    kmin, kmax = lowest(phase), int(np.percentile(k, 99.99)) + 4
    rmax = min(job.rmax - 5, np.percentile(rad, 99.99) + 60)
    rad = rad.astype(np.float32)
    print(
        f"   {len(k)} labelled points, windings {kmin}..{kmax}, solved minus fitted winding p5 50 95 {np.percentile(d, [5, 50, 95]).round(2)}",
        flush=True,
    )
    a, b = edge_windings(th, z, rad, k - d), edge_windings(th, z, rad, k)
    print(f"   windings at the outer edge: the fit has {a:.0f}, the solve finds {b:.0f}", flush=True)
    rng, far = largest_correction(d)
    if np.mean(np.abs(d) > 12) > FAR_SHARE:
        # very far off: number the fit anew so that the corrections lie evenly on both sides of 0 (where a fit starts counting has no meaning)
        move = int(np.round(np.percentile(d, [5, 95]).mean()))
        phase, d = phase - move, d - np.float32(move)
        rng, kmin = largest_correction(d)[0], min(kmin, lowest(phase))
        print(f"   the fit is numbered anew by {move:+d} to bring the corrections into range", flush=True)
    rng = int(p["range"]) or rng
    print(f"   {far:.1%} of the points want a correction of more than 2 windings: corrections up to {rng}", flush=True)
    nt, dz = int(p["nt"]), int(p["dz"])
    M = 40
    dt = TW / nt
    zz = np.arange(win[0], win[1] + 1, dz).astype(float)
    nz = len(zz)
    a, b = th < -np.pi + M * dt, th > np.pi - M * dt  # copies of the points across the seam
    cat = lambda x, u, v: np.concatenate([x, x[a] + u, x[b] + v])
    z, th, rad, k, d, w = (
        cat(z, 0, 0),
        cat(th, np.float32(TW), np.float32(-TW)),
        cat(rad, 0, 0),
        cat(k, -s, s),
        cat(d, 0, 0),
        cat(w, 0, 0),
    )
    o = np.argsort(k, kind="stable")
    z, th, rad, k, d, w = (x[o] for x in (z, th, rad, k, d, w))
    K = np.arange(kmin, kmax + 1)
    e = np.searchsorted(k, np.arange(kmin - 2, kmax + 5))
    C = np.zeros((len(K), nz, nt), np.float32)
    B = np.zeros((len(K), nz, nt), np.float32)
    prior = (p["prior"] * np.abs(np.arange(2 * rng * RES + 1) - rng * RES)).astype(np.float32)

    def one(i):
        S = _votes(
            int(K[i]),
            e[i],
            e[i + 5],
            z,
            th,
            rad,
            k,
            d,
            w,
            nz,
            nt,
            M,
            float(win[0]),
            float(dz),
            p["own"],
            p["other"],
            p["side"],
            p["kern"],
            p["reach"],
            p["width"],
            RES,
            rng,
        )
        q = prior - np.clip(S / p["sat"], -1, 1)
        c, v = _pick(_match(q, p["P1"], p["P2"]), S, RES, rng)
        C[i], B[i] = c[:, M:-M], v[:, M:-M]

    with ThreadPoolExecutor(threads) as ex:
        list(ex.map(one, range(len(K))))
    R = np.full((len(K), nz, nt), np.nan, np.float32)
    vt = V.shape[2]
    tt = -np.pi + (np.arange(nt) + 0.5) * dt
    q = (tt + np.pi) / (TW / vt) - 0.5
    vj = np.floor(q).astype(int)
    vb = (q - vj).astype(np.float32)
    rr = r0 + np.arange(len(V)) * dr
    rr = rr[rr < rmax]

    def row(iz):
        u = (zz[iz] - vz0) / vdz
        i = int(np.clip(np.floor(u), 0, V.shape[1] - 2))
        f = np.float32(u - i)
        P = V[: len(rr), i] * (1 - f) + V[: len(rr), i + 1] * f
        E = np.concatenate([P[:, -1:] + s, P, P[:, :1] - s], 1)
        F = (E[:, vj + 1] * (1 - vb) + E[:, vj + 2] * vb - phase).T
        y = (K[:, None] * (1 - p["gap"]) - C[:, iz]).T.astype(float)
        x = np.empty_like(y)
        _ordered(y, np.clip(B[:, iz], 0, 3).T.astype(float) + 0.02, x)
        x += p["gap"] * K
        for j in range(nt):
            g = np.maximum.accumulate(F[j]) + np.arange(len(rr)) * 1e-6
            v = np.interp(x[j], g, rr)
            v[(x[j] < g[0]) | (x[j] > g[-1])] = np.nan
            R[:, iz, j] = v

    with ThreadPoolExecutor(threads) as ex:
        list(ex.map(row, range(nz)))
    return dict(r=R, sup=np.clip(B, 0, 25).astype(np.float16), kmin=kmin, sense=s, nt=nt, dz=dz, z0=win[0])


def of_fit(job, U, X, vol, nt=1080, dz=6, dr=3.0, kmax=None, threads=5):
    """the sheets of the fit as it is, for comparison: whole windings where the crossings X of the winding model put them on average"""
    V = vol["V"]
    r0, vdr, vz0, vdz = (float(vol[k]) for k in ("r0", "dr", "z0", "dz"))
    s = job.sense
    win = job.z
    zz = np.arange(win[0], win[1] + 1, dz).astype(float)
    X = X.astype(np.float32)
    X = X[np.random.default_rng(0).choice(len(X), min(len(X), 400000), replace=False)]
    w = winding(job, X)
    phase = np.angle(np.exp(2j * np.pi * w).mean()) / TW
    if kmax is None:  # the fit goes on outside the scroll: stop a little beyond the last sheet the winding model sees
        kmax = int(np.percentile(w - phase, 99.99)) + 4
    rr = np.arange(10.0, job.rmax - 5, dr)
    h = np.clip((rr - r0) / vdr, 0, len(V) - 1.001)
    hm = h.astype(int)
    hf = (h - hm)[:, None].astype(np.float32)
    vt = V.shape[2]
    tt = -np.pi + (np.arange(nt) + 0.5) * TW / nt
    q = (tt + np.pi) / (TW / vt) - 0.5
    vj = np.floor(q).astype(int)
    vb = (q - vj).astype(np.float32)

    def field(iz):
        u = (zz[iz] - vz0) / vdz
        i = int(np.clip(np.floor(u), 0, V.shape[1] - 2))
        a = np.float32(u - i)
        P = V[:, i] * (1 - a) + V[:, i + 1] * a
        E = np.concatenate([P[:, -1:] + s, P, P[:, :1] - s], 1)
        W = E[:, vj + 1] * (1 - vb) + E[:, vj + 2] * vb
        return W[hm] * (1 - hf) + W[hm + 1] * hf

    lo, hi = zip(
        *((float(F[0].min()), float(F[-1].max())) for F in (field(i) for i in range(0, len(zz), max(1, len(zz) // 6))))
    )
    k0, k1 = max(0, int(np.floor(min(lo) - phase)) - 2), int(np.ceil(max(hi) - phase)) + 2
    k1 = min(k1, kmax)
    R = np.full((k1 - k0 + 1, len(zz), nt), np.nan, np.float32)

    def row(iz):
        o = field(iz).T.astype(float) - phase
        for j in range(nt):
            y = np.maximum.accumulate(o[j]) + np.arange(len(rr)) * 1e-7
            kk = np.arange(max(int(np.ceil(y[0])), k0), min(int(np.floor(y[-1])), k1) + 1)
            if len(kk):
                R[kk - k0, iz, j] = np.interp(kk, y, rr)

    with ThreadPoolExecutor(threads) as ex:
        list(ex.map(row, range(len(zz))))
    return dict(r=R, kmin=k0, sense=s, nt=nt, dz=dz, z0=win[0])


# ---------------------------------------------------------------- reading and smoothing
def load(f, whole=True):
    """a sheet file as a dict; whole=False leaves the radii of snapped sheets packed (see radii), which needs half the memory"""
    z = dict(np.load(f))
    if whole and "r16" in z:
        z["r"] = radii(z)
        del z["r16"]
    return z


def radii(z, a=0, b=None):
    """radii of the windings with index a..b-1, nan = missing; snapped sheets are stored as radius x 16 in uint16, 0 = missing"""
    if "r" in z:
        return z["r"][a:b]
    q = z["r16"][a:b]
    return np.where(q > 0, q.astype(np.float32) / 16, np.nan).astype(np.float32)


def seam(r, sense, p=1):
    """p columns on each side of the seam: wrap k at +pi goes on as wrap k + sense at -pi"""
    e = np.concatenate([np.roll(r[:, :, -p:], sense, 0), r, np.roll(r[:, :, :p], -sense, 0)], 2)
    L, R = e[:, :, :p], e[:, :, -p:]
    if sense > 0:
        L[:1] = np.nan
        R[-1:] = np.nan
    else:
        L[-1:] = np.nan
        R[:1] = np.nan
    return e


def smooth(r, sense, s):
    """Gaussian over height and angle, s in nodes, missing nodes left out"""
    if not s:
        return r
    p = int(4 * s) + 2
    e = seam(r, sense, p)
    g = np.isfinite(e)
    a = gaussian_filter(np.where(g, e, 0.0), (0, s, s), mode="nearest")
    b = gaussian_filter(g.astype(np.float32), (0, s, s), mode="nearest")
    return np.where(g & (b > 0.3), a / np.maximum(b, 1e-6), np.nan)[:, :, p:-p]


class Flat:
    """Sheets as flattened images: one column per voxel of length along the winding."""

    def __init__(s, U, z, sm=1.0, ks=None):
        s.U = U
        s.sense, s.kmin, s.nt, s.dz, s.z0 = (int(z[k]) for k in ("sense", "kmin", "nt", "dz", "z0"))
        r = smooth(z["r"], s.sense, sm)
        e = seam(r, s.sense)
        s.th = -np.pi + (np.arange(-1, s.nt + 1) + 0.5) * TW / s.nt
        s.W = {}
        for i in range(len(r)):
            k = s.kmin + i
            if ks and not ks[0] <= k <= ks[1]:
                continue
            a = e[i]
            g = np.isfinite(a)
            if g.mean() < 0.02:
                continue
            med = (
                np.nanmedian(a, 0)
                if g.any(0).all()
                else np.where(g.any(0), np.nanmedian(np.where(g.any(0), a, 0.0), 0), np.nan)
            )
            if np.isnan(med).any():
                x = np.arange(len(med))
                q = np.isfinite(med)
                med = np.interp(x, x[q], med[q])
            with warnings.catch_warnings():  # columns without a sheet are filled below
                warnings.simplefilter("ignore", RuntimeWarning)
                ds = np.nanmedian(np.sqrt(np.diff(a, axis=1) ** 2 + ((a[:, 1:] + a[:, :-1]) / 2 * TW / s.nt) ** 2), 0)
            d0 = np.sqrt(np.diff(med) ** 2 + ((med[1:] + med[:-1]) / 2 * TW / s.nt) ** 2)
            ds = np.where(np.isfinite(ds), ds, d0)
            S = np.r_[0, np.cumsum(ds)]
            a0, a1 = np.interp(-np.pi, s.th, S), np.interp(np.pi, s.th, S)
            w = max(1, int(round(a1 - a0)))
            s.W[k] = (a.astype(np.float32), np.interp(a0 + (np.arange(w) + 0.5) * (a1 - a0) / w, S, s.th))

    def points(s, k, zz, th=None):
        """positions and unit normals of winding k at heights zz and the given scroll angles (default: one per voxel of length)"""
        a, t0 = s.W[k]
        th = t0 if th is None else th
        u = np.clip((zz - s.z0) / s.dz, 0, a.shape[0] - 1.001)
        i = u.astype(int)
        f = (u - i)[:, None]
        t = (th - s.th[0]) / (TW / s.nt)
        j = np.clip(np.floor(t).astype(int), 0, a.shape[1] - 2)
        g = (t - j)[None]
        R = (a[i][:, j] * (1 - g) + a[i][:, j + 1] * g) * (1 - f) + (
            a[i + 1][:, j] * (1 - g) + a[i + 1][:, j + 1] * g
        ) * f
        ax, ay = axis(s.U, zz)
        P = np.stack(
            [ax[:, None] + R * np.cos(th), ay[:, None] + R * np.sin(th), np.broadcast_to(zz[:, None], R.shape)], -1
        )
        du, dv = np.gradient(P, axis=0), np.gradient(P, axis=1) if P.shape[1] > 1 else np.zeros_like(P)
        n = np.cross(du, dv)
        l = np.linalg.norm(n, axis=-1, keepdims=True)
        return P.astype(np.float32), (n / np.where(l > 1e-6, l, 1.0)).astype(np.float32)


def self_test():
    """a fit that is right inside and has five windings too few outside: the solved points must bring every sheet back to its place"""
    from types import SimpleNamespace

    pitch, n, sense = 28.0, 45, 1
    job = SimpleNamespace(sense=sense, z=(0, 60), rmax=pitch * n + 100)
    U = np.array([[0.0, 6000.0, 6000.0], [400.0, 6000.0, 6000.0]])
    fitted = lambda u: np.where(u < 20, u, 20 + 0.8 * (u - 20))  # u = radius in windings
    rr, t = np.arange(8.0, job.rmax, 3.0), -np.pi + (np.arange(720) + 0.5) * TW / 720
    V = np.repeat((fitted(rr / pitch)[:, None] - sense * t / TW)[:, None], 6, 1).astype(np.float32)
    vol = dict(V=V, r0=rr[0], dr=3.0, z0=0.0, dz=12.0)
    P = []
    for k in range(1, n):
        a = np.linspace(-np.pi, np.pi, int(TW * pitch * k / 10) + 1)[:-1]
        for h in range(0, 61, 12):
            P.append(np.stack([pitch * (k + sense * a / TW), a, np.full(len(a), h), np.full(len(a), k)], 1))
    r, a, h, k = np.concatenate(P).T
    pts = [np.stack([1500 + r * np.cos(a), 1500 + r * np.sin(a), h], 1), a, k, np.ones(len(k)), np.zeros(len(k), int)]
    for start in (0, -17, 17):  # a fit may also start counting at any number
        m = corrected(job, U, pts, {**vol, "V": V + start})
        ta = -np.pi + (np.arange(m["nt"]) + 0.5) * TW / m["nt"]
        want = pitch * (np.arange(len(m["r"])) + m["kmin"])[:, None, None] + pitch * sense * ta / TW
        e = np.abs(m["r"] - want)[2 - m["kmin"] : n - 1 - m["kmin"]]
        assert (
            np.nanmax(e) < 0.15 * pitch and np.isfinite(e).all()
        ), f"sheets are up to {np.nanmax(e) / pitch:.2f} windings off"
    print("sheet self-test: a fit with too few windings is brought back to the right sheets")
