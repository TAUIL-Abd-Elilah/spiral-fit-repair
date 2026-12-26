"""All links of a window in one problem, its solution, and the points it labels with a winding number."""

import json
from pathlib import Path
import numpy as np
import scipy.sparse as sp
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
from . import evidence as E
from .geometry import TW, Curves, angle, load_rays, ray_turns, umbilicus
from .solver import solve

WEIGHTS = json.load(open(Path(__file__).with_name("weights.json")))
# log-odds of "counted one sheet twice" and "missed one sheet" by the gap between two neighbouring crossings (voxels), measured where neighbouring rays agree
# (there the winding model works well; where the scroll is crushed it misses sheets far more often, see the factors "missed" and "twice" in weights.json)
GAP = np.array([0, 8, 11, 14, 17, 20, 30, 1e9])
TWICE = np.array([1.43, 2.4, 3.2, 3.5, 3.9, 3.8, 3.7])
MISSED = np.array([4.4, 4.6, 4.3, 4.15, 3.8, 3.7, 3.5])
steep = (
    lambda A: np.interp(A, [0.05, 0.125, 0.175, 0.25, 0.35], [5.2, 3.7, 2.95, 2.1, 1.45]) / 3.7
)  # trust that a track keeps its sheet, by its mean angle (sine) to the sheet


