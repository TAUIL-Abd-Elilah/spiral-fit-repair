"""The spiral fit as a winding field."""

import os
import subprocess
import sys
from pathlib import Path
import numpy as np
from .geometry import TW, axis


def winding(job, X):
    """winding of the fit at points x y z (fit voxels)"""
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
