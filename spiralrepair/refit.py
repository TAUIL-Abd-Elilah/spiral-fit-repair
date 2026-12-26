"""The solved windings as inputs of villa's own spiral fit. A second fit with them finds the lost windings by itself, with villa's code unchanged:

rays/                 the rays of the winding model, every crossing with its solved number
winding_lines.json    lines across the sheets with the solved numbers (relative winding annotations, see lines.py)
settings.json         the settings of the fit that go with the rays, by their names in villa's config
settings_lines.json   two more settings, only for a fit that gets the lines too
"""

import hashlib
import json
import pickle
from pathlib import Path
import numpy as np
from .geometry import TW, axis, load_rays, ray_turns, umbilicus

ARRAYS = ("ray_origin_zyx", "ray_step_zyx", "crossing_offsets", "crossing_t", "crossing_level", "seed_winding")
OUTER_GAP = 8.0  # windings between the outermost sheets that are found and the outer shell: 5 to 10 on the windows of PHerc1451 and PHerc0139
LINES_PER_STEP, LINE_WEIGHT, REFERENCE_SLICES = 100, 20.0, 9500  # villa multiplies its counts per step by slices / 9500


def raw(folder):
    """a ray store as it is on disk: manifest and arrays, shards put together"""
    d = Path(folder)
    m = json.loads((d / "manifest.json").read_text())
    a = {k: [np.load(d / s["name"] / f"{k}.npy") for s in m["shards"]] for k in ARRAYS}
    n = np.concatenate([np.diff(q) for q in a.pop("crossing_offsets")])
    a = {k: np.concatenate(v) for k, v in a.items()}
    a["crossing_offsets"] = np.r_[0, np.cumsum(n)].astype(np.int64)
    return m, a


