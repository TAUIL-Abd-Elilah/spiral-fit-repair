"""Exact solve for whole numbers.

Given links "x[a] - x[b] should lie in [lo, up]", each with a cost per unit above and a cost per unit below, find the integers x with the
smallest total cost. This is the dual of a minimum-cost circulation: OR-tools solves the circulation, shortest paths in its residual graph
give the integers, and the two costs are compared, so every solution is checked to be optimal."""

import time
import numba as nb
import numpy as np
from ortools.graph.python import min_cost_flow


@nb.njit(cache=True)
def _resid(n, a, b, lo, up, f1, f2, Wu, Wl):
    # residual graph of the flow as compressed rows (counting sort)
    ptr = np.zeros(n + 1, np.int64)
    for e in range(len(a)):
        ptr[a[e] + 1] += (f1[e] < Wu[e]) + (f2[e] > 0)
        ptr[b[e] + 1] += (f1[e] > 0) + (f2[e] < Wl[e])
    for i in range(n):
        ptr[i + 1] += ptr[i]
    p = ptr[:-1].copy()
    head = np.empty(ptr[-1], np.int32)
    cost = np.empty(ptr[-1], np.int32)
    for e in range(len(a)):
        x, y = a[e], b[e]
        if f1[e] < Wu[e]:
            head[p[x]] = y
            cost[p[x]] = up[e]
            p[x] += 1
        if f1[e] > 0:
            head[p[y]] = x
            cost[p[y]] = -up[e]
            p[y] += 1
        if f2[e] < Wl[e]:
            head[p[y]] = x
            cost[p[y]] = -lo[e]
            p[y] += 1
        if f2[e] > 0:
            head[p[x]] = y
            cost[p[x]] = lo[e]
            p[x] += 1
    return ptr, head, cost


@nb.njit(cache=True)
def _spfa(n, ptr, head, cost):
    # shortest paths from a virtual source tied to every node
    d = np.zeros(n, np.int64)
    inq = np.ones(n, nb.boolean)
    Q = np.empty(n + 1, np.int64)
    Q[:n] = np.arange(n)
    h, t, k, it = 0, n, n, 0
    m = n + 1
    while k:
        i = Q[h]
        h = (h + 1) % m
        k -= 1
        inq[i] = False
        it += 1
        di = d[i]
        for e in range(ptr[i], ptr[i + 1]):
            j = head[e]
            v = di + cost[e]
            if v < d[j]:
                d[j] = v
                if not inq[j]:
                    Q[t] = j
                    t = (t + 1) % m
                    k += 1
                    inq[j] = True
        if it > 4000 * n:
            return d, -1
    return d, it


@nb.njit(cache=True)
def _tri(ptr, nb_, off, a, b, v):
    # for every link: how many third unknowns agree / disagree with it.  The node that carries the fit's own winding has a link to
    # every ray piece, so the shorter list of neighbours is walked and the longer one is searched.
    good = np.zeros(len(a), np.int32)
    bad = np.zeros(len(a), np.int32)
    for e in range(len(a)):
        i, j, s = ptr[a[e]], ptr[b[e]], v[e]
        ie, je = ptr[a[e] + 1], ptr[b[e] + 1]
        if ie - i > je - j:
            i, ie, j, je, s = j, je, i, ie, -s
        jump = je - j > 12 * (ie - i)
        while i < ie and j < je:
            x = nb_[i]
            if jump:
                lo, hi = j, je
                while lo < hi:
                    m = (lo + hi) >> 1
                    if nb_[m] < x:
                        lo = m + 1
                    else:
                        hi = m
                j = lo
            else:
                while j < je and nb_[j] < x:
                    j += 1
            if j < je and nb_[j] == x:
                if off[i] - off[j] == s:
                    good[e] += 1
                else:
                    bad[e] += 1
                j += 1
            i += 1
    return good, bad


@nb.njit(cache=True)
def _union(n, a, b, v):
    # union-find with offsets: d[i] = x_i - x_root
    p = np.arange(n)
    d = np.zeros(n, np.int64)
    size = np.ones(n, np.int64)
    conflict = 0
    for e in range(len(a)):
        r = [0, 0]
        q = [0, 0]
        for k, i0 in enumerate((a[e], b[e])):
            i, s = i0, 0
            while p[i] != i:
                s += d[i]
                i = p[i]
            root = i
            i = i0
            t = s
            while p[i] != i:
                nx, di = p[i], d[i]
                p[i] = root
                d[i] = t
                t -= di
                i = nx
            r[k] = root
            q[k] = s
        if r[0] == r[1]:
            conflict += q[0] - q[1] != v[e]
            continue
        # x_a - x_b = v, x_a = q0 + x_ra, x_b = q1 + x_rb  ->  x_ra - x_rb = v - q0 + q1
        if size[r[0]] <= size[r[1]]:
            p[r[0]] = r[1]
            d[r[0]] = v[e] - q[0] + q[1]
            size[r[1]] += size[r[0]]
        else:
            p[r[1]] = r[0]
            d[r[1]] = -(v[e] - q[0] + q[1])
            size[r[0]] += size[r[1]]
    R = np.empty(n, np.int64)
    D = np.empty(n, np.int64)
    for i in range(n):
        j, s = i, 0
        while p[j] != j:
            s += d[j]
            j = p[j]
        R[i] = j
        D[i] = s
    return R, D, conflict