class Problem:
    def __init__(s, job):
        """job: see job.py. Everything slow is kept in the work folder."""
        s.job, s.sense, s.w = job, job.sense, {**WEIGHTS, **job.weights}
        s.U = umbilicus(job.umbilicus, job.level)
        s.st = st = load_rays(job.rays, getattr(job, "band", None))
        s.r, s.X, s.th, s.m, _ = ray_turns(st, s.U, s.sense)
        s.normal = st["s"]
        s.pid = E.cut_rays(st["off"], st["t"].astype(float), st["l"].astype(np.int64), s.w["maxlen"], s.w["gcut"])
        s.nr = int(s.pid[-1]) + 1
        a = (s.X, s.normal, s.r)
        s.pairs = job.cache("ray_pairs", lambda: E.ray_pairs(*a, s.pid, s.th, s.m, s.sense))
        print(
            f"{job.name}: {len(st['o'])} rays, {len(s.X)} crossings, {s.nr} ray pieces, {len(s.pairs['a'])} ray pairs",
            flush=True,
        )
        if not job.path("track_hits.npz").exists() or not job.path("track_track.npz").exists():
            h, t = E.track_links(s.U, *a, s.th, s.m, s.sense, job.tracks, band=getattr(job, "band", None))
            job.cache("track_hits", lambda: h)
            job.cache("track_track", lambda: t)
        s.hit, s.tt = job.cache("track_hits"), job.cache("track_track")
        s.nk = int(s.hit["base"][-1])
        e = np.ones(s.nk, bool)
        e[s.hit["base"][1:] - 1] = False
        s.hop = np.flatnonzero(e)
        z = job.cache("track_slope", lambda: dict(zip(("mean", "A"), E.track_slope(*a, s.tt, s.nk, s.hop))))
        s.slope, s.hop_slope = z["mean"], z["A"]
        s.fib = {}
        if job.fibres:
            z = None
            for f in "HV":
                if not job.path(f"fibre_{f}.npz").exists() and z is None:
                    z = dict(np.load(job.fibres))
                s.fib[f] = job.cache(f"fibre_{f}", lambda: E.fibre_links(s.U, *a, s.th, s.m, s.sense, z, f))
            s.fib_track = E.fibre_on_tracks(s.U, s.sense, s.fib["H"], s.tt)
        s.distance = s.node_distance() if s.w["close"] else None
        s.fit = None
        s.pins = None

    def node_distance(s):
        """local distance of the sheets at the middle of every ray piece, track piece and piece of a fibre trace"""
        d = E.sheet_distance(s.X, s.st["t"].astype(float), s.st["l"].astype(np.int64), s.r, s.w["smooth"])
        mean = lambda i, v, n: np.bincount(i, v, n) / np.maximum(np.bincount(i, minlength=n), 1)
        middle = lambda i, P, n: np.stack([mean(i, P[:, k], n) for k in range(3)], 1)
        out = [d(middle(s.pid, s.X, s.nr)), d(middle(s.tt["pc"].astype(int), s.tt["P"].astype(float), s.nk))]
        for z in s.fib.values():
            m = int(z["base"][-1])
            out.append(d(middle(z["pt"].astype(int), s.X[z["x"].astype(int)], m)))
        return np.concatenate(out)

    def add_fit(s, F):
        """The winding of the spiral fit at every crossing, as weak evidence: every ray piece is tied to the fit's (fractional) winding."""
        d = F - s.m
        c = np.angle(np.exp(2j * np.pi * F).mean()) / TW
        o = np.lexsort((d, s.pid))
        n = np.bincount(s.pid, minlength=s.nr)
        f = np.r_[0, np.cumsum(n)[:-1]]
        q = d[o]
        s.fit = (q[f + (n - 1) // 2] + q[f + n // 2]) / 2 - c

    def links(s):
        g = s.w
        O = []
        add = lambda a, b, v, wu, wl, k: O.append(
            (
                np.asarray(a, np.int64),
                np.asarray(b, np.int64),
                np.asarray(v, np.int64),
                np.asarray(v, np.int64),
                np.broadcast_to(np.asarray(wu, float), len(a)),
                np.broadcast_to(np.asarray(wl, float), len(a)),
                np.full(len(a), k),
            )
        )
        # along a ray: outer piece minus inner piece = 0; above = the ray missed a sheet, below = it counted one twice
        st = s.st
        j = np.flatnonzero((s.r[1:] == s.r[:-1]) & (np.diff(s.pid) == 1))
        gap, step = st["t"][j + 1] - st["t"][j], st["l"][j + 1] - st["l"][j]
        b = np.digitize(gap, GAP[1:-1])
        many, miss = TWICE[b] * g["twice"], MISSED[b] * g["missed"]
        two = step >= 2
        many = np.where(two, np.interp(gap / np.maximum(step, 1), [6, 9, 13, 18], [0.1, 0.6, 1.3, 1.9]), many)
        miss = np.where(two, 3.0, miss)
        add(s.pid[j + 1], s.pid[j], np.zeros(len(j)), miss * g["chain"], many * g["chain"], 1)
        # neighbouring rays: the most trusted `rr` pairs of every piece
        z = s.pairs
        w = E.pair_features(z) @ np.array(g["pair_model"])
        a, b, v = z["a"].astype(int), z["b"].astype(int), z["v"].astype(int)
        keep = np.zeros(len(a), bool)
        for x in (a, b):
            o = np.lexsort((-w, x))
            xs = x[o]
            q = np.flatnonzero(np.r_[True, np.diff(xs) != 0])
            rank = np.arange(len(xs)) - np.repeat(q, np.diff(np.r_[q, len(xs)]))
            keep[o[rank < g["rr"]]] = True
        keep &= w > g["rmin"]
        w = np.clip(w[keep], 0, 6.0) ** g["rpow"] * g["ray"]
        add(a[keep], b[keep], v[keep], w, w, 5)
        n = s.nr

        def merged(point, ray_piece, v, w):  # several hits of one pair of pieces count once, up to `hitcap`
            q = point.astype(np.int64) * s.nr + ray_piece
            o = np.lexsort((v, q))
            q, v, w = q[o], v[o], w[o]
            f = np.flatnonzero(np.r_[True, (np.diff(q) != 0) | (np.diff(v) != 0)])
            return n + q[f] // s.nr, q[f] % s.nr, v[f], np.minimum(np.add.reduceat(w, f), g["hitcap"])

        # surface tracks
        h = s.hit
        near = lambda nd: np.clip(1.25 - np.abs(nd - np.median(nd)) / 4.0, 0.25, 1.0)
        a, b, v, w = merged(
            h["pt"].astype(int), s.pid[h["x"].astype(int)], h["v"].astype(int), near(h["nd"]) * g["hit"]
        )
        add(a, b, v, w, w, 7)
        w = np.full(len(s.hop), float(g["hop"])) * steep(s.hop_slope) ** g["hopa"]
        add(n + s.hop, n + s.hop + 1, np.zeros(len(s.hop)), w, w, 8)
        t = s.tt
        a, b, v, kd = (t[k].astype(int) for k in ("a", "b", "v", "kind"))
        c = np.digitize(t["n"], [2, 4])
        trust = np.where(kd == 0, np.array([2.9, 3.5, 4.0])[c], np.array([0.6, 2.1, 3.2])[c])
        for k_, nm in ((0, "meet"), (1, "slab")):
            q = kd == k_
            w = trust[q] * g[nm] * steep(np.maximum(s.slope[a[q]], s.slope[b[q]])) ** g["tta"]
            add(n + a[q], n + b[q], v[q], w, w, 9)
        n += s.nk
        # ties to the fit and to a neighbouring window: one common node, added at the end
        ground = []
        if s.fit is not None:
            f = np.floor(s.fit).astype(np.int64)
            u = s.fit - f
            i = np.arange(s.nr)
            ground += [(i, f, g["fit"] * (1 - u)), (i, f + 1, g["fit"] * u)]
        if s.pins is not None:
            ground.append((np.arange(s.nr), s.pins[0], s.pins[1] * g["pin"]))
        # fibre traces
        for f, kd in (("H", 12), ("V", 13)):
            if f not in s.fib:
                continue
            z = s.fib[f]
            m = int(z["base"][-1])
            a, b, v, w = merged(z["pt"].astype(int), s.pid[z["x"]], z["v"].astype(int), near(z["nd"]) * g["hitb" + f])
            add(a, b, v, w, w, kd)
            e = np.ones(m, bool)
            e[z["base"][1:] - 1] = False
            e = np.flatnonzero(e)
            w = g["hopb" + f] * np.clip((z["smin"][e] + z["smin"][e + 1]) / 1.4, 0.02, 1.0) ** g.get("hopsb" + f, 0.0)
            add(n + e, n + e + 1, np.zeros(len(e)), w, w, kd + 2)
            if f == "H":
                y = s.fib_track
                w = np.minimum(y["n"], 4) ** 0.5 * g["trkbH"]
                add(n + y["a"], s.nr + y["b"], y["v"], w, w, 16)
            n += m
        O = [np.concatenate([o[i] for o in O]) for i in range(7)]
        if ground:
            G = [(i, np.full(s.nr, n), f, f, u, u, np.full(s.nr, 20)) for i, f, u in ground]
            n += 1
            O = [np.concatenate([o] + [e[k] for e in G]) for k, o in enumerate(O)]
        if s.distance is not None:
            # where the sheets are pressed together one merged surface makes many wrong links at once: their number must not count
            N = np.r_[s.distance, np.full(n - len(s.distance), np.inf)]
            f = np.minimum(1.0, np.minimum(N[O[0]], N[O[1]]) / g["close"]) ** g["closepow"]
            O[4], O[5] = O[4] * f, O[5] * f
        return (*O, n)

    def run(s, links=None):
        """solution: x = winding number of every piece, comp / big = connected parts and the largest one, and the links with their costs"""
        a, b, lo, up, wu, wl, kd, n = links or s.links()
        used = np.zeros(n, bool)
        used[a] = used[b] = True
        ids = np.flatnonzero(used)
        q = np.full(n, -1)
        q[ids] = np.arange(len(ids))
        x = np.full(n, np.nan)
        x[ids] = solve(q[a], q[b], lo, up, wu, wl, len(ids), merge=s.w["merge"], scale=s.w.get("scale", 100))
        if s.fit is not None or s.pins is not None:
            x -= x[n - 1]  # the solver starts counting anywhere; winding 0 is where the common node of these ties lies
        comp = np.full(n, -1)
        comp[ids] = connected_components(
            sp.csr_matrix((np.ones(len(a)), (q[a], q[b])), (len(ids),) * 2), directed=False
        )[1]
        d = x[a] - x[b]
        return dict(
            x=x, comp=comp, big=np.bincount(comp[ids]).argmax(), a=a, b=b, wu=wu, wl=wl, k=kd, bad=(d > up) | (d < lo)
        )

    def points(s, S, conf=0.5):
        """Labelled points: position, scroll angle, wrap number, share of the link weight around the piece that the solution keeps, kind (0 crossing, 1 surface track)."""
        n = len(S["x"])
        g = np.isin(S["k"], (5, 7, 8, 9))
        w = np.minimum(S["wu"], S["wl"])[g]
        a, b, ok = S["a"][g], S["b"][g], ~S["bad"][g]
        tot = np.bincount(a, w, n) + np.bincount(b, w, n)
        good = np.bincount(a, w * ok, n) + np.bincount(b, w * ok, n)
        c = np.divide(good, tot, out=np.zeros(n), where=tot > 0)
        inb = (S["comp"] == S["big"]) & np.isfinite(S["x"])
        pc = s.pid
        g = inb[pc] & (c[pc] >= conf)
        out = [(s.X[g], s.th[g], (S["x"][pc] + s.m)[g], c[pc][g], np.zeros(g.sum(), np.int8))]
        z = s.tt
        P, I = z["P"], z["I"]
        C = Curves(s.U, P, I, 104.0)
        q = s.nr + z["pc"].astype(int)
        g = inb[q] & (c[q] >= conf)
        g[1::2] = False
        g = np.flatnonzero(g)
        tp = angle(s.U, P[g].astype(float) * 4)
        k = S["x"][q[g]] + s.sense * np.round((C.A[g] - tp) / TW)
        d, _ = cKDTree(s.X).query(P[g], k=1, workers=5)
        near = d < 80
        g, tp, k = g[near], tp[near], k[near]
        out.append((P[g].astype(float), tp, k, c[q[g]], np.ones(len(g), np.int8)))
        return [np.concatenate([o[i] for o in out]) for i in range(5)]


def self_test():
    """winding 0 of the solution is winding 0 of the fit, also when some pieces lie below it"""
    p = Problem.__new__(Problem)
    p.w, p.pins, p.fit = dict(merge=0), None, np.array([-3.0, 0.0, 2.0])
    f, one = p.fit.astype(int), np.ones(3)
    p.links = lambda: (np.arange(3), np.full(3, 3), f, f, one, one, np.full(3, 20), 4)
    x = p.run()["x"]
    assert (x == [-3, 0, 2, 0]).all(), x
    print("numbering self-test: the solution keeps the winding numbers of the fit")
