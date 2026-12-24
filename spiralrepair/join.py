"""Joins the sheets of overlapping windows (heights) into one unroll. The windows must already share one winding numbering: solve them one after
the other, each with the numbers of its neighbour (`neighbour` and `borrowed_rays` in the job file).
In an overlap the two radii of a winding are blended where they are less than 6 voxels apart (a third of the sheet spacing = the same sheet);
elsewhere the lower window is used below the middle, the upper one above. The support (votes behind each place) is joined in the same way.
"""

import json
import numpy as np
from .sheets import load


def join(files, near=6.0, edge=60):
    M = [load(f) for f in files]
    M.sort(key=lambda m: int(m["z0"]))
    dz, nt, sense = (int(M[0][k]) for k in ("dz", "nt", "sense"))
    assert all(int(m["dz"]) == dz and int(m["nt"]) == nt for m in M)
    z0 = min(int(m["z0"]) for m in M)
    z1 = max(int(m["z0"]) + (m["r"].shape[1] - 1) * dz for m in M)
    k0 = min(int(m["kmin"]) for m in M)
    k1 = max(int(m["kmin"]) + len(m["r"]) - 1 for m in M)
    R = np.full((k1 - k0 + 1, (z1 - z0) // dz + 1, nt), np.nan, np.float32)
    votes = np.zeros(R.shape, np.float16) if all("sup" in m for m in M) else None
    end = None
    report = []
    for m in M:  # from the lowest window upwards
        r = m.pop("r")
        a = (int(m["z0"]) - z0) // dz
        k = int(m["kmin"]) - k0
        n = r.shape[1]
        T = R[k : k + len(r)]
        v = votes[k : k + len(r)] if votes is not None else None
        if end is None:
            T[:, a : a + n] = r
            if v is not None:
                v[:, a : a + n] = m.pop("sup")
            end = a + n
            continue
        ov = end - a
        assert ov > 2 * edge // dz, "no overlap"
        u = np.clip((np.arange(ov) * dz - edge) / ((ov - 1) * dz - 2 * edge), 0, 1)
        w = (u * u * (3 - 2 * u))[None, :, None].astype(np.float32)
        lo, hi = T[:, a:end].copy(), r[:, :ov]
        both = np.isfinite(lo) & np.isfinite(hi)
        d = np.abs(hi - lo)
        same = both & (d < near)
        mid = np.arange(ov) >= ov // 2
        mix = np.where(mid[None, :, None], hi, lo)
        T[:, a:end] = np.where(same, lo * (1 - w) + hi * w, mix)
        T[:, end : a + n] = r[:, ov:]
        if v is not None:
            q = m.pop("sup")
            x = v[:, a:end].copy()
            v[:, a:end] = np.where(same, x * (1 - w) + q[:, :ov] * w, np.where(mid[None, :, None], q[:, :ov], x))
            v[:, end : a + n] = q[:, ov:]
        end = a + n
        report.append(
            dict(
                heights=[int(m["z0"]), int(m["z0"]) + (ov - 1) * dz],
                same_sheet=round(float(same.sum() / max(1, both.sum())), 3),
                median_gap=round(float(np.median(d[both])), 2),
            )
        )
        print("   overlap", json.dumps(report[-1]), flush=True)
    o = dict(r=R, kmin=k0, sense=sense, nt=nt, dz=dz, z0=z0)
    if votes is not None:
        o["sup"] = votes
    return o, report
