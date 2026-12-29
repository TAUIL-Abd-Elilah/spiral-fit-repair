"""Turns the inputs into links between pieces of evidence.

Unknowns (one whole winding number each): short pieces of winding-model rays (4 crossings), 1 mm pieces of surface tracks, 2 mm pieces of
fibre traces. Links:
  chain   consecutive pieces of one ray; the cost of "one sheet missed" and "one sheet counted twice" depends on the gap between the sheets
  pairs   two rays whose crossings lie on the same sheets nearby
  hits    a surface track or a fibre trace that runs through a crossing of a ray
  hops    consecutive pieces of one track or trace; weaker where it runs at an angle to the sheet
  meets   surface tracks of different cuts that touch, or continue each other on the next cut"""

import dbm
import pickle
import time
import warnings
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.spatial import cKDTree
from .geometry import TW, Curves, angle, hits, ray_turns

RA, RB, DZ = (
    4.0,
    3.5,
    16,
)  # voxels: distance of two meeting tracks, of a track to its continuation on the next cut, spacing of the cuts


# ---------------------------------------------------------------- rays
def cut_rays(off, t, l, maxlen, gcut):
    """piece number of every crossing: a ray is cut after `maxlen` crossings, at level jumps and at gaps below `gcut`"""
    n = np.diff(off)
    r = np.repeat(np.arange(len(n)), n)
    first = np.zeros(len(t), bool)
    first[off[:-1]] = True
    brk = first.copy()
    brk[1:] |= ((t[1:] - t[:-1] < gcut) | (l[1:] - l[:-1] != 1)) & ~first[1:]
    s = np.flatnonzero(brk)
    run = np.arange(len(t)) - np.repeat(s, np.diff(np.r_[s, len(t)]))
    return np.cumsum(brk | (run % maxlen == 0)) - 1


