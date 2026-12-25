"""Winding of a finished villa spiral fit at given points. Runs inside villa's spiral-fitting environment, started by spiral.py:
python readfit.py VILLA SITE|- GPU_FRACTION CHECKPOINT UMBILICUS POINTS.npy OUT.npy
The result is a continuous winding number, cut at scroll angle -pi / +pi like the solver's numbers, free up to one constant.
"""

import json
import os
import sys

villa, site, frac, ck, umb, fi, fo = sys.argv[1:8]
sys.path.insert(0, os.path.join(villa, "spiral-fitting"))
if site != "-":
    sys.path.insert(0, site)
import numpy as np
import torch

torch.cuda.is_available() and torch.cuda.set_per_process_memory_fraction(float(frac))
import find_inconsistent_windings as fw
import fit_spiral as fs
from sample_spiral import get_theta_and_radii

try:
    C = torch.load(ck, map_location="cpu", weights_only=True)
except (
    Exception
):  # checkpoints straight from fit_spiral.py hold other Python objects as well; load only your own that way
    C = torch.load(ck, map_location="cpu", weights_only=False)
cfg = fs.Config().as_dict()
cfg.update({k: v for k, v in C["cfg"].items() if k in cfg})
z0, z1 = int(C["z_begin"]), int(C["z_end"])
lev = 2 ** int(cfg["fit_volume_level"])
U = np.array(sorted([(p["z"], p["y"], p["x"]) for p in json.load(open(umb))["control_points"]]), float) / lev


class Context:  # the two facts villa's build_transform needs
    spiral_outward_sense = C.get("spiral_outward_sense")

    def umbilicus_z_to_yx(self):
        return lambda z: np.stack([np.interp(z, U[:, 0], U[:, 1]), np.interp(z, U[:, 0], U[:, 2])], -1)


T, dr = fw.build_transform(C, cfg, Context(), z0, z1)


def polar(x):  # points z, y, x -> angle, radius / spacing, shifted radius / spacing in the straightened spiral
    o = []
    with torch.no_grad():
        for i in range(0, len(x), 200000):
            s = T(torch.from_numpy(x[i : i + 200000].astype(np.float32)).to(dr.device))
            t, r, sh = get_theta_and_radii(s[..., 1:], dr)
            o.append(torch.stack([t, r / dr, sh / dr], -1).double().cpu().numpy())
    return np.concatenate(o)


x = np.load(fi).astype(float)[:, ::-1]
P = polar(x)
a = np.arctan2(x[:, 1] - np.interp(x[:, 0], U[:, 0], U[:, 1]), x[:, 2] - np.interp(x[:, 0], U[:, 0], U[:, 2]))
tw = 2 * np.pi
th = P[:, 0]
g = np.random.default_rng(0).integers(0, len(x), 200000)
d = P[g, 1] - P[g, 2]
f = (th[g] % tw) / tw
s = (
    1 if np.abs(d - f).mean() < np.abs(d + f).mean() else -1
)  # does the radius grow or shrink with the angle of the straightened spiral?
# villa mirrors the scroll when its windings run the other way (sense -1): the angle of the straightened spiral then falls while the scroll angle grows
o = 1 if np.abs(np.exp(1j * (th - a)).mean()) >= np.abs(np.exp(1j * (th + a)).mean()) else -1
D = (th - o * a + np.pi) % tw - np.pi
med = np.angle(np.exp(1j * D).mean())
thu = o * a + med + ((th - o * a - med + np.pi) % tw - np.pi)
np.save(fo, (P[:, 1] - s * thu / tw).astype(np.float32))
