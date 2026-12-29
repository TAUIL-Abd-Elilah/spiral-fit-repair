"""The spiral fit as a winding field."""

import os
import re
import subprocess
import sys
from pathlib import Path
import numpy as np
from .geometry import TW, angle, axis

VILLAS_PYTHON = "villa's own code reads the fit: start init and run in the environment of villa's spiral-fitting, with our packages added to it (README, Two ways to use it)"


def can_read_fits(job):
    """can this Python load villa's own code? Asked first, so that nobody waits for minutes to read that a package is missing"""
    if job.fit_grid:
        return
    code = "import sys; sys.path[:0] = sys.argv[1:]; import find_inconsistent_windings, fit_spiral, sample_spiral"
    where = ([str(job.site)] if job.site else []) + [str(Path(job.villa) / "spiral-fitting")]
    r = subprocess.run([sys.executable, "-c", code, *where], capture_output=True, text=True, env={**os.environ, "PYTHONUTF8": "1"})
    if r.returncode:
        sys.exit(r.stderr.strip().split("\n")[-1] + "\n" + VILLAS_PYTHON)


def grid(job):
    """`fit_grid`: the winding of a fit on a grid of radius, height and scroll angle, as `volume` makes it. Needs neither villa nor the checkpoint."""
    with np.load(job.fit_grid) as z:
        V = z["V"].astype(np.float32) * np.float32(z["unit"] if "unit" in z.files else 1)
        return dict(V=V, **{k: float(z[k]) for k in ("r0", "dr", "z0", "dz")})


def winding(job, X):
    """winding of the fit at points x y z (fit voxels)"""
    if job.fit_grid:
        from .geometry import umbilicus
        from .sheets import _field_at

        U, X, g = umbilicus(job.umbilicus, job.level), np.asarray(X, float), grid(job)
        ax, ay = axis(U, X[:, 2])
        r = np.hypot(X[:, 0] - ax, X[:, 1] - ay)
        where = (g[k] for k in ("r0", "dr", "z0", "dz"))
        return _field_at(g["V"], *where, float(job.sense), r, X[:, 2], angle(U, X * 4)).astype(float)
    a, b = job.path(f"_points_{os.getpid()}.npy"), job.path(f"_winding_{os.getpid()}.npy")
    np.save(a, np.asarray(X, np.float32))
    r = subprocess.run(
        [
            sys.executable,
            str(Path(__file__).with_name("readfit.py")),
            job.villa,
            job.site or "-",
            str(job.gpu),
            job.checkpoint,
            job.umbilicus,
            str(a),
            str(b),
        ],
        capture_output=True,
        text=True,
        env={**os.environ, "PYTHONUTF8": "1"},
    )
    assert r.returncode == 0, r.stderr[-3000:]
    w = np.load(b)
    a.unlink()
    b.unlink()
    return w.astype(float)


def volume(job, U, nt=720, dz=12, dr=3.0):
    """winding of the fit on a grid (radius, height, angle)"""
    if job.fit_grid:
        return grid(job)
    rr = np.arange(8.0, job.rmax, dr)
    z = np.arange(job.z[0], job.z[1] + dz, dz).astype(float)
    t = -np.pi + (np.arange(nt) + 0.5) * TW / nt
    ax, ay = axis(U, z)
    V = np.empty((len(rr), len(z), nt), np.float32)
    n = max(1, 24000000 // (len(z) * nt))
    for a in range(0, len(rr), n):
        r = rr[a : a + n]
        X = np.stack(
            np.broadcast_arrays(
                (ax[None, :, None] + r[:, None, None] * np.cos(t)).astype(np.float32),
                (ay[None, :, None] + r[:, None, None] * np.sin(t)).astype(np.float32),
                z[None, :, None].astype(np.float32),
            ),
            -1,
        ).reshape(-1, 3)
        V[a : a + n] = winding(job, X).reshape(len(r), len(z), nt)
    return dict(V=V, r0=rr[0], dr=dr, z0=z[0], dz=float(dz))


def villa_nodes(job, windings=60, each=2000):
    """nodes of the meshes villa writes beside the checkpoint at the end of a fit: points (fit voxels) and villa's own winding numbers"""
    import tifffile

    if not job.checkpoint:
        return np.empty((0, 3)), np.empty(0, int)
    D = sorted(
        d
        for d in Path(job.checkpoint).parent.glob("meshes/*/w*")
        if re.match(r"w\d+", d.name) and "spliced" not in d.name
    )
    P, K = [np.empty((0, 3))], [np.empty(0, int)]
    for d in [D[i] for i in np.unique(np.linspace(0, len(D) - 1, windings).astype(int))] if D else []:
        q = np.stack([tifffile.imread(d / f"{c}.tif").ravel() for c in "xyz"], 1) / 2.0**job.level
        q = q[(q[:, 0] > 0) & (q[:, 2] > job.z[0]) & (q[:, 2] < job.z[1])]
        q = q[:: max(1, len(q) // each)]
        P.append(q)
        K.append(np.full(len(q), int(re.match(r"w(\d+)", d.name)[1])))
    return np.concatenate(P), np.concatenate(K)


def check_reading(U, X, k, w, sectors=36):
    """Is the winding we read (w) at the nodes X of villa's own meshes the winding villa gives them (k)?
    Villa starts its next winding at its own seam, we do at scroll angle -pi / +pi: on the way round the difference may change once, by one.
    Anything else means that this fit was not read correctly. Returns the difference per sector and the verdict."""
    b = np.minimum(((angle(U, 4 * X) + np.pi) / TW * sectors).astype(int), sectors - 1)
    d = np.array([np.median((w - k)[b == i]) if (b == i).sum() >= 50 else np.nan for i in range(sectors)])
    d = d[np.isfinite(d)]
    s = np.diff(d)
    big = np.abs(s) > 0.3
    return d, bool(big.sum() <= 1 and np.all(np.abs(np.abs(s[big]) - 1) < 0.3))