def exact(a, b, lo, up, wu, wl, n, scale=4, verbose=True):
    """integers x (n of them) with the least total cost; costs are rounded to 1 / scale"""
    t = time.time()
    Wu, Wl = (np.round(np.asarray(w, float) * scale).astype(np.int64) for w in (wu, wl))
    g = (Wu > 0) | (Wl > 0)
    a, b, lo, up = (np.asarray(v)[g].astype(np.int32) for v in (a, b, lo, up))
    Wu, Wl = Wu[g], Wl[g]
    S = min_cost_flow.SimpleMinCostFlow()
    e1 = S.add_arcs_with_capacity_and_unit_cost(a, b, Wu, up.astype(np.int64))
    e2 = S.add_arcs_with_capacity_and_unit_cost(b, a, Wl, -lo.astype(np.int64))
    S.set_nodes_supplies(np.arange(n), np.zeros(n, np.int64))
    st = S.solve()
    assert st == S.OPTIMAL, st
    f1, f2 = S.flows(e1).astype(np.int32), S.flows(e2).astype(np.int32)
    dual = -S.optimal_cost() / scale
    del S, e1, e2
    ptr, head, cost = _resid(n, a, b, lo, up, f1, f2, Wu, Wl)
    del f1, f2
    d, it = _spfa(n, ptr, head, cost)
    assert it >= 0, "negative cycle"
    del ptr, head, cost
    x = -d
    e = x[a] - x[b]
    tot = float((np.maximum(e - up, 0) * Wu + np.maximum(lo - e, 0) * Wl).sum()) / scale
    assert abs(dual - tot) < 1e-6 * max(tot, 1) + 1e-6, (dual, tot)
    if verbose:
        print(
            f"   exact solve: {n} unknowns, {len(a)} links, {time.time() - t:.0f} s, broken weight {tot / ((Wu + Wl).sum() / 2 / scale):.2%}",
            flush=True,
        )
    return x, tot


def solve(a, b, lo, up, wu, wl, n, merge=2, wmin=3.3, scale=4, verbose=True):
    """The same, faster: exact links (lo = up) that at least `merge` third unknowns confirm and none contradicts are merged first (0 = off)."""
    a, b, lo, up = (np.asarray(x).astype(np.int64) for x in (a, b, lo, up))
    wu, wl = np.asarray(wu, float), np.asarray(wl, float)
    c, D = np.arange(n), np.zeros(n, np.int64)
    nn = n
    if merge:
        t = time.time()
        w = np.minimum(wu, wl)
        ex = (lo == up) & (a != b) & (w > 0)
        ea, eb, ev = a[ex], b[ex], lo[ex]
        k = np.unique(np.minimum(ea, eb) * n + np.maximum(ea, eb), return_index=True)[1]
        ea, eb, ev, ew = ea[k], eb[k], ev[k], w[ex][k]
        A, B, V = np.r_[ea, eb], np.r_[eb, ea], np.r_[ev, -ev]
        o = np.lexsort((B, A))
        A, B, V = A[o], B[o], V[o]
        good, bad = _tri(np.searchsorted(A, np.arange(n + 1)), B, V, ea, eb, ev)
        m = (good >= merge) & (bad == 0) & (ew >= wmin)
        o = np.argsort(-(good[m] + ew[m]), kind="stable")
        R, D, cf = _union(n, ea[m][o], eb[m][o], ev[m][o])
        u, c = np.unique(R, return_inverse=True)
        nn = len(u)
        if verbose:
            print(
                f"   merged {m.mean():.1%} of {len(ea)} exact links (conflicts {cf}), {n} -> {nn} unknowns, {time.time() - t:.0f} s",
                flush=True,
            )
        del ex, ea, eb, ev, ew, A, B, V, o, k, good, bad, m, w
    ca, cb = c[a], c[b]
    s = D[a] - D[b]
    l2, u2 = lo - s, up - s
    q = ca != cb
    ca, cb, l2, u2, p, l_ = ca[q], cb[q], l2[q], u2[q], wu[q], wl[q]
    sw = ca > cb
    ca, cb, l2, u2, p, l_ = (
        np.where(sw, cb, ca),
        np.where(sw, ca, cb),
        np.where(sw, -u2, l2),
        np.where(sw, -l2, u2),
        np.where(sw, l_, p),
        np.where(sw, p, l_),
    )
    o = np.lexsort((u2, l2, cb, ca))
    ca, cb, l2, u2, p, l_ = (x[o] for x in (ca, cb, l2, u2, p, l_))
    f = np.flatnonzero(np.r_[True, (np.diff(ca) != 0) | (np.diff(cb) != 0) | (np.diff(l2) != 0) | (np.diff(u2) != 0)])
    p, l_ = np.add.reduceat(p, f), np.add.reduceat(l_, f)
    ca, cb, l2, u2 = (v[f].astype(np.int32) for v in (ca, cb, l2, u2))
    del o, q, sw, f, s, a, b, lo, up, wu, wl
    x, tot = exact(ca, cb, l2, u2, p, l_, nn, scale, verbose)
    return x[c] + D


def self_test(rounds=40):
    """small random problems against brute force"""
    import itertools

    g = np.random.default_rng(0)
    for _ in range(rounds):
        n, m = 5, 9
        a, b = g.integers(0, n, m), g.integers(0, n, m)
        q = a != b
        a, b = a[q], b[q]
        m = len(a)
        lo = g.integers(-2, 3, m)
        up = lo + g.integers(0, 2, m)
        wu, wl = g.integers(1, 9, m) * 1.0, g.integers(1, 9, m) * 1.0
        f = lambda x: (np.maximum(x[a] - x[b] - up, 0) * wu + np.maximum(lo - x[a] + x[b], 0) * wl).sum()
        best = min(f(np.array((0,) + x)) for x in itertools.product(range(-6, 7), repeat=n - 1))
        x = solve(a, b, lo, up, wu, wl, n, merge=0, scale=1, verbose=False)
        assert abs(f(x) - best) < 1e-9, (f(x), best)
    print(f"solver self-test: equal to brute force on {rounds} random problems")


if __name__ == "__main__":
    self_test()