def ray_pairs(X, normal, ray, piece, th, m, sense, R=64.0, chunk=50000, tol=(2.5, 0.05)):
    """votes of crossings of two rays that lie on one sheet: for every pair of ray pieces the most frequent winding difference and how clear it is"""
    n = normal[ray]
    tree = cKDTree(X)
    P = int(piece[-1]) + 1
    key, val, lat, off = [], [], [], []
    t = time.time()
    for c in range(0, len(X), chunk):
        i = np.arange(c, min(c + chunk, len(X)))
        L = tree.query_ball_point(X[i], R, workers=5, return_sorted=False)
        q = np.fromiter((len(x) for x in L), int, len(L))
        a = np.repeat(i, q)
        b = np.concatenate([np.array(x, np.int64) for x in L])
        k = b > a
        k &= ray[a] != ray[b]
        a, b = a[k], b[k]
        e = X[b] - X[a]
        nn = n[a] + n[b]
        ln = np.linalg.norm(nn, axis=1)
        ok = ln > 1.9
        a, b, e, nn = a[ok], b[ok], e[ok], nn[ok] / ln[ok, None]
        nd = (e * nn).sum(1)
        la = np.sqrt(np.maximum((e * e).sum(1) - nd * nd, 0))
        ok = np.abs(nd) < tol[0] + tol[1] * la
        a, b, la, nd = a[ok], b[ok], la[ok], nd[ok]
        v = m[b] - m[a] + sense * np.round((th[b] - th[a]) / TW)
        pa, pb = piece[a], piece[b]
        sw = pa > pb
        pa, pb = np.where(sw, pb, pa), np.where(sw, pa, pb)
        key.append(pa * P + pb)
        val.append(np.where(sw, -v, v).astype(np.int16))
        lat.append(la.astype(np.float32))
        off.append(np.abs(nd).astype(np.float32))
    key, val, lat, off = map(np.concatenate, (key, val, lat, off))
    print(f"   {len(key)} votes, {time.time() - t:.0f} s", flush=True)
    o = np.lexsort((val, key))
    key, val, lat, off = key[o], val[o], lat[o], off[o]
    g = np.r_[True, (np.diff(key) != 0) | (np.diff(val) != 0)]
    h = np.flatnonzero(g)
    cnt = np.diff(np.r_[h, len(key)])
    ml = np.minimum.reduceat(lat, h)
    mo = np.add.reduceat(off, h) / cnt
    K, V = key[h], val[h].astype(int)
    del key, val, lat, off
    f = np.r_[True, np.diff(K) != 0]
    h = np.flatnonzero(f)
    gi = np.cumsum(f) - 1
    tot = np.add.reduceat(cnt, h)
    o = np.lexsort((ml, -cnt, K))
    best = o[np.r_[True, np.diff(K[o]) != 0]]
    bc, bv = cnt[best], V[best]
    rest = cnt.copy()
    rest[best] = 0
    return dict(
        a=(K[best] // P).astype(np.int32),
        b=(K[best] % P).astype(np.int32),
        v=bv.astype(np.int16),
        best=bc.astype(np.int16),
        second=np.maximum.reduceat(rest, h).astype(np.int16),
        near=np.add.reduceat(np.where(np.abs(V - bv[gi]) == 1, cnt, 0), h).astype(np.int16),
        tot=tot.astype(np.int16),
        ml=ml[best],
        mo=mo[best],
    )


def sheet_distance(X, t, l, ray, smooth, k=24, R=60.0, cell=40.0):
    """Local distance of the sheets, from the rays alone, as a function of the position: gap per winding between the crossings before and
    after a crossing on its ray, median over the crossings around it, then a smooth map (mean of the logarithm, Gaussian of `smooth` voxels).
    """
    i = np.arange(len(t))
    a, b = np.maximum(i - 1, 0), np.minimum(i + 1, len(t) - 1)
    a, b = np.where(ray[a] == ray, a, i), np.where(ray[b] == ray, b, i)
    n = np.abs(l[b] - l[a])
    g = np.r_[np.where(n > 0, (t[b] - t[a]) / np.maximum(n, 1), np.nan), np.nan]
    d, q = cKDTree(X).query(X, k=k, distance_upper_bound=R, workers=5)
    q = np.where(np.isfinite(d), q, len(t))
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")  # crossings without a neighbour
        m = np.concatenate([np.nanmedian(g[q[c : c + 500000]], 1) for c in range(0, len(q), 500000)])
    m = np.log(np.where(np.isfinite(m), m, np.nanmedian(m)))
    o = X.min(0) - 2 * cell
    shape = tuple(((X.max(0) - o) / cell).astype(int) + 3)
    f = np.ravel_multi_index(((X - o) / cell).astype(int).T, shape)
    A, N = (
        gaussian_filter(np.bincount(f, w, int(np.prod(shape))).reshape(shape), smooth / cell)
        for w in (m, np.ones(len(m)))
    )
    M = A / np.maximum(N, 1e-9)
    return lambda P: np.exp(map_coordinates(M, ((P - o) / cell - 0.5).T, order=1, mode="nearest"))


def pair_features(z):
    """what the trust in a ray pair is computed from (logistic model, coefficients in weights.json)"""
    b, s, n, t, ml, mo = (z[k].astype(float) for k in ("best", "second", "near", "tot", "ml", "mo"))
    return np.stack(
        [
            np.ones(len(b)),
            np.log(b),
            np.log1p(s),
            np.log1p(np.maximum(b - 1.5 * s, 0)),
            b / t,
            ml / 32,
            mo / 2.5,
            (b == 1) * 1.0,
            np.log1p(n),
        ],
        1,
    )


# ---------------------------------------------------------------- surface tracks
def packed_tracks(folder, lmin):
    """the same from villa's packed form (convert_track_store.py: a folder *.vctracks of plain arrays, points z y x)"""
    a = lambda name, kind: np.fromfile(folder / name, kind)
    offset, use = a("offsets.i64", "<i8"), a("arclengths.f64", "<f8") >= lmin
    n = np.diff(offset)
    P = np.memmap(folder / "coordinates.i32", "<i4", "r").reshape(-1, 3)[np.repeat(use, n)]
    return (
        np.ascontiguousarray(P[:, ::-1], np.float32),
        np.repeat(np.arange(use.sum(), dtype=np.int32), n[use]),
        a("family_codes.i8", "<i1")[use] == 0,
    )


def has_tracks(path):
    """is there anything read_tracks can open: villa's packed folder, or a dbm file in any of the forms Python knows (some are two or three files with other endings)"""
    return Path(path).is_dir() or Path(str(path) + ".vctracks").is_dir() or dbm.whichdb(str(path)) is not None


def read_tracks(path, lmin=120.0):
    """villa's extract_surface_tracks.py output: points x y z (fit voxels), track number, and for every track whether it lies in a horizontal cut"""
    packed = Path(path) if Path(path).is_dir() else Path(str(path) + ".vctracks")
    if packed == Path(path) or (packed.is_dir() and dbm.whichdb(str(path)) is None):
        return packed_tracks(packed, lmin)
    P, I, F, n = [], [], [], 0
    with dbm.open(str(path), "r") as d:
        for k in d.keys():
            for x in pickle.loads(d[k]):
                x = np.asarray(x, np.float32)
                if len(x) * 4 < lmin * 0.7 or np.linalg.norm(np.diff(x, axis=0), axis=1).sum() < lmin:
                    continue
                P.append(x[:, ::-1])
                I.append(np.full(len(x), n, np.int32))
                F.append(k[0:1] == b"h")
                n += 1
    return np.concatenate(P), np.concatenate(I), np.array(F)


def track_links(U, X, normal, ray, th, m, sense, tracks, lmin=120.0, band=None):
    """Surface tracks as links with the rays and with each other. band = first and last slice: only the tracks whose middle lies there."""
    t = time.time()
    say = lambda *a: print("  ", *a, f"{time.time() - t:.0f} s", flush=True)
    nrm = normal[ray]
    P, I, F = read_tracks(tracks, lmin)
    if band:
        z = np.bincount(I, P[:, 2]) / np.bincount(I)
        k = (z >= band[0]) & (z < band[1])
        P, I, F = P[k[I]], (np.cumsum(k) - 1)[I[k[I]]].astype(np.int32), F[k]
    C = Curves(U, P, I, 104.0)
    # the track points name their grid cell by its corner: a constant shift per kind of cut, measured against the crossings and taken out
    g = np.random.default_rng(0)
    q = np.sort(g.choice(len(X), min(60000, len(X)), replace=False))
    x, j, la, nd, v = hits(C, X[q], nrm[q], th[q], m[q], sense, lat=5.0, tol=7.0)
    for f in (True, False):
        k = F[I[j]] == f
        a, b, s_ = nrm[q][x][k], nd[k], np.zeros(3)
        for _ in range(20):
            e = b - a @ s_
            w = np.abs(e) < 4.5
            s_ = s_ + np.linalg.lstsq(a[w].T @ a[w] + np.eye(3) * 5, a[w].T @ e[w], rcond=None)[0]
        P[F[I] == f] -= s_.astype(np.float32)
        say("shift of", "horizontal" if f else "vertical", "cuts (x y z voxels)", s_.round(2))
    C = Curves(U, P, I, 104.0)
    say(f"{len(C.L)} tracks, {C.L.sum() * 9.6e-6:.0f} m, {C.base[-1]} pieces")
    x, j, la, nd, v = hits(C, X, nrm, th, m, sense)
    say(f"{len(x)} hits with rays")
    hit = dict(x=x.astype(np.int32), pt=C.piece(j).astype(np.int32), nd=nd, v=v, base=C.base, L=C.L)
    del x, j, la, nd, v
    fam = F[I]
    pc = C.piece(np.arange(len(P)))
    A, B, V, D, K = [], [], [], [], []

    def add(i, j, d, k):
        tha = angle(U, P[i].astype(float) * 4)
        ta, tb = np.round((C.A[i] - tha) / TW), np.round((C.A[j] - tha) / TW)
        A.append(pc[i])
        B.append(pc[j])
        V.append((sense * (tb - ta)).astype(int))
        D.append(d)
        K.append(np.full(len(i), k))

    # kind 0: a track in a vertical cut meets one in a horizontal cut
    h, vv = np.flatnonzero(fam), np.flatnonzero(~fam)
    tr = cKDTree(P[h])
    d, q = tr.query(P[vv], k=3, distance_upper_bound=RA, workers=5)
    for c in range(3):
        ok = np.isfinite(d[:, c])
        add(vv[ok], h[q[ok, c]], d[ok, c], 0)
    del tr
    # kind 1: tracks of neighbouring horizontal cuts, after moving along the local slope of the sheet
    zz = np.round(P[h, 2]).astype(int)
    s0 = h[::3]
    dn, jn = cKDTree(X).query(P[s0], k=1, distance_upper_bound=60.0, workers=5)
    ok = np.isfinite(dn)
    s0, n = s0[ok], nrm[jn[ok]]
    hh = np.maximum((n[:, :2] ** 2).sum(1), 0.1)
    sh = -(n[:, 2] * DZ / hh)[:, None] * n[:, :2]
    ok = np.hypot(*sh.T) < 14
    s0, sh = s0[ok], sh[ok]
    zs = np.unique(zz)
    z0 = np.round(P[s0, 2]).astype(int)
    by = {}
    o = np.argsort(zz, kind="stable")
    e = np.flatnonzero(np.diff(zz[o])) + 1
    for a_, b_ in zip(np.r_[0, e], np.r_[e, len(o)]):
        by[zz[o[a_]]] = h[o[a_:b_]]
    for zc in zs:
        up = [w for w in (DZ - 1, DZ, DZ + 1) if zc + w in by]
        s = np.flatnonzero(z0 == zc)
        if not up or not len(s):
            continue
        tg = by[zc + up[0]]
        d, q = cKDTree(P[tg, :2]).query(P[s0[s], :2] + sh[s], k=1, distance_upper_bound=RB)
        ok = np.isfinite(d)
        add(s0[s][ok], tg[q[ok]], d[ok], 1)
    A, B, V, D, K = map(np.concatenate, (A, B, V, D, K))
    sw = A > B
    A, B, V = np.where(sw, B, A), np.where(sw, A, B), np.where(sw, -V, V)
    u, inv = np.unique(np.stack([A, B, V, K], 1), axis=0, return_inverse=True)
    n = np.bincount(inv.reshape(-1))
    say(f"{len(u)} links between tracks")
    return hit, dict(
        a=u[:, 0].astype(np.int32),
        b=u[:, 1].astype(np.int32),
        v=u[:, 2].astype(np.int16),
        kind=u[:, 3].astype(np.int8),
        n=n.astype(np.int32),
        P=P.astype(np.float32),
        I=I.astype(np.int32),
        pc=pc.astype(np.int32),
    )


def track_slope(X, normal, ray, T, pieces, hop):
    """mean angle (sine) between a track piece and the sheet: a track that runs steeply is about to jump to the next sheet"""
    P, I, pc = T["P"], T["I"], T["pc"].astype(int)
    n = len(P)
    nrm = normal[ray]
    d, j = cKDTree(X).query(P[::2], k=4, workers=4, distance_upper_bound=50.0)
    ok = np.isfinite(d)
    w = np.where(ok, 1 / (d + 4), 0)
    q = np.where(ok, j, 0)
    m = (nrm[q] * w[..., None]).sum(1)
    m /= np.maximum(np.linalg.norm(m, axis=1, keepdims=True), 1e-9)
    m = np.repeat(m, 2, 0)[:n]
    far = np.repeat(d[:, 0], 2)[:n]
    a, b = np.maximum(np.arange(n) - 3, 0), np.minimum(np.arange(n) + 3, n - 1)
    a = np.where(I[a] == I, a, np.arange(n))
    b = np.where(I[b] == I, b, np.arange(n))
    v = P[b] - P[a]
    v = v / np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-6)
    s = np.abs((v * m).sum(1))
    s = np.where(np.isfinite(far) & (far < 50), s, 0.15)
    mean = np.bincount(pc, s, pieces) / np.maximum(np.bincount(pc, minlength=pieces), 1)
    return mean.astype(np.float32), ((mean[hop] + mean[hop + 1]) / 2).astype(np.float32)


