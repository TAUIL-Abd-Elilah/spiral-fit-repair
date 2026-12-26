"""One window of a scroll: its input files, its settings and its work folder, read from a small JSON file."""

import json
from pathlib import Path
import numpy as np

NEEDED = ("name", "z", "sense", "umbilicus", "rays", "tracks", "work")
OF_A_FIT = ("checkpoint", "ct", "villa")  # not needed for the command `rays`


class Job:
    def __init__(s, file):
        d = json.load(open(file))
        miss = [k for k in NEEDED if k not in d]
        assert not miss, f"{file}: missing {miss}"
        base = Path(file).resolve().parent
        p = lambda v: v if v is None or str(v).startswith("http") else str((base / v).resolve())
        s.name, s.z, s.sense = d["name"], tuple(d["z"]), int(d["sense"])
        s.umbilicus, s.rays, s.tracks = (p(d[k]) for k in ("umbilicus", "rays", "tracks"))
        s.checkpoint, s.ct, s.villa = (p(d.get(k)) for k in OF_A_FIT)
        s.site = p(d.get("site"))
        s.fit_grid = p(d.get("fit_grid"))  # instead of checkpoint and villa
        s.fibres = p(d.get("fibres"))
        s.level = int(d.get("fit_volume_level", 2))  # as in the fit: 2 for a 2.4 um scan, 0 for a 9 um scan
        s.work = Path(p(d["work"]))
        s.work.mkdir(parents=True, exist_ok=True)
        s.rmax = float(d.get("rmax", 2060))
        s.weights = d.get("weights", {})
        s.neighbour = p(d.get("neighbour"))
        s.borrowed = p(d.get("borrowed_rays"))
        s.lent = p(d.get("lent_rays"))
        s.papyrus = d.get("papyrus_threshold")
        s.profile = p(d.get("sheet_profile"))
        s.largest = int(d.get("largest_correction", 0))  # windings; 0 = 2, or 6 or 12 when the fit is far off
        s.gpu = float(d.get("gpu_memory_fraction", 0.25))
        s.info = d.get("volume", {})
        assert s.sense in (1, -1)

    def path(s, name):
        return s.work / name

    def cache(s, name, make=None):
        """arrays kept in the work folder as NAME.npz; made with `make` when they are not there yet"""
        f = s.path(name + ".npz")
        if not f.exists():
            t = s.path(name + ".part.npz")
            np.savez(t, **make())
            t.replace(f)
        return {k: v for k, v in np.load(f).items()}
