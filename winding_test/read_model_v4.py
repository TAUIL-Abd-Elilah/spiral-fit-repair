"""read_model.py for the team's winding surface model v4, winding_surface_model_v4.pt from
https://huggingface.co/scrollprize/winding_surface_model_v4

python read_model_v4.py CHECKPOINT OUT.csv.gz --villa PATH [the other options of read_model.py]

v4 looks at two cubes at once: the 192 voxels that v2 and v3 see, and around the same centre 384 voxels at half the resolution
(the next level of the public scan).  So three things are replaced: how a cube is fetched, how the model is loaded and how its
winding phase is taken.  It needs villa of 31 December 2026 or later.
"""

import os
import sys
import types

import numpy as np

import read_model
from read_model import EDGE

OneLevel = read_model.Scan  # below, read_model.Scan is replaced


class Pair:
    """a cube of the scan and the wide view around it"""

    def __init__(self, fine, wide):
        self.fine, self.wide = fine, wide

    def any(self):
        return self.fine.any()


class Scan(OneLevel):
    def __init__(self, url, cache=None, **kw):
        super().__init__(url, cache, **kw)
        self.half = OneLevel(url[:-2] + "1/", cache and cache + "_half", **kw)

    def cube(self, corner):
        fine = super().cube(corner)
        return Pair(fine, self.half.cube((np.asarray(corner) - EDGE // 2) // 2) if fine.any() else fine)


def load_model(path, villa):
    """villa's own model class; the file is opened without running code from it, villa's faster kernels (Linux only) stay off"""
    import torch

    src = os.path.join(villa, "vesuvius", "src")
    sys.path[:0] = [src, os.path.join(villa, "dinovol")]
    for name in ("vesuvius", "vesuvius.neural_tracing", "vesuvius.neural_tracing.winding_models"):  # skips the packages' own imports
        module = types.ModuleType(name)
        module.__path__ = [os.path.join(src, *name.split("."))]
        sys.modules.setdefault(name, module)
    from vesuvius.neural_tracing.winding_models.wsm import model as wsm

    normalize = wsm.normalize_ct  # on the processor, so that a vc_reader built without CUDA works too
    wsm.normalize_ct = lambda ct, *args, **kw: normalize(ct.cpu(), *args, **kw).to(ct.device)

    saved = torch.load(path, map_location="cpu", weights_only=True, mmap=True)
    off = {k: False for k in saved["cfg"] if "triton" in k or k in ("cuda_winograd", "compile_phasor", "checkpoint_save_attention")}
    cfg = {**saved["cfg"], **off, "checkpoint_save_projections": "none"}
    if not cfg.get("coarse_pyramid_2x"):
        sys.exit("This is not v4: use read_model.py")
    model = wsm.build_v9_model(cfg, init_backbone="none", grad_checkpointing=False)
    model.load_state_dict(saved["ema_model"], strict=True)
    model = model.eval().to("cuda" if torch.cuda.is_available() else "cpu")
    if torch.cuda.is_available():
        model.enable_channels_last_3d()
    return model


def phase_of(model, cube, factor=1.0):
    """the model's final winding phase, averaged to a grid of half the resolution, in windings"""
    import torch

    device = next(model.parameters()).device
    fine, wide = (torch.from_numpy(np.ascontiguousarray(c)).to(device) for c in (cube.fine, cube.wide))
    if factor != 1:
        fine, wide = (read_model.zoomed(c, factor) for c in (fine, wide))
    with torch.no_grad(), torch.autocast(device.type, torch.bfloat16, enabled=device.type == "cuda"):
        out = model(fine[None, None], context_ct=wide[None, None])
    return torch.nn.functional.avg_pool3d(out["phi_192"].float(), 2)[0, 0].cpu().numpy()


if __name__ == "__main__":
    read_model.Scan, read_model.load_model, read_model.phase_of = Scan, load_model, phase_of
    read_model.main()
