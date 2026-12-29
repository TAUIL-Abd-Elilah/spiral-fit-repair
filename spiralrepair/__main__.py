"""python -m spiralrepair COMMAND ...

init CHECKPOINT TRACKS VILLA JOB.json     write the job file of a finished villa fit
    --ct URL_OR_FOLDER --scroll NAME --fibres FIBRES.npz     when they cannot be read from the fit
run JOB.json                 solve, build the corrected sheets, snap them onto the papyrus, write flat tifxyz segments and a picture of each
    --only solve|sheets|snap|export     one step (each step also starts by itself when its input is missing)
    --with-fit               also make the sheets of the fit as it is (for comparison)
    --slices                 segments as version 1.2 wrote them: every row one slice, every column one scroll angle (the papyrus stands slanted)
join OUT.npz A.npz B.npz ..  one unroll from overlapping windows
export JOB.json SHEETS.npz OUT_DIR [--support CORRECTED.npz] [--slices]
flatten SEGMENTS OUT         tifxyz segments of any tool on a flat grid: points one step apart, rows and columns at right angles; the surface stays
pictures SEGMENTS OUT --ct URL_OR_FOLDER/LEVEL     one flat picture of the papyrus per segment
    --pixel 16               size of a pixel in voxels of level 0
lines JOB.json OUT.json      the solved windings as winding annotations for VC3D and for villa's fit
    --height 150 --angle 6   one line every 150 fit voxels and 6 degrees
direction JOB.json           which way the scroll is wound, CW or ACW, from rays and tracks alone: villa's fit has to be told (1 to 4 minutes)
rays JOB.json OUT_DIR        before any fit: the winding-model rays with solved numbers and the settings to go with them, for villa's own fit
refit JOB.json OUT_DIR       the same after a fit and its repair, and the solved windings as lines for the fit's object store
layers SEGMENT OUT.zarr --ct URL_OR_FOLDER/LEVEL     the layers of the scan around a segment, for villa's ink programs
    --layers 28              number of layers, one voxel apart, the sheet in the middle
    --part ROW COL ROWS COLS     only this part, in pixels (one pixel per voxel of that level)
    --inward                 first layer outside, last layer inside (without it: the other way round)
cube SEGMENTS OUT Z Y X      a cube of the scan with the winding number of every sheet in it; Z Y X: its first voxel
    --size 512 --level 2     edge in voxels, and the level of the scan these voxels belong to
    --other DIR FACTOR       another unroll: labels.tif then keeps only sheets that all others follow too (several times if you like); FACTOR turns its voxels into voxels of level 0
    --axis UMBILICUS.json    the axis of the scroll, needed for a comparison
example [FOLDER]             the whole repair on a small piece of PHerc1451: one download, no villa, no graphics card
test                         self-test of the exact solver"""

import json
import pickle
import re
import sys
import time
import numpy as np
from .job import Job

COMMANDS = "init run join export flatten pictures lines rays refit layers cube direction example test".split()
NEEDS = dict(init=4, run=1, join=2, export=3, flatten=2, pictures=2, lines=2, rays=2, refit=2, layers=2, cube=5, direction=1)
t0 = time.time()
say = lambda *a: print(time.strftime("%H:%M:%S"), *a, f"({time.time() - t0:.0f} s)", flush=True)


