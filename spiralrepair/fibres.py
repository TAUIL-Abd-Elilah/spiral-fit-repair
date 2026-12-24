"""Fibre traces in bulk, on the CPU: thousands of horizontal and vertical fibres followed through published fibre predictions.

python -m spiralrepair.fibres PREFIX Z0 Z1 OUT.npz [--horizontal 626] [--vertical 501] [--level 3] [--threads 6]
                                 [--shell FOLDER --umbilicus JSON]

PREFIX is the common start of three uint8 zarrs, PREFIX_presence.ome.zarr, PREFIX_nx.ome.zarr and PREFIX_ny.ome.zarr (fibre presence and direction,
128 = 0; level 3 = 19.2 um), as the Vesuvius Challenge publishes them on its public bucket. Z0 and Z1 are the heights of the window in fit voxels (9.6 um).
--horizontal / --vertical: seeds per layer of 128 fit voxels.
The predictions are streamed in layers, five of them in memory, one sweep up and one sweep down. A trace steps 1 fit voxel at a time along the mean
direction of the predicted fibres around it, is pulled to their centre, and ends after 40 steps without support or at 30 mm per way.
--shell / --umbilicus: outer shell of the scroll (tifxyz) and its umbilicus.json; traces then start inside the shell only. Use it when a holder or
another object is still in the scan, because the fibre model also fires there.
"""

import argparse
import json
import re
import time
import urllib.parse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numba as nb
import numcodecs
import numpy as np
import tifffile
import urllib3
from scipy import ndimage
from .geometry import axis, umbilicus

CH = 64
SETTINGS = dict(sig=1.3, cmin=0.8, keep=0.7, pull=0.5, pmin=0.12, gap=40)


class Shell:
    """outer shell of the scroll as radius around the umbilicus, on slabs of 20 fit voxels and 720 angles"""

    def __init__(s, folder, umbilicus_json):
        x, y, z = (tifffile.imread(Path(folder) / f"{c}.tif").astype(float) for c in "xyz")
        ok = x > 0
        s.U = umbilicus(umbilicus_json)
        i, j, r = s._cell(np.stack([z[ok], y[ok], x[ok]], 1) / 4)
        s.first = i.min()
        R = np.zeros((i.max() - s.first + 1, 720))
        np.maximum.at(R, (i - s.first, j), r)
        T = np.tile(R, (1, 3))  # cells without a point take the nearest one that has
        k = ndimage.distance_transform_edt(T == 0, return_distances=False, return_indices=True)
        s.R = T[tuple(k)][:, 720:1440]

    def _cell(s, p):
        ax, ay = axis(s.U, p[:, 0])
        dx, dy = p[:, 2] - ax, p[:, 1] - ay
        j = np.floor((np.arctan2(dy, dx) / (2 * np.pi) + 0.5) * 720).astype(int) % 720
        return np.floor(p[:, 0] / 20).astype(int), j, np.hypot(dx, dy)

    def inside(s, p, margin=0.0):
        """p: z, y, x in fit voxels"""
        i, j, r = s._cell(p)
        return r <= s.R[np.clip(i - s.first, 0, len(s.R) - 1), j] + margin


