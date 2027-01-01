"""read_model.py for the team's first winding surface model, atlas_joint_192_v4_step9000.pt from
https://huggingface.co/scrollprize/winding_surface_model

python read_model_v1.py CHECKPOINT OUT.csv.gz --villa PATH [the other options of read_model.py]

That model is built differently from v2 and v3, so two functions are replaced: how it is loaded and how its winding phase is
taken from a cube.  A third kind of model needs the same two.  It takes 9 GB of graphics memory.
"""

import os
import sys
import types

import numpy as np

import read_model


def load_model(path, villa):
    """villa's own loader (legacy/winding_surface_v4); the file is opened without running code from it"""
    import torch

    src = os.path.join(villa, "vesuvius", "src")
    sys.path[:0] = [src, os.path.join(villa, "dinovol")]
    for name in ("vesuvius", "vesuvius.neural_tracing", "vesuvius.neural_tracing.winding_models"):  # skips the packages' own imports
        module = types.ModuleType(name)
        module.__path__ = [os.path.join(src, *name.split("."))]
        sys.modules.setdefault(name, module)
    from vesuvius.neural_tracing.winding_models.legacy.winding_surface_v4 import patch_grow

    load = torch.load
    torch.load = lambda *args, **kw: load(*args, **{**kw, "weights_only": True})
    try:
        model = patch_grow.load_surface_model(path, device="cuda" if torch.cuda.is_available() else "cpu")
    finally:
        torch.load = load
    if torch.cuda.is_available():
        model.enable_channels_last_3d()
    return model


def phase_of(model, cube, factor=1.0):
    """winding phase of one cube, averaged to a grid of half the resolution, in windings"""
    import torch

    x = torch.from_numpy(cube).to(next(model.parameters()).device)
    x = read_model.zoomed(x, factor) if factor != 1 else x
    with torch.no_grad(), torch.autocast(x.device.type, torch.bfloat16, enabled=x.is_cuda):
        phase = model.encode_cube(x[None])["phase"]
    return torch.nn.functional.avg_pool3d(phase.float(), 2)[0, 0].cpu().numpy().astype(np.float32)


if __name__ == "__main__":
    read_model.load_model, read_model.phase_of = load_model, phase_of
    read_model.main()
