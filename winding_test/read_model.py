"""Let a winding surface model count the windings on the test stretches.

python read_model.py CHECKPOINT OUT.csv.gz --villa PATH [--scroll NAME] [--layer Z] [--voxel UM] [--cache FOLDER]

--villa    a checkout of https://github.com/ScrollPrize/villa (its model class is used, nothing is copied from it)
--scroll   only this scroll; --layer: only this layer (column 'layer' of lines.csv.gz); more than one: repeat the option
--voxel    voxel size in um the model was trained on: cubes of other scans are zoomed to it (the team's v3: leave it out)
--cache    keep the fetched pieces of the scans here (about 90 GB for everything)

Run it with the Python of villa's own environment (in villa/vesuvius: uv sync --extra models --no-install-package volume-cartographer),
the model needs villa's vc_reader.
The scans are read from the public server.  Every layer is cut into cubes of 192 voxels, one every 144 voxels.  A line has 384
samples, 9.596 um apart.  Each step from one sample to the next is taken inside one cube, the steps are added up, and the count
of a stretch is the difference between its two ends.  Then: python score.py OUT.csv.gz
"""

import argparse
import csv
import gzip
import importlib
import itertools
import json
import os
import sys
import time
from collections import OrderedDict
from concurrent.futures import ThreadPoolExecutor

import numcodecs
import numpy as np
import urllib3
from scipy import ndimage

from score import HERE, number, table

EDGE, STRIDE, MARGIN, SAMPLES = 192, 144, 24, 384
SERVER = "https://vesuvius-challenge-open-data.s3.us-east-1.amazonaws.com/"
SCANS = {
    "PHerc0172": (SERVER + "PHerc0172/volumes/20241024131838-7.910um-53keV-masked.zarr/0/", 7.91),
    "PHerc0343P": (SERVER + "PHerc0343P/volumes/20250521134555-8.640um-1.2m-116keV-masked.zarr/0/", 8.64),
    "PHercParis4": ("https://data.aws.ash2txt.org/samples/PHercParis4/volumes/20230205180739-7.910um-54keV-masked.zarr/0/", 7.91),
}


