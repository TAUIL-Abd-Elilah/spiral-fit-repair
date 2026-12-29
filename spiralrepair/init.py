"""The job file for a finished villa fit. Nearly everything it needs stands in the checkpoint."""

import json
import re
import urllib.request
from pathlib import Path
import numpy as np
from .geometry import axis, load_rays, umbilicus

BUCKET = "https://vesuvius-challenge-open-data.s3.us-east-1.amazonaws.com/"


def scan_url(scroll, uuid):
    """the scan of the fit in the public bucket, the masked version if there is one"""
    q = f"{BUCKET}?list-type=2&delimiter=/&prefix={scroll}/volumes/{uuid}-"
    t = urllib.request.urlopen(q, timeout=60).read().decode()
    v = sorted(set(re.findall(r"<Prefix>([^<]+\.zarr)/</Prefix>", t)), key=lambda f: ("masked" not in f, len(f)))
    assert v, f"no scan {uuid} of {scroll} in the public bucket: name it with --ct"
    return BUCKET + v[0]


def made_by_hand(manifest):
    """how many patches, fibres and point collections a fit was made with, from villa's own list of inputs"""
    kinds = {"patches": "surface", "fibres": "fiber", "point collections": "point_collection"}
    s = manifest.get("object_store", {}).get("selection", {})
    return {k: int(s.get(v, {}).get("count") or 0) for k, v in kinds.items()}


def job_of_fit(checkpoint, tracks, villa, ct=None, scroll=None, fibres=None):
    """checkpoint = checkpoint_fitted.ckpt of the fit, tracks = output of extract_surface_tracks.py, villa = villa checkout"""
    import torch
    from .evidence import has_tracks

    assert Path(checkpoint).is_file(), f"no checkpoint at {checkpoint}"
    assert has_tracks(tracks), f"no surface tracks at {tracks}"
    assert (Path(villa) / "spiral-fitting").is_dir(), f"no villa checkout at {villa}: the folder spiral-fitting is not in it"
    c = torch.load(checkpoint, map_location="cpu", weights_only=False, mmap=True)
    m, cfg = c.get("input_manifest"), c.get("cfg")
    assert m and cfg, "this checkpoint does not name its inputs: write the job file by hand, see docs/inputs.md"
    f = Path(m.get("provenance", {}).get("input_manifest", ""))
    d = json.load(open(f)) if f.is_file() else {}
    u = d.get("umbilicus")
    assert not isinstance(u, dict) or u.get("coordinate_scale", 1) == 1, "the umbilicus must be in level-0 voxels"
    assert m.get("winding_inference"), "this fit did not use a winding-inference store; the repair needs one"
    scroll = scroll or d.get("scroll", {}).get("name")
    assert scroll, "name the scroll with --scroll, for example --scroll PHerc0139"
    level, uuid = int(cfg.get("fit_volume_level", 2)), str(m["volume_uuid"])
    ct = ct or f"{scan_url(scroll, uuid)}/{level}"
    U, st = umbilicus(m["umbilicus"], level), load_rays(m["winding_inference"])
    X = st["o"][np.repeat(np.arange(len(st["o"])), np.diff(st["off"]))]
    X = X + st["t"][:, None] * np.repeat(st["s"], np.diff(st["off"]), 0)
    ax, ay = axis(U, X[:, 2])
    r = np.percentile(np.hypot(X[:, 0] - ax, X[:, 1] - ay), 99.99)
    z = [int(c["z_begin"]), int(c["z_end"])]
    p = lambda v: str(v) if str(v).startswith("http") else Path(v).resolve().as_posix()
    j = dict(
        name=f"{scroll}_z{z[0]:05d}",
        z=z,
        sense=1 if c["spiral_outward_sense"] == "CW" else -1,
        fit_volume_level=level,
        umbilicus=p(m["umbilicus"]),
        rays=p(m["winding_inference"]),
        tracks=p(tracks),
        checkpoint=p(checkpoint),
        ct=p(ct),
        rmax=int(np.ceil((r + 100) / 50) * 50),
        villa=p(villa),
        work=f"work/{scroll}_z{z[0]:05d}",
        volume=dict(
            scroll=scroll,
            volume=Path(p(ct)).parent.name.removesuffix(".zarr"),
            voxel_um=d.get("scroll", {}).get("voxel_size_um"),
            z_top_to_bottom=bool(c.get("z_direction_is_top_to_bottom")),
        ),
    )
    if fibres:
        j["fibres"] = p(fibres)
    hand = {k: n for k, n in made_by_hand(m).items() if n}
    if hand:
        j["made_by_hand"] = hand
    return j