def solve_step(job):
    from .problem import Problem
    from .spiral import can_read_fits, check_reading, villa_nodes, volume, winding

    f = job.path("solution.pkl")
    if f.exists():
        return
    can_read_fits(job)
    p = Problem(job)
    say("links ready")
    F = winding(job, p.X)
    say("fit read at the crossings")
    Q, k = villa_nodes(job)
    if len(k):
        d, ok = check_reading(p.U, Q, k, winding(job, Q))
        assert (
            ok
        ), f"the winding read from the fit does not follow villa's own meshes; difference by angle: {np.round(d, 2)}. Please open an issue."
        say(f"reading of the fit agrees with villa's own meshes ({len(k)} nodes)")
    elif not job.fit_grid:
        say("no meshes of villa beside the checkpoint: the reading of the fit was not checked")
    vol = volume(job, p.U)
    shift = 0
    if job.neighbour:
        shift = tie_to_neighbour(job, p, F)
        F = F + shift
        vol["V"] = (vol["V"] + shift).astype(np.float32)
    np.savez(job.path("fit_volume.npz"), **vol, shift=shift)
    p.add_fit(F)
    S = p.run()
    pts = p.points(S)
    d = dict(x=S["x"][: p.nr], comp=S["comp"][: p.nr], big=S["big"], m=p.m, pid=p.pid, X=p.X, U=p.U, fit=p.fit)
    np.savez(
        job.path("points.npz"),
        X=pts[0].astype(np.float32),
        th=pts[1],
        k=pts[2],
        conf=pts[3].astype(np.float32),
        kind=pts[4],
    )
    pickle.dump(d, open(f, "wb"), protocol=4)
    x = np.round(p.fit)
    ok = S["comp"][: p.nr] == S["big"]
    e = (S["x"][: p.nr] - x)[ok]
    e -= np.median(e)
    say(
        f"solved: {np.mean(ok):.1%} of the ray pieces are connected, {np.mean(np.abs(e) >= 1):.1%} get another winding than in the fit"
    )


def tie_to_neighbour(job, p, F):
    """the rays of the overlap are the same in both windows, copied from the one into the other: they keep the numbers found in the neighbour"""
    from .geometry import TW, load_rays

    n = Job(job.neighbour)
    S = pickle.load(open(n.path("solution.pkl"), "rb"))
    off = load_rays(n.rays)["off"]
    bor = np.load(job.borrowed or job.lent)
    listed = lambda o: np.concatenate([np.arange(o[b], o[b + 1]) for b in bor])
    if job.borrowed:  # our last rays are copies of the neighbour's
        src, g = listed(off), np.flatnonzero(p.r >= len(p.st["o"]) - len(bor))
    else:  # the neighbour's last rays are copies of ours
        src, g = np.arange(off[-1 - len(bor)], off[-1]), listed(p.st["off"])
    assert (
        len(src) == len(g) and np.abs(S["X"][src] - p.X[g]).max() < 1e-3
    ), "the shared rays are not the same in both windows"
    k = np.where(S["comp"][S["pid"]] == S["big"], S["x"][S["pid"]] + S["m"], np.nan)
    K = np.full(len(p.X), np.nan)
    K[g] = k[src]
    c = np.angle(np.exp(2j * np.pi * F).mean()) / TW
    d = K - (F - c)
    shift = int(np.round(np.median(d[np.isfinite(d)])))
    lab = K - p.m
    ok = np.isfinite(lab)
    s = np.bincount(p.pid[ok], minlength=p.nr)
    m = np.bincount(p.pid[ok], lab[ok], p.nr) / np.maximum(s, 1)
    pin = (s > 0) & (np.abs(m - np.round(m)) < 1e-6)
    p.pins = (np.where(pin, np.round(m), 0).astype(np.int64), pin.astype(float))
    say(f"{pin.sum()} of {p.nr} ray pieces tied to {n.name}")
    return shift


def sheets_step(job, with_fit=False):
    from . import sheets as H
    from .geometry import umbilicus

    U = umbilicus(job.umbilicus, job.level)
    f = job.path("sheets.npz")
    if not f.exists():
        solve_step(job)
        z = np.load(job.path("points.npz"))
        m = H.corrected(
            job,
            U,
            [z["X"].astype(float), z["th"], z["k"], z["conf"], z["kind"]],
            dict(np.load(job.path("fit_volume.npz"))),
            range=job.largest,
        )
        np.savez(f, **m)
        say("corrected sheets")
    f = job.path("sheets_fit.npz")
    if with_fit and not f.exists():
        X = pickle.load(open(job.path("solution.pkl"), "rb"))["X"]
        np.savez(f, **H.of_fit(job, U, X, dict(np.load(job.path("fit_volume.npz")))))
        say("sheets of the fit as it is")