class Scan:
    """cubes of a public scan, zero outside of it"""

    def __init__(self, url, cache=None, threads=24, keep=300):
        self.url, self.cache, self.keep, self.have = url, cache, keep, OrderedDict()
        self.net = urllib3.PoolManager(maxsize=threads, block=True, timeout=60, retries=urllib3.Retry(8, backoff_factor=0.5))
        self.work = ThreadPoolExecutor(threads)
        info = json.loads(self.fetch(".zarray"))
        self.side, self.shape, self.sep = info["chunks"][0], info["shape"], info.get("dimension_separator", ".")
        self.codec = numcodecs.get_codec(info["compressor"]) if info["compressor"] else None

    def fetch(self, name):
        path = os.path.join(self.cache, name.replace("/", "_")) if self.cache else None
        if path and os.path.exists(path):
            with open(path, "rb") as f:
                return f.read()
        answer = self.net.request("GET", self.url + name)
        if answer.status in (403, 404):
            return None
        if answer.status != 200:
            raise RuntimeError(f"{self.url + name}: {answer.status}")
        if path:
            os.makedirs(self.cache, exist_ok=True)
            with open(path + ".part", "wb") as f:
                f.write(answer.data)
            os.replace(path + ".part", path)
        return answer.data

    def piece(self, key):
        data = self.fetch(self.sep.join(map(str, key)))
        if data is None:
            return None
        return np.frombuffer(self.codec.decode(data) if self.codec else data, np.uint8).reshape((self.side,) * 3)

    def cube(self, corner):
        s, out = self.side, np.zeros((EDGE,) * 3, np.uint8)
        lo, hi = np.maximum(corner, 0), np.minimum(np.add(corner, EDGE), self.shape)
        if (hi <= lo).any():
            return out
        keys = list(itertools.product(*(range(p // s, (q - 1) // s + 1) for p, q in zip(lo.tolist(), hi.tolist()))))
        new = [k for k in keys if k not in self.have]
        self.have.update(zip(new, self.work.map(self.piece, new)))
        for k in keys:
            self.have.move_to_end(k)
            if self.have[k] is None:
                continue
            a = np.multiply(k, s)
            l, h = np.maximum(lo, a), np.minimum(hi, a + s)
            out[tuple(slice(p, q) for p, q in zip(l - corner, h - corner))] = self.have[k][tuple(slice(p, q) for p, q in zip(l - a, h - a))]
        while len(self.have) > self.keep:
            self.have.popitem(last=False)
        return out


def load_model(path, villa):
    """the team's winding surface model v2 or v3; change this function and phase_of() for another kind of model"""
    import types

    import torch

    src = os.path.join(villa, "vesuvius", "src")
    sys.path[:0] = [src, os.path.join(villa, "dinovol")]
    for name in ("vesuvius", "vesuvius.neural_tracing", "vesuvius.neural_tracing.winding_models"):  # skips the packages' own imports
        module = types.ModuleType(name)
        module.__path__ = [os.path.join(src, *name.split("."))]
        sys.modules.setdefault(name, module)
    where = "vesuvius.neural_tracing.winding_models."  # villa renamed the folder on 31 December 2026, both names work here
    new = os.path.isdir(os.path.join(src, *where.split("."), "wsm"))
    atlas = importlib.import_module(where + ("wsm" if new else "atlas_surface") + ".model")

    normalize = atlas.normalize_ct  # on the processor, so that a vc_reader built without CUDA works too
    atlas.normalize_ct = lambda ct, *args, **kw: normalize(ct.cpu(), *args, **kw).to(ct.device)

    saved = torch.load(path, map_location="cpu", weights_only=True)
    cfg = saved.get("cfg", {})
    if cfg.get("coarse_pyramid_2x"):
        sys.exit("This checkpoint (v4 or later) also needs a wider view of the scan around every cube: take read_model_v4.py")
    kind = {k: v(cfg.get(k, d)) for k, v, d in (("pooled_phasor_grid", int, 0), ("pooled_phasor_max_turns", float, 0.55), ("ct_norm", str, "zscore"))}
    if not new:
        kind.update(vit_attention_mode=str(cfg.get("vit_attention_mode", "full")), decoder_96_only=bool(cfg.get("decoder_96_only", False)))
    model = atlas.AtlasV9Model(init_backbone="none", **kind)
    weights = saved.get("ema_model") or saved.get("model", saved)
    model.load_state_dict({k.replace("_orig_mod.", "").replace("module.", ""): v for k, v in weights.items()})
    model = model.eval().to("cuda" if torch.cuda.is_available() else "cpu")
    if torch.cuda.is_available() and cfg.get("channels_last_3d", True):
        model.enable_channels_last_3d()  # as villa's own infer_volume.py does; without it one cube needs over 9 GB
    return model


def zoomed(x, factor):
    """the cube around the same centre with voxels that are factor times finer; zero stays zero"""
    import torch
    import torch.nn.functional as F

    x = x[None, None].float()
    i = (torch.arange(EDGE, device=x.device) - (EDGE - 1) / 2) / factor
    grid = (torch.stack(torch.meshgrid(i, i, i, indexing="ij"), -1).flip(-1) / ((EDGE - 1) / 2))[None]
    inside = F.grid_sample((x > 0).float(), grid, align_corners=True)
    y = F.grid_sample(x, grid, align_corners=True)
    return torch.where(inside > 0.999, y.clamp(min=1), torch.zeros_like(y))[0, 0]


def phase_of(model, cube, factor=1.0):
    """winding phase of one cube on a grid of half the resolution, in windings"""
    import torch

    x = torch.from_numpy(cube).to(next(model.parameters()).device)
    x = zoomed(x, factor) if factor != 1 else x
    with torch.no_grad(), torch.autocast(x.device.type, torch.bfloat16, enabled=x.is_cuda):  # most processors are slow with it
        out = model(x[None, None])
    return (out["base_96"].float() + out["phasor_delta_96"].float())[0, 0].cpu().numpy()


def samples(phase, corner, start, step, factor=1.0):
    """line, sample, phase and 'in the inner box' for every sample of the lines that this cube can read"""
    end = start + (SAMPLES - 1) * step
    near = np.flatnonzero(((np.maximum(start, end) >= corner) & (np.minimum(start, end) <= corner + EDGE - 1)).all(1))
    p = start[near, None] + np.arange(SAMPLES)[None, :, None] * step[near, None] - corner
    line, t = np.nonzero(((p >= 0) & (p <= EDGE - 1)).all(2))
    p = p[line, t]
    q = (p - (EDGE - 1) / 2) * factor + (EDGE - 1) / 2
    ok = ((q >= 0) & (q <= EDGE - 1)).all(1)
    value = ndimage.map_coordinates(phase, ((q[ok] - 0.5) / 2).T, order=1, mode="nearest")
    return near[line[ok]], t[ok], value, ((p[ok] >= MARGIN) & (p[ok] < MARGIN + STRIDE)).all(1)


def joined(parts, lines):
    """phase along every line: each step inside one cube, best the cube that holds both samples in its inner box"""
    line, cube, t, value, inner = (np.concatenate([p[i] for p in parts]) for i in range(5))
    order = np.lexsort((t, cube, line))
    line, cube, t, value, inner = line[order], cube[order], t[order], value[order], inner[order]
    k = np.flatnonzero((line[1:] == line[:-1]) & (cube[1:] == cube[:-1]) & (t[1:] == t[:-1] + 1))
    d = value[k + 1] - value[k]
    _, i = np.unique(line[k].astype(np.int64) * 100000 + cube[k], return_inverse=True)
    d = d * np.sign(np.bincount(i, d))[i]  # the sign of the phase is free in every cube: let it rise along the line
    k, d = (v[np.argsort(inner[k].astype(int) + inner[k + 1], kind="stable")] for v in (k, d))
    steps = np.zeros((lines, SAMPLES), np.float32)
    steps[line[k], t[k] + 1] = d
    total = np.cumsum(steps, 1)
    return total * np.sign(total[:, -1:])


def at(phase, line, t):
    i = np.floor(t).astype(int)
    return phase[line, np.clip(i, 0, SAMPLES - 2)] * (1 - (t - i)) + phase[line, np.clip(i + 1, 0, SAMPLES - 1)] * (t - i)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("checkpoint")
    p.add_argument("out")
    p.add_argument("--villa", required=True)
    p.add_argument("--scroll", action="append")
    p.add_argument("--layer", action="append", type=int)
    p.add_argument("--voxel", type=float)
    p.add_argument("--cache")
    a = p.parse_args()
    lines, st = table(os.path.join(HERE, "lines.csv.gz")), table(os.path.join(HERE, "stretches.csv.gz"))
    start = np.stack([number(lines[c]) for c in ("z0", "y0", "x0")], 1)
    step = np.stack([number(lines[c]) for c in ("dz", "dy", "dx")], 1)
    row = {int(v): i for i, v in enumerate(lines["line"])}
    of = np.array([row[int(v)] for v in st["line"]])
    groups = np.array([f"{s} {q} {z}" for s, q, z in zip(lines["scroll"], lines["part"], lines["layer"])])
    count, model, t0 = np.full(len(of), np.nan), load_model(a.checkpoint, a.villa), time.time()
    for g in dict.fromkeys(groups):
        mine = np.flatnonzero(groups == g)
        scroll, layer = lines["scroll"][mine[0]], int(lines["layer"][mine[0]])
        if (a.scroll and scroll not in a.scroll) or (a.layer and layer not in a.layer):
            continue
        url, um = SCANS[scroll]
        scan = Scan(url, os.path.join(a.cache, scroll) if a.cache else None)
        points = start[mine][:, None] + np.arange(SAMPLES)[None, :, None] * step[mine][:, None]
        parts, factor = [], um / a.voxel if a.voxel and abs(um / a.voxel - 1) > 0.005 else 1.0
        for i, c in enumerate(np.unique((points // STRIDE).astype(int).reshape(-1, 3), axis=0)):
            corner = c * STRIDE - MARGIN
            cube = scan.cube(corner)
            if cube.any():
                line, t, value, inner = samples(phase_of(model, cube, factor), corner, start[mine], step[mine], factor)
                parts.append((line, np.full(len(line), i), t, value, inner))
        phase = joined(parts, len(mine))
        k = np.flatnonzero(groups[of] == g)
        i = np.searchsorted(mine, of[k])
        count[k] = at(phase, i, number(st["end"][k])) - at(phase, i, number(st["start"][k]))
        print(f"{time.time() - t0:6.0f} s  {g}: {len(parts)} cubes, {len(mine)} lines, {len(k)} stretches", flush=True)
    with gzip.open(a.out, "wt", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["line", "count"])
        w.writerows([n, "" if np.isnan(c) else f"{c:.5f}"] for n, c in zip(st["line"], count))


if __name__ == "__main__":
    main()