class Layers:
    """chunks of the three predictions, whole layers at a time"""

    def __init__(s, prefix, level, slots, shell=None):
        s.shell = shell
        s.host, s.prefix = re.match(r"(https?://[^/]+/)(.*)", prefix).groups()
        s.level = level
        s.pool = urllib3.PoolManager(maxsize=64, timeout=urllib3.Timeout(connect=15, read=60), retries=3)
        s.ex = ThreadPoolExecutor(64)
        s.vol = np.zeros((slots, CH, CH, CH, 3), np.uint8)
        sh = json.loads(s.get("_presence.ome.zarr/%d/.zarray" % level))["shape"]
        s.tab = np.full(tuple((v + CH - 1) // CH for v in sh), -1, np.int32)
        s.freeslots = list(range(slots))
        s.have = set()

    def get(s, p):
        for a in range(12):
            try:
                r = s.pool.request("GET", s.host + s.prefix + p)
                if r.status == 200:
                    return r.data
                if r.status in (403, 404):
                    return None
            except Exception:
                pass
            time.sleep(min(20, 1 + 2 * a))
        raise RuntimeError(p)

    def keys(s, z):
        o, tok = [], ""
        while True:
            r = s.pool.request(
                "GET",
                s.host
                + "?list-type=2&max-keys=1000&prefix="
                + urllib.parse.quote(f"{s.prefix}_presence.ome.zarr/{s.level}/{z}/")
                + (f'&continuation-token={urllib.parse.quote(tok, safe="")}' if tok else ""),
            ).data.decode()
            o += [tuple(int(v) for v in k.split("/")[-3:]) for k in re.findall(r"<Key>([^<]+)</Key>", r)]
            m = re.search(r"<NextContinuationToken>([^<]+)<", r)
            if not m:
                break
            tok = m.group(1)
        if s.shell is None or not o:
            return o
        g = np.stack(np.meshgrid(*[np.linspace(0, 2 * CH, 5)] * 3, indexing="ij"), -1).reshape(-1, 3)
        p = np.array(o)[:, None] * 2.0 * CH + g
        ok = s.shell.inside(p.reshape(-1, 3), 16.0).reshape(len(o), -1).any(1)
        return [k for k, v in zip(o, ok) if v]

    def load(s, z):
        if z in s.have or z < 0 or z >= s.tab.shape[0]:
            return
        K = s.keys(z)
        slot = {k: s.freeslots.pop() for k in K}
        dec = numcodecs.Blosc()

        def one(j):
            k, c, ch = j
            d = s.get(f"_{ch}.ome.zarr/{s.level}/%d/%d/%d" % k)
            s.vol[slot[k], ..., c] = np.frombuffer(dec.decode(d), np.uint8).reshape(CH, CH, CH) if d else 0

        list(s.ex.map(one, [(k, c, ch) for k in K for c, ch in enumerate(("nx", "ny", "presence"))]))
        for k, v in slot.items():
            s.tab[k] = v
        s.have.add(z)

    def drop(s, z):
        if z in s.have:
            s.freeslots += [int(v) for v in s.tab[z][s.tab[z] >= 0]]
            s.tab[z] = -1
            s.have.discard(z)


@nb.njit(parallel=True, fastmath=True, cache=True)
def _advance(
    vol, tab, q, t, bad, n, st, path, sup, maxn, z0, z1, w0, w1, sig, cmin, keep, pull, pmin, gap, every, hor, slope
):
    # state st: 0 running, 1 no fibre, 2 full length, 3 left the window, 4 / 5 waiting for the layer above / below, 9 not started
    r = 3
    W0 = 0.0
    for dz in range(-r, r + 1):
        for dy in range(-r, r + 1):
            for dx in range(-r, r + 1):
                if dz * dz + dy * dy + dx * dx <= (r + 0.3) ** 2:
                    W0 += np.exp(-0.5 * (dy * dy + dx * dx) / sig**2 - 0.5 * (dz / 1.5) ** 2)
    W0 *= 0.35
    for i in nb.prange(len(q)):
        if st[i] != 0:
            continue
        az, ay, ax = q[i]
        tz, ty, tx = t[i]
        acc = 0.0
        while True:
            if n[i] >= maxn:
                st[i] = 2
                break
            bz, by, bx = az + 2 * tz, ay + 2 * ty, ax + 2 * tx
            if bz < w0 or bz > w1:
                st[i] = 3
                break
            hz, hy, hx = bz / 2, by / 2, bx / 2
            cz, cy, cx = int(np.rint(hz)), int(np.rint(hy)), int(np.rint(hx))
            if cz - r < z0:
                st[i] = 5
                break
            if cz + r >= z1:
                st[i] = 4
                break
            if cy - r < 0 or cx - r < 0 or cy + r >= tab.shape[1] * 64 or cx + r >= tab.shape[2] * 64:
                st[i] = 3
                break
            S = 0.0
            mz = my = mx = 0.0
            ez = ey = ex = 0.0
            for dz in range(-r, r + 1):
                for dy in range(-r, r + 1):
                    for dx in range(-r, r + 1):
                        if dz * dz + dy * dy + dx * dx > (r + 0.3) ** 2:
                            continue
                        Z, Y, X = cz + dz, cy + dy, cx + dx
                        k = tab[Z >> 6, Y >> 6, X >> 6]
                        if k < 0:
                            continue
                        a, b, p = vol[k, Z & 63, Y & 63, X & 63]
                        if p == 0 or (a == 0 and b == 0):
                            continue
                        vx, vy = (a - 128.0) / 127, (b - 128.0) / 127
                        vz = np.sqrt(max(0.0, 1 - vx * vx - vy * vy))
                        l = np.sqrt(vx * vx + vy * vy + vz * vz) + 1e-6
                        vx /= l
                        vy /= l
                        vz /= l
                        if hor and vz > slope:
                            continue
                        if (not hor) and vz < slope:
                            continue
                        c = vz * tz + vy * ty + vx * tx
                        if c < 0:
                            c = -c
                            vz = -vz
                            vy = -vy
                            vx = -vx
                        g = (c - cmin + 0.1) / 0.1
                        if g <= 0:
                            continue
                        gz, gy, gx = Z - hz, Y - hy, X - hx
                        al = gz * tz + gy * ty + gx * tx
                        gz -= al * tz
                        gy -= al * ty
                        gx -= al * tx
                        w = (
                            np.exp(-0.5 * (gz * gz + gy * gy + gx * gx) / sig**2 - 0.5 * (al / 1.5) ** 2)
                            * p
                            / 255.0
                            * min(g, 1.0)
                        )
                        S += w
                        mz += w * vz
                        my += w * vy
                        mx += w * vx
                        ez += w * gz
                        ey += w * gy
                        ex += w * gx
            sc = S / W0
            if sc > pmin:
                l = np.sqrt(mz * mz + my * my + mx * mx) + 1e-9
                tz, ty, tx = (
                    keep * tz + (1 - keep) * mz / l,
                    keep * ty + (1 - keep) * my / l,
                    keep * tx + (1 - keep) * mx / l,
                )
                l = np.sqrt(tz * tz + ty * ty + tx * tx) + 1e-9
                tz /= l
                ty /= l
                tx /= l
                bz += pull * min(max(ez / S * 2, -2.0), 2.0)
                by += pull * min(max(ey / S * 2, -2.0), 2.0)
                bx += pull * min(max(ex / S * 2, -2.0), 2.0)
                bad[i] = 0
            else:
                bad[i] += 1
                if bad[i] > gap:
                    st[i] = 1
                    break
            az, ay, ax = bz, by, bx
            n[i] += 1
            acc += min(sc, 1.0)
            if n[i] % every == 0:
                j = n[i] // every
                path[i, j, 0] = az
                path[i, j, 1] = ay
                path[i, j, 2] = ax
                sup[i, j] = acc / every
                acc = 0.0
        q[i, 0] = az
        q[i, 1] = ay
        q[i, 2] = ax
        t[i, 0] = tz
        t[i, 1] = ty
        t[i, 2] = tx


def _seeds(L, z, nh, nv, g, pthr=150, hz=0.35, vz=0.85):
    # random voxels on clear fibres of layer z: horizontal and vertical ones
    K = np.argwhere(L.tab[z] >= 0)
    o = {"H": [], "V": []}
    for ky, kx in K:
        v = L.vol[L.tab[z, ky, kx]]
        i = g.integers(0, CH**3, 600)
        a = v.reshape(-1, 3)[i].astype(np.float32)
        ok = a[:, 2] >= pthr
        i, a = i[ok], a[ok]
        x, y = (a[:, 0] - 128) / 127, (a[:, 1] - 128) / 127
        w = np.sqrt(np.clip(1 - x * x - y * y, 0, 1))
        p = np.stack([i // CH**2 + z * CH, i // CH % CH + ky * CH, i % CH + kx * CH], 1)
        d = np.stack([w, y, x], 1)
        if L.shell is not None:
            ok = L.shell.inside(p * 2.0)
            p, d, w = p[ok], d[ok], w[ok]
        for f, m in (("H", w < hz), ("V", w > vz)):
            o[f].append(np.c_[p[m], d[m]])
    r = {}
    for f, n in (("H", nh), ("V", nv)):
        a = np.concatenate(o[f]) if o[f] else np.zeros((0, 6))
        r[f] = a[g.permutation(len(a))[:n]]
    return r


def trace(prefix, window, out, horizontal=626, vertical=501, level=3, length_mm=30.0, seed=0, every=8, shell=None):
    w0, w1 = window
    a, b = w0 // 2 // CH, (w1 // 2 - 1) // CH + 1
    w0, w1 = max(w0, a * 2 * CH), min(w1, b * 2 * CH)
    maxn = int(length_mm / 0.0192)
    p = SETTINGS
    g = np.random.default_rng(seed)
    t0 = time.time()
    L = Layers(prefix, level, 1, shell)
    cn = [len(L.keys(z)) if 0 <= z < L.tab.shape[0] else 0 for z in range(a - 2, b + 3)]
    slots = max(sum(cn[i : i + 5]) for i in range(len(cn) - 4)) + 8
    L.vol = np.zeros((slots, CH, CH, CH, 3), np.uint8)
    L.freeslots = list(range(slots))
    NL = b - a
    A = {}
    print(f"layers {a}..{b - 1}, {slots * CH ** 3 * 3 / 1e9:.1f} GB in memory", flush=True)
    for f, n in (("H", horizontal), ("V", vertical)):
        m = 2 * n * NL
        A[f] = dict(
            q=np.zeros((m, 3)),
            t=np.zeros((m, 3)),
            bad=np.zeros(m, np.int64),
            n=np.zeros(m, np.int64),
            st=np.full(m, 9, np.int64),
            path=np.full((m, maxn // every + 1, 3), np.nan, np.float32),
            sup=np.zeros((m, maxn // every + 1), np.float32),
            top=0,
        )
    for sweep, order in (("up", range(a, b)), ("down", range(b - 1, a - 1, -1))):
        for c in order:
            lo, hi = max(a, c - 2), min(b, c + 3)
            for z in list(L.have):
                if not lo <= z < hi:
                    L.drop(z)
            for z in range(lo, hi):
                L.load(z)
            for x in A.values():
                x["st"][(x["st"] == 4) | (x["st"] == 5)] = 0  # waiting traces go on with the layers now in memory
            if sweep == "up":
                sd = _seeds(L, c, horizontal, vertical, g)
                for f, x in A.items():
                    s = sd[f]
                    i = x["top"]
                    k = len(s)
                    for w in (1, -1):
                        x["q"][i : i + k] = s[:, :3] * 2
                        x["t"][i : i + k] = w * s[:, 3:]
                        x["st"][i : i + k] = 0
                        x["path"][i : i + k, 0] = s[:, :3] * 2
                        i += k
                    x["top"] = i
            for f, x in A.items():
                _advance(
                    L.vol,
                    L.tab,
                    x["q"],
                    x["t"],
                    x["bad"],
                    x["n"],
                    x["st"],
                    x["path"],
                    x["sup"],
                    maxn,
                    lo * CH,
                    hi * CH,
                    w0,
                    w1,
                    p["sig"],
                    p["cmin"],
                    p["keep"],
                    p["pull"],
                    p["pmin"],
                    p["gap"],
                    every,
                    f == "H",
                    0.5 if f == "H" else 0.7,
                )
            print(f"   {sweep}, layer {c}, {time.time() - t0:.0f} s", flush=True)
    np.savez(
        out,
        **{f"{f}_{k}": x[k][: x["top"]] for f, x in A.items() for k in ("path", "sup", "n", "st")},
        every=every,
        layers=np.array([a, b]),
        per_layer=np.array([horizontal, vertical]),
    )
    print(
        {f: f"{x['n'][:x['top']].sum() * 1.92e-5:.0f} m" for f, x in A.items()}, f"{time.time() - t0:.0f} s", flush=True
    )


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("prefix")
    a.add_argument("z0", type=int)
    a.add_argument("z1", type=int)
    a.add_argument("out")
    a.add_argument("--horizontal", type=int, default=626)
    a.add_argument("--vertical", type=int, default=501)
    a.add_argument("--level", type=int, default=3)
    a.add_argument("--threads", type=int, default=6)
    a.add_argument("--shell", help="outer shell of the scroll, tifxyz folder; traces start inside it only")
    a.add_argument("--umbilicus", help="umbilicus.json, needed with --shell")
    x = a.parse_args()
    if bool(x.shell) != bool(x.umbilicus):
        a.error("--shell and --umbilicus go together")
    nb.set_num_threads(x.threads)
    trace(
        x.prefix,
        (x.z0, x.z1),
        x.out,
        x.horizontal,
        x.vertical,
        x.level,
        shell=Shell(x.shell, x.umbilicus) if x.shell else None,
    )
