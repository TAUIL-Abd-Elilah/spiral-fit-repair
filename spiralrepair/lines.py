"""The solved windings as winding annotations in VC3D's own format: lines from the core outwards with one point on every sheet and the number of
its winding. VC3D shows them on the CT, a person can correct them, and villa's spiral fit takes them as relative winding annotations.
"""

import json
import numpy as np
from .sheets import axis


def write(job, U, m, path, height=150.0, angle=6.0, support=0.05, least=12):
    """m: the corrected sheets. One line every `height` fit voxels and `angle` degrees, points only where evidence stands behind the sheet."""
    r, sup = m["r"], m["sup"]
    kmin, z0, dz, nt = (int(m[k]) for k in ("kmin", "z0", "dz", "nt"))
    full = 2.0**job.level  # points are written in voxels of the full-resolution scan
    rows = np.arange(int(75 / dz), r.shape[1] - 5, max(1, round(height / dz)))
    columns = np.arange(round(nt * angle / 720), nt, round(nt * angle / 360))
    C, n = {}, 0
    for i in rows:
        z = float(z0 + i * dz)
        ax, ay = (float(v[0]) for v in axis(U, np.array([z])))
        for j in columns:
            a = -np.pi + (j + 0.5) * 2 * np.pi / nt
            ok = np.flatnonzero(np.isfinite(r[:, i, j]) & (sup[:, i, j] >= support))
            if len(ok) < least:
                continue
            points = {}
            for k in ok:
                n += 1
                p = ax + r[k, i, j] * np.cos(a), ay + r[k, i, j] * np.sin(a), z
                points[str(n)] = dict(p=[round(float(v) * full, 2) for v in p], wind_a=float(k + kmin), creation_time=0)
            C[str(len(C) + 1)] = dict(
                name=f"solved_z{round(z * full):06d}_{round(np.degrees(a)) % 360:03d}",
                points=points,
                color=[1.0, 0.0, 0.0],
                metadata=dict(winding_is_absolute=False),
            )
    json.dump(dict(vc_pointcollections_json_version="1", collections=C), open(path, "w"))
    return len(C), n