# ---------------------------------------------------------------- fibre traces
def join_ways(z, fam, minlen=4.0):
    """the two ways from one seed (fibres.py) become one line: points every 1 voxel, trace number, support"""
    P, n, sup, ev = z[f"{fam}_path"], z[f"{fam}_n"], z[f"{fam}_sup"], int(z["every"])
    per = int(z["per_layer"][0 if fam == "H" else 1])
    O, S, I = [], [], []
    o = 0
    k = 0
    while o < len(P):
        for i in range(o, min(o + per, len(P))):
            j = i + per
            if j >= len(P):
                break
            A, B = P[i, : n[i] // ev + 1], P[j, : n[j] // ev + 1]
            q = np.concatenate([B[1:][::-1], A])
            s = np.concatenate([sup[j, 1 : n[j] // ev + 1][::-1], [1.0], sup[i, 1 : n[i] // ev + 1]])
            g = np.isfinite(q).all(1)
            q, s = q[g], s[g]
            if (len(q) - 1) * ev * 0.0192 < minlen:
                continue
            u = np.arange(0, len(q) - 1 + 1e-6, 0.25)
            a = np.minimum(u.astype(int), len(q) - 2)
            f = (u - a)[:, None]
            O.append(((1 - f) * q[a] + f * q[a + 1])[:, ::-1].astype(np.float32))
            S.append(np.minimum(s[a], s[a + 1]).astype(np.float32))
            I.append(np.full(len(u), k, np.int32))
            k += 1
        o += 2 * per
    return np.concatenate(O), np.concatenate(I), np.concatenate(S)


def fibre_links(U, X, normal, ray, th, m, sense, traces, fam, piece_mm=2.0):
    """Fibre traces as links with the rays. Horizontal fibres lie on the crossings, vertical ones 6.7 voxels further out (back of the sheet)."""
    nrm = normal[ray]
    nd0 = 0.0 if fam == "H" else 6.7
    P, I, S = join_ways(traces, fam)
    C = Curves(U, P, I, piece_mm / 0.0096)
    x, j, la, nd, v = hits(C, X + (nd0 * nrm if nd0 else 0), nrm, th, m, sense)
    pc = C.piece(np.arange(len(P)))
    print(f"   fibres {fam}: {len(C.L)} traces, {C.L.sum() * 9.6e-6:.0f} m, {len(x)} hits with rays", flush=True)
    d, jj = cKDTree(X).query(P[::4], k=4, workers=4, distance_upper_bound=60.0)
    ok = np.isfinite(d)
    w = np.where(ok, 1 / (d + 4), 0)
    qn = (nrm[np.where(ok, jj, 0)] * w[..., None]).sum(1)
    qn /= np.maximum(np.linalg.norm(qn, axis=1, keepdims=True), 1e-9)
    a, b = np.maximum(np.arange(len(P)) - 4, 0), np.minimum(np.arange(len(P)) + 4, len(P) - 1)
    a, b = np.where(I[a] == I, a, np.arange(len(P))), np.where(I[b] == I, b, np.arange(len(P)))
    tv = (P[b] - P[a])[::4]
    tv /= np.maximum(np.linalg.norm(tv, axis=1, keepdims=True), 1e-6)
    A = np.where(ok[:, 0], np.abs((tv * qn).sum(1)), 0.12)
    n = C.base[-1]
    pa = np.bincount(pc[::4], A, n) / np.maximum(np.bincount(pc[::4], minlength=n), 1)
    smin = np.ones(n)
    np.minimum.at(smin, pc, S)
    return dict(
        x=x.astype(np.int32),
        pt=pc[j].astype(np.int32),
        v=v,
        nd=nd,
        base=C.base,
        A=pa.astype(np.float32),
        smin=smin.astype(np.float32),
        P=P[::2],
        pc=pc[::2].astype(np.int32),
        At=C.A[::2],
    )


def fibre_on_tracks(U, sense, z, T, rad=3.0):
    """points of a horizontal fibre that lie on a surface track: same winding"""
    P, I, pc = T["P"], T["I"], T["pc"]
    C = Curves(U, P, I, 104.0)
    q, pq = z["P"], z["pc"]
    d, j = cKDTree(P).query(q, k=1, distance_upper_bound=rad, workers=4)
    ok = np.isfinite(d)
    q, pq, At, j = q[ok], pq[ok], z["At"][ok], j[ok]
    th = angle(U, q.astype(float) * 4)
    v = sense * (np.round((C.A[j] - th) / TW) - np.round((At - th) / TW))
    k = np.stack([pq, pc[j], v.astype(int)], 1)
    u, c = np.unique(k, axis=0, return_counts=True)
    return dict(a=u[:, 0].astype(int), b=u[:, 1].astype(int), v=u[:, 2].astype(int), n=c)