def snap_step(job, with_fit=False):
    from . import sheets as H, snap as P
    from .geometry import load_rays, ray_turns, umbilicus

    sheets_step(job, with_fit)
    U = umbilicus(job.umbilicus, job.level)
    todo = [
        (a, b)
        for a, b in (("sheets.npz", "snapped.npz"), ("sheets_fit.npz", "snapped_fit.npz"))
        if job.path(a).exists() and not job.path(b).exists()
    ]
    if not todo:
        return
    g = job.path("sheet_profile.npy")
    if job.profile:
        prof = np.load(job.profile)
    elif g.exists():
        prof = np.load(g)
    else:
        st = load_rays(job.rays)
        r, X, *_ = ray_turns(st, U, job.sense)
        prof = P.sheet_profile(job, X, st["s"][r])
        np.save(g, prof)
    T = job.papyrus or P.papyrus_threshold(job, U, 0.75 * job.rmax)
    say("papyrus above grey value", T)
    res = P.snap(job, U, prof, T, [(H.load(job.path(a)), job.path(b)) for a, b in todo])
    json.dump(dict(zip((b for _, b in todo), res)), open(job.path("snap.json"), "w"), indent=1)
    say("snapped")


def picture_step(job):
    """one picture per segment, 4 fit voxels a pixel, from the next coarser level of the scan when there is one (an eighth of the download)"""
    from .ct import CT
    from .pictures import pictures

    m = re.match(r"(.*)/(\d+)/?$", str(job.ct).replace("\\", "/"))
    if not m:
        return say("no pictures: the address of the scan does not end in the number of a level")
    url = f"{m[1]}/{int(m[2]) + 1}"
    try:
        CT(url)
    except Exception:
        url = f"{m[1]}/{m[2]}"
    pictures(str(job.path("segments")), str(job.path("pictures")), url, 4 * 2**job.level, job.site, say=say)