def store(folder, arrays, head):
    """writes a ray store with the manifest and the checksums that villa asks for"""
    f = Path(folder) / "shard_00000"
    f.mkdir(parents=True, exist_ok=True)
    A = {}
    for k in ARRAYS:
        v = np.ascontiguousarray(arrays[k])
        np.save(f / f"{k}.npy", v, allow_pickle=False)
        b = (f / f"{k}.npy").read_bytes()
        A[k] = dict(
            file=f"{k}.npy", shape=list(v.shape), dtype=v.dtype.str, bytes=len(b), sha256=hashlib.sha256(b).hexdigest()
        )
    n = np.diff(arrays["crossing_offsets"])
    rays, crossings = int(len(n)), int(n.sum())
    per_ray = dict(min=int(n.min()), median=float(np.median(n)), max=int(n.max()))
    shard = dict(name=f.name, num_retained_rays=rays, num_crossings=crossings, arrays=A, crossings_per_ray=per_ray)
    m = dict(head, artifact_type="winding_inference_crossings", format_version=1, coordinate_order="zyx")
    m.update(coordinate_space="reference zarr scale-0 voxels", num_rays=rays, num_crossings=crossings, shards=[shard])
    m["fingerprint"] = hashlib.sha256(json.dumps(m, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    (Path(folder) / "manifest.json").write_text(json.dumps(m, indent=2, sort_keys=True) + "\n")


def rays(source, S, U, out, least=4):
    """the same rays and crossings with solved levels. Left out: crossings that are not connected to the main solution, rays that run inwards,
    rays with fewer than `least` crossings"""
    m, a = raw(source)
    n = np.diff(a["crossing_offsets"])
    r = np.repeat(np.arange(len(n)), n)
    pid = np.asarray(S["pid"])
    assert len(pid) == len(r), "the solution belongs to other rays"
    X = S["X"]
    ax, ay = axis(U, X[:, 2])
    rad = np.hypot(X[:, 0] - ax, X[:, 1] - ay)
    first = np.minimum(a["crossing_offsets"][:-1], len(r) - 1)  # a ray without crossings has no first one
    last = a["crossing_offsets"][1:] - 1
    inwards = (n > 1) & (rad[last] < rad[first])
    keep = (np.asarray(S["comp"])[pid] == S["big"]) & ~inwards[r]
    c = np.bincount(r[keep], minlength=len(n))
    good = c >= least
    keep &= good[r]
    new = (a["crossing_level"] + np.asarray(S["x"])[pid]).astype(np.int64)
    low = np.full(len(n), 1 << 30)
    np.minimum.at(low, r[keep], new[keep])
    new = new - np.where(good, low, 0)[r]
    q = {k: a[k][good] for k in ("ray_origin_zyx", "ray_step_zyx", "seed_winding")}
    q.update(crossing_offsets=np.r_[0, np.cumsum(c[good])].astype(np.int64), crossing_t=a["crossing_t"][keep])
    q["crossing_level"] = new[keep].astype(a["crossing_level"].dtype)
    own = ("shards", "fingerprint", "num_rays", "num_crossings", "elapsed_seconds", "export_workers", "rays_per_task")
    head = {k: v for k, v in m.items() if k not in own}
    head["producer"] = f"spiral-fit-repair refit, from {m.get('producer')}"
    store(out, q, head)
    return len(n), int(good.sum()), int(keep.sum())


def windings(S, th, U, sense, outermost=25, height=60.0, sectors=72):
    """How many windings lie between the centre and the outer shell, and their mean distance in fit voxels, from the solved numbers alone. No number of
    a fit is used, because a fit that was asked for too few windings also has the wrong number in its core. Three parts:
    core to outside     solved numbers of the outermost crossings at every height and angle, minus those 180 to 260 fit voxels from the centre
    inside the core     its radius divided by the distance of the sheets there
    outside             OUTER_GAP windings from the outermost crossings to the shell"""
    r, X, pid = S["r"], S["X"], np.asarray(S["pid"])
    ok = np.asarray(S["comp"])[pid] == S["big"]
    k = np.asarray(S["x"])[pid] + S["m"] + sense * th / TW  # grows evenly along the spiral, by one a turn
    ax, ay = axis(U, X[:, 2])
    rad = np.hypot(X[:, 0] - ax, X[:, 1] - ay)
    cell = ((X[:, 2] - X[:, 2].min()) // height).astype(int) * sectors
    cell += ((th + np.pi) / TW * sectors).astype(int) % sectors
    o = np.lexsort((-rad, cell))
    o = o[ok[o]]
    start = np.flatnonzero(np.r_[True, np.diff(cell[o]) > 0])
    o = o[np.arange(len(o)) - np.repeat(start, np.diff(np.r_[start, len(o)])) < outermost]
    j = np.flatnonzero((r[1:] == r[:-1]) & ok[1:] & ok[:-1])
    up, out, at = k[j + 1] - k[j], rad[j + 1] - rad[j], (rad[j + 1] + rad[j]) / 2
    apart = lambda q: out[q].sum() / up[q].sum()  # radial distance of the sheets
    core = ok & (rad > 180) & (rad < 260)
    assert core.sum() > 200, "too few crossings near the core to count the windings"
    inside = np.median(rad[core]) / apart((at > 180) & (at < 260))
    mean = lambda v: np.bincount(cell[o], v[o]) / np.maximum(np.bincount(cell[o]), 1)
    last, radius = mean(k), mean(rad)
    q = radius > 0
    n = int(np.round(np.median(last[q]) + OUTER_GAP - np.median(k[core]) + inside))
    return n, float(radius[q].mean() + OUTER_GAP * apart(at > np.percentile(rad[o], 25))) / n


def write_rays(job, U, S, out):
    """the rays with solved numbers and the settings that go with them: all that villa's fit needs"""
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    S = {**S, **dict(zip(("r", "X", "th", "m"), ray_turns(load_rays(job.rays), U, job.sense)))}
    before, after, crossings = rays(job.rays, S, U, out / "rays")
    n, spacing = windings(S, S["th"], U, job.sense)
    d = dict(
        shell_outer_winding_idx=n,
        model_gap_expander_num_windings=n,
        model_gap_expander_capacity_windings=n + 8,
        model_initial_dr_per_winding=round(spacing, 2),
    )
    json.dump(d, open(out / "settings.json", "w"), indent=1)
    return f"{after} of {before} rays with {crossings} crossings; {n} windings"


def before_fit(job, out):
    """The same without any villa fit: the solve reads only the rays, the surface tracks and the fibre traces"""
    from .problem import Problem

    f = job.path("solution_before_fit.pkl")
    if not f.exists():
        p = Problem(job)
        S = p.run()
        pickle.dump(dict(x=S["x"][: p.nr], comp=S["comp"][: p.nr], big=S["big"], pid=p.pid), open(f, "wb"), protocol=4)
    return write_rays(job, umbilicus(job.umbilicus, job.level), pickle.load(open(f, "rb")), out)


def write(job, U, m, out, height=150.0, angle=6.0):
    """after a fit and its repair: rays, settings, and lines from the corrected sheets m"""
    from . import lines

    text = write_rays(job, U, pickle.load(open(job.path("solution.pkl"), "rb")), out)
    n, points = lines.write(job, U, m, Path(out) / "winding_lines.json", height, angle)
    per_step = round(LINES_PER_STEP * REFERENCE_SLICES / (job.z[1] - job.z[0]))
    d = dict(loss_weight_unattached_pcl_radius=LINE_WEIGHT, sample_count_unattached_pcls_per_step=per_step)
    json.dump(d, open(Path(out) / "settings_lines.json", "w"), indent=1)
    return f"{text} (the fit had {asked_for(job)}); {n} lines with {points} points"


def asked_for(job):
    """how many windings the fit was given"""
    import torch

    c = torch.load(job.checkpoint, map_location="cpu", weights_only=False, mmap=True).get("cfg") or {}
    return c.get("shell_outer_winding_idx", "an unknown number")


def self_test():
    """two rays outwards and one inwards; the model has missed a sheet on the second ray, the solution has put it right"""
    import tempfile

    t = np.arange(6.0)
    o = np.array([[0, 0, 200], [10, 0, 200], [20, 0, 300]], np.float32)
    s = np.array([[0, 0, 20], [0, 0, 20], [0, 0, -20]], np.float32)
    a = dict(
        ray_origin_zyx=o,
        ray_step_zyx=s,
        crossing_offsets=np.array([0, 6, 12, 18]),
        crossing_t=np.tile(t, 3).astype(np.float32),
    )
    a.update(crossing_level=np.tile(t, 3).astype(np.int16), seed_winding=np.zeros(3, np.int16))
    pid = np.repeat(np.arange(6), 3)  # pieces of three crossings
    X = np.concatenate([o[i] + t[:, None] * s[i] for i in range(3)])[:, ::-1].astype(float)
    S = dict(x=np.array([7, 7, 7, 8, 7, 7]), comp=np.zeros(6, int), big=0, pid=pid, X=X)
    with tempfile.TemporaryDirectory() as d:
        store(Path(d) / "a", a, dict(producer="test"))
        n = rays(Path(d) / "a", S, np.array([[0.0, 0, 0], [100.0, 0, 0]]), Path(d) / "b")
        m, b = raw(Path(d) / "b")
    assert n == (3, 2, 12) and m["num_rays"] == 2, n
    assert b["crossing_level"].tolist() == [0, 1, 2, 3, 4, 5, 0, 1, 2, 4, 5, 6], b["crossing_level"]
    print("refit: rays with solved numbers written and read again")