def main():
    a = sys.argv[1:]
    opt = lambda k: a[a.index(k) + 1] if k in a else None
    if not a or a[0] not in COMMANDS or "--help" in a or "-h" in a:
        print(__doc__)
        return
    if len(a) - 1 < NEEDS.get(a[0], 0):
        use = [v for v in __doc__.split("\n") if v.split(" ")[0] == a[0]]
        sys.exit("\n".join(["Something is missing. This is how it goes:", "python -m spiralrepair " + use[0]]))
    if a[0] == "test":
        from . import cube, flatten, layers, pictures, problem, refit, score, sheets, solver

        solver.self_test()
        problem.self_test()
        sheets.self_test()
        refit.self_test()
        layers.self_test()
        flatten.self_test()
        pictures.self_test()
        cube.self_test()
        score.self_test()
    elif a[0] == "example":
        from .example import example

        example(a[1] if len(a) > 1 else "example")
    elif a[0] == "layers":
        from .layers import layers

        i = a.index("--part") if "--part" in a else None
        part = tuple(int(v) for v in a[i + 1 : i + 5]) if i else None
        o = layers(a[1], a[2], opt("--ct"), int(opt("--layers") or 28), part, "--inward" in a)
        say(f"{o['shape'][0]} layers of {o['shape'][1]} x {o['shape'][2]} pixels written to {a[2]}")
    elif a[0] == "cube":
        from . import cube
        from .geometry import umbilicus

        z, y, x = (int(v) for v in a[3:6])
        size, level = int(opt("--size") or 512), int(opt("--level") or 2)
        lo = np.array([x, y, z], float) * 2**level
        others = [cube.nodes(a[i + 1], lo, lo + size * 2**level, float(a[i + 2])) for i, v in enumerate(a) if v == "--other"]
        axis = umbilicus(opt("--axis"), 2) if others else None
        n, crossed = cube.write(a[1], a[2], z, y, x, size, level, others, axis)
        say(f"{n} sheets written to {a[2]}; two sheets touch at {100 * crossed:.1f} % of their voxels")
    elif a[0] == "flatten":
        from .flatten import folder

        folder(a[1], a[2], say=say)
    elif a[0] == "pictures":
        from .pictures import pictures

        n = pictures(a[1], a[2], opt("--ct"), float(opt("--pixel") or 16), say=say)
        say(f"{len(n)} pictures written to {a[2]}")
    elif a[0] == "direction":
        from .direction import report

        say(report(Job(a[1])))
    elif a[0] == "init":
        from .init import job_of_fit

        j = job_of_fit(*a[1:4], ct=opt("--ct"), scroll=opt("--scroll"), fibres=opt("--fibres"))
        json.dump(j, open(a[4], "w"), indent=1)
        print(json.dumps(j, indent=1))
        print(
            f"this fit winds the scroll {'CW' if j['sense'] == 1 else 'ACW'}; not sure? python -m spiralrepair direction {a[4]}"
        )
        print(f"next: python -m spiralrepair run {a[4]}")
        if j.get("made_by_hand"):
            hand = ", ".join(f"{n} {k}" for k, n in j["made_by_hand"].items())
            print(
                f"WARNING: this fit was also made with {hand}. The repair does not read them and can undo what they brought:"
            )
            print(
                "it made the team's fit of Scroll 1, which is based on hand-traced fibres, worse (docs/test.md#scroll-1)."
            )
            print("Compare the fit and the repaired fit with `score` before you use the repaired one.")
    elif a[0] == "join":
        from .join import join

        o, _ = join(a[2:])
        np.savez(a[1], **o)
        say("joined", a[1])
    elif a[0] == "export":
        from . import sheets as H, segments
        from .geometry import umbilicus

        job = Job(a[1])
        sup = opt("--support")
        segments.write(
            umbilicus(job.umbilicus, job.level),
            H.load(a[2], False),
            a[3],
            job.info,
            support=H.load(sup) if sup else None,
            level=job.level,
            flat="--slices" not in a,
        )
    elif a[0] == "rays":
        from .refit import before_fit

        say(before_fit(Job(a[1]), a[2]))
    elif a[0] in ("lines", "refit"):
        from . import lines, refit, sheets as H
        from .geometry import umbilicus

        job = Job(a[1])
        sheets_step(job)
        U, m = umbilicus(job.umbilicus, job.level), H.load(job.path("sheets.npz"))
        d = float(opt("--height") or 150), float(opt("--angle") or 6)
        if a[0] == "refit":
            say(refit.write(job, U, m, a[2], *d))
        else:
            n, p = lines.write(job, U, m, a[2], *d)
            say(f"{n} lines with {p} points written to {a[2]}")
    else:
        job = Job(a[1])
        step = opt("--only")
        fit = "--with-fit" in a
        if step == "solve":
            solve_step(job)
        elif step == "sheets":
            sheets_step(job, fit)
        elif step == "snap":
            snap_step(job, fit)
        else:
            from . import sheets as H, segments
            from .geometry import umbilicus

            snap_step(job, fit)
            segments.write(
                umbilicus(job.umbilicus, job.level),
                H.load(job.path("snapped.npz"), False),
                str(job.path("segments")),
                job.info,
                support=H.load(job.path("sheets.npz")),
                level=job.level,
                flat="--slices" not in a,
            )
            say("segments written")
            picture_step(job)
            say("done")


if __name__ == "__main__":
    try:
        main()
    except ModuleNotFoundError as e:
        how = "ours: pip install -r requirements.txt\nvilla's own (torch and others): start init and run in the environment of villa's spiral-fitting, with ours added to it"
        sys.exit(f"The package {e.name} is missing in {sys.executable}\n{how} (README, Two ways to use it)")
