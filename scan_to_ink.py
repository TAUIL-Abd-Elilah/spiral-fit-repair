"""From the scan to flat segments, and to the ink of one winding, with one command.

    python scan_to_ink.py PHerc1451 --z 9000 12000 --villa path/to/villa --work runs/1451
    python scan_to_ink.py PHerc0139 --z 5300 8300 --villa path/to/villa --work runs/0139 --ink argus-v3.pth --winding 44

Every step leaves its result in the work folder and is skipped when the result is there, so a run that was stopped goes on with the same command.

  1 data       centre line and sheet normals of these slices, from the public bucket
  2 tracks     villa's extract_surface_tracks.py on a copy of these slices of the published surface prediction
  3 crossings  the team's winding surface model v3 along rays, after LynnHenry's S4 recipe; outer shell, number of windings (fibre-fit, graphics card)
  4 store      shell and tracks in an object store, as villa's fit reads them
  5 direction  this repository: which way the scroll is wound, from tracks and crossings; stops when the settings say otherwise
  6 fit        villa's fit_spiral.py with our released settings (graphics card)
  7 repair     this repository: solve the winding numbers, move the sheets, write one flat segment per winding
  8 ink        only with --ink: layers of one winding, then villa's ink program with the model you name

Steps 1, 3 and 6 use our repository fibre-fit, which is fetched with git when --fibre-fit is not given. Run it in the Python environment in which
villa's spiral-fitting works. Slices count voxels of 9.6 um."""

import argparse
import json
import multiprocessing
import os
import re
import sqlite3
import subprocess
import sys
import time
import urllib.request
import uuid
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIBRE_FIT = ("https://github.com/TAUIL-Abd-Elilah/fibre-fit", "b729c46")
VILLA_WSM = ("https://github.com/ScrollPrize/villa", "4aedfb25892acd8f2b662b6e6d50cc845df5335c")  # winding model v3 as we ran it
MODEL_CODE = "vesuvius/src/vesuvius/neural_tracing"
BUCKET = "https://vesuvius-challenge-open-data.s3.us-east-1.amazonaws.com/"
SCROLLS = {  # key in fibre-fit's scrolls.json, surface prediction (zarr level with 9.6 um voxels)
    "PHerc1451": (
        "1451",
        "PHerc1451/representations/predictions/surfaces/20260319101107-surface-20260413222639-surface-m7-L2-th0.2.zarr/0",
    ),
    "PHerc0139": (
        "0139",
        "PHerc0139/representations/predictions/surfaces/20260102150214-surface-20260203205514-surface-recto-2um-ps192-L0-th0.5.zarr/2",
    ),
    "PHercParis4": (
        "Paris4",
        "PHercParis4/representations/predictions/surfaces/20260411134726-surface-20260413222639-surface-m7-L2-th0.2.zarr/0",
    ),
}
T0 = time.time()


def say(*a):
    print(time.strftime("%H:%M:%S"), *a, f"({(time.time() - T0) / 60:.0f} min)", flush=True)


class Run:
    def __init__(s, o):
        s.o, s.W = o, Path(o.work).resolve()
        s.villa, s.wsm = Path(o.villa).resolve(), Path(o.villa_wsm or o.villa).resolve()
        (s.W / "logs").mkdir(parents=True, exist_ok=True)
        s.kfit = Path(o.fibre_fit).resolve() if o.fibre_fit else s.W / "fibre-fit"
        if not s.kfit.exists():
            subprocess.run(["git", "clone", "-q", FIBRE_FIT[0], str(s.kfit)], check=True)
            subprocess.run(["git", "-C", str(s.kfit), "checkout", "-q", FIBRE_FIT[1]], check=True)
        s.model_code()
        s.key, s.surface = SCROLLS[o.scroll]
        cfg = json.load(open(s.kfit / "scrolls.json"))
        cfg[s.key]["fit"].update(z_begin=o.z[0], z_end=o.z[1])
        s.info = cfg[s.key]
        s.scrolls = s.W / "scrolls.json"
        json.dump(cfg, open(s.scrolls, "w"), indent=1)

    def model_code(s):
        """villa moved the code of its winding model on 31 December 2026; for a newer checkout the older code is fetched into the work folder"""
        old = MODEL_CODE + "/winding_models/atlas_surface/model.py"
        if (s.wsm / old).exists():
            return
        s.wsm = s.W / "villa_wsm"
        if not (s.wsm / old).exists():
            s.wsm.mkdir(exist_ok=True)
            for cmd in (
                ("init", "-q"),
                ("remote", "add", "origin", VILLA_WSM[0]),
                ("sparse-checkout", "set", MODEL_CODE, "dinovol"),
                ("fetch", "-q", "--depth", "1", "--filter=blob:none", "origin", VILLA_WSM[1]),
                ("checkout", "-q", "FETCH_HEAD"),
            ):
                subprocess.run(["git", "-C", str(s.wsm), *cmd], check=True)

    def go(s, name, *cmd, path=(), env=None, cwd=None):
        """runs one program; what it says goes to logs/NAME.log"""
        extra = [str(p) for p in ((s.o.site,) if s.o.site else ()) + tuple(path)]
        e = {**os.environ, "PYTHONIOENCODING": "utf-8", "KFIT_SCROLLS": str(s.scrolls), **(env or {})}
        e["PYTHONPATH"] = os.pathsep.join(extra + [e["PYTHONPATH"]] if e.get("PYTHONPATH") else extra)
        log = s.W / "logs" / f"{name}.log"
        with open(log, "a", encoding="utf-8") as f:
            f.write(f"> {' '.join(map(str, cmd))}\n")
            f.flush()
            r = subprocess.run(
                [str(c) for c in cmd], stdout=f, stderr=subprocess.STDOUT, env=e, cwd=cwd, stdin=subprocess.DEVNULL
            )
        if r.returncode:
            tail = "\n".join(open(log, encoding="utf-8", errors="replace").read().splitlines()[-15:])
            raise SystemExit(f"step {name} stopped, see {log}\n{tail}")
        say(f"{name} done")

    def py(s, name, *cmd, **k):
        s.go(name, sys.executable, "-u", *cmd, **k)

    def data(s):
        if not (s.W / "data/inputs.json").exists():
            s.py("data", "-m", "kfit.data", s.key, s.W / "data", path=[s.kfit])

    def surface_copy(s):
        """these slices of the predicted surface as a local zarr: villa's tool reads every block about 20 times"""
        d, done = s.W / "surface.zarr/0", s.W / "surface.zarr/done"
        if not done.exists():
            sys.path.insert(0, str(s.kfit))
            from kfit.data import get, listing

            (d / "x").parent.mkdir(parents=True, exist_ok=True)
            (d / ".zarray").write_bytes(get(f"{s.surface}/.zarray"))
            n = json.loads((d / ".zarray").read_text())["chunks"][0]
            with ThreadPoolExecutor(32) as ex:
                keys = [
                    k
                    for q in ex.map(
                        lambda i: listing(f"{s.surface}/{i}/"), range(s.o.z[0] // n, (s.o.z[1] - 1) // n + 1)
                    )
                    for k in q
                ]

                def one(k):
                    f = d / k[len(s.surface) + 1 :]
                    if not f.exists():
                        f.parent.mkdir(parents=True, exist_ok=True)
                        part = f.with_name(f.name + ".part")
                        part.write_bytes(get(k))
                        part.replace(f)
                    return f.stat().st_size

                size = sum(ex.map(one, keys))
            done.write_text("ok")
            say(f"surface prediction copied, {size / 1e6:.0f} MB")
        return d

    def tracks(s):
        s.dbm = s.W / "tracks" / "surface.dbm"
        s.dbm.parent.mkdir(exist_ok=True)
        if not Path(f"{s.dbm}.vctracks/metadata.json").exists():
            cmd = (
                "--predictions",
                s.surface_copy(),
                "--out",
                s.dbm,
                "--z-min",
                s.o.z[0],
                "--z-max",
                s.o.z[1],
                "--backend",
                s.o.tracks_on,
            )
            fitting = s.villa / "spiral-fitting"
            run = (fitting / "extract_surface_tracks.py",)
            if s.o.tracks_on == "cpu":
                cmd += ("--kimimaro-parallel", 1)
                run = (__file__, "--tracks", s.o.workers)  # villa's own division of this work needs Linux
            s.py("tracks", *run, *cmd, path=[fitting, s.villa / "vesuvius/src"], cwd=fitting)

    def crossings(s):
        if not (s.W / "winding/pitch.json").exists():
            cmd = ("-m", "kfit.winding", s.key, s.W / "winding", "--data", s.W / "data", "--villa-wsm", s.wsm)
            s.py(
                "crossings",
                *cmd,
                "--ckpt",
                s.o.winding_model or s.W / "winding_surface_model_v3.pt",
                "--gpu-frac",
                s.o.gpu,
                path=[s.kfit],
            )

    def store(s):
        """the outer shell with villa's import tool, the tracks in batches (the tool writes them one by one, which takes hours for a large window)"""
        s.db = s.W / "inputs.vcobj"
        if (s.W / "store.done").exists():
            return
        for f in s.W.glob("inputs.vcobj*"):
            f.unlink()
        env = {"PATH": os.pathsep.join(([s.o.dll_path] if s.o.dll_path else []) + [os.environ["PATH"]])}
        cmd = (
            "--author",
            "scan_to_ink",
            "--derive-uuids",
            uuid.uuid5(uuid.NAMESPACE_URL, s.db.as_posix()),
            "--volume-uuid",
            s.info["volume_uuid"],
            "--scale-factor",
            1,
        )
        s.go(
            "store",
            s.o.ingest,
            "--db",
            s.db,
            *cmd,
            "--tag",
            "spiral-outer-shell",
            "--surface",
            s.W / "winding/shell",
            "--no-progress",
            env=env,
        )
        c = sqlite3.connect(
            s.db
        )  # a new store holds statistics of empty tables, with which every insert searches a whole table
        for q in ("delete from sqlite_stat1", "delete from sqlite_stat4", "analyze sqlite_schema"):
            try:
                c.execute(q)
            except sqlite3.OperationalError:
                pass
        c.commit()
        c.close()
        s.py(
            "store",
            __file__,
            "--put-tracks",
            s.db,
            f"{s.dbm}.vctracks",
            s.info["volume_uuid"],
            env={"SCAN_TO_INK_DLL": s.o.dll_path or ""},
        )
        (s.W / "store.done").write_text("ok")

    def direction(s):
        """a fit in the wrong direction is a mirror image and loses windings, so ask the evidence before the fit"""
        if (s.W / "direction.done").exists():
            return
        c = json.load(open(s.W / "data/inputs.json"))["scroll"]
        cw = (
            c["spiral_outward_sense"] == "CW"
            if "spiral_outward_sense" in c
            else c["z_direction_is_top_to_bottom"] == c["left_handed_coordinates"]
        )
        j = dict(
            name=s.o.scroll,
            z=s.o.z,
            sense=1 if cw else -1,
            umbilicus="data/umbilicus.json",
            rays="winding/crossings",
            tracks="tracks/surface.dbm",
            work="repair",
        )
        json.dump(j, open(s.W / "direction.json", "w"), indent=1)
        s.py("direction", "-m", "spiralrepair", "direction", s.W / "direction.json", path=[HERE])
        answer = (s.W / "logs/direction.log").read_text(encoding="utf-8").splitlines()[-3:]
        print("\n".join("  " + v for v in answer if "%" in v or "wound" in v or "JOB SAYS" in v), flush=True)
        if any("JOB SAYS" in v for v in answer):
            raise SystemExit("the settings name the other direction, see logs/direction.log")
        (s.W / "direction.done").write_text("ok")

    def fit(s):
        w = json.load(open(s.W / "winding/pitch.json"))["windings"]
        tag = f"{s.key}_z{s.o.z[0]:05d}_s{s.o.seed}"
        have = sorted((s.W / "fit/out").glob(f"*_{tag}/checkpoint_fitted.ckpt"))
        if not have:
            say(f"fit with {w} windings")
            code = (
                "import sys; from kfit.fit import run; a = sys.argv; "
                "run(a[1], a[2], a[3], a[4], a[5], int(a[6]), int(a[7]) or None, False, (), a[8], a[9] or None, a[10], None, a[11], a[12], True)"
            )
            a = (
                s.key,
                s.db,
                s.W / "data/inputs.json",
                s.W / "fit",
                s.villa,
                s.o.seed,
                s.o.steps,
                tag,
                s.o.site or "",
                s.o.gpu,
                s.W / "winding/pitch.json",
                s.W / "winding/crossings",
            )
            s.py("fit", "-c", code, *a, path=[s.kfit])
            have = sorted((s.W / "fit/out").glob(f"*_{tag}/checkpoint_fitted.ckpt"))
        s.ckpt = have[-1]

    def repair(s):
        s.job = s.W / f"{s.o.scroll}_z{s.o.z[0]:05d}.json"
        p = [HERE, s.villa / "vesuvius/src"]
        if not s.job.exists():
            s.py("job", "-m", "spiralrepair", "init", s.ckpt, s.dbm, s.villa, s.job, "--scroll", s.o.scroll, path=p)
            j = json.load(open(s.job))
            j.update(work="repair", **({"site": Path(s.o.site).resolve().as_posix()} if s.o.site else {}))
            json.dump(j, open(s.job, "w"), indent=1)
        s.seg = s.W / "repair/segments"
        if not (s.seg / "windings.csv").exists():
            s.py("repair", "-m", "spiralrepair", "run", s.job, path=p)

    def ink(s):
        w = f"w{s.o.winding:03d}"
        if not (s.seg / w).exists():
            raise SystemExit(
                f"there is no winding {w}, these are there: {', '.join(sorted(p.name for p in s.seg.glob('w*')))}"
            )
        ct, z = json.load(open(s.job))["ct"], s.W / f"ink/{w}.zarr"
        out = s.W / f"ink/{w}.tif"
        z.parent.mkdir(exist_ok=True)
        if not (s.W / f"ink/{w}.layers").exists():
            part = ("--part", *s.o.part) if s.o.part else ()
            s.py("ink", "-m", "spiralrepair", "layers", s.seg / w, z, "--ct", ct, *part, path=[HERE])
            (s.W / f"ink/{w}.layers").write_text("ok")
        cmd = (
            "-m",
            "vesuvius.ink_detection.inference.infer",
            z,
            Path(s.o.ink).resolve(),
            out,
            "--overlap",
            "0.5",
            "--blend-mode",
            "hann",
            "--direction",
            "both",
            "--num-workers",
            0,
        )
        cap = os.environ.get("PYTORCH_CUDA_ALLOC_CONF", f"per_process_memory_fraction:{s.o.gpu}")
        s.py(
            "ink",
            *cmd,
            *(("--device", s.o.ink_on) if s.o.ink_on else ()),
            path=[s.villa / "vesuvius/src"],
            env={"PYTORCH_CUDA_ALLOC_CONF": cap},
        )
        say(
            f"ink of {w}, one picture per direction of the layers: {out} and {out.with_name(out.stem + '_reverse.tif')}"
        )


def open_surface(url):
    """in every helper process of `tracks`"""
    global SURFACE
    import extract_surface_tracks as E

    E.kimimaro_parallel = 1
    SURFACE = E.open_predictions(url)


def one_slab(job):
    import extract_surface_tracks as E

    return job[0], E._slab_tracks(SURFACE, job[1], job[2])


def extent(z):
    """first and last row and column of the predicted surface in one slice"""
    import numpy as np

    p = np.argwhere(SURFACE[z] > 0)
    return (p.min(0), p.max(0)) if len(p) else None


def tracks(workers, *args):
    """villa's extract_surface_tracks.py with its slabs shared among processes, on Windows too; what is computed is villa's code, unchanged"""
    import extract_surface_tracks as E
    import numpy as np

    url = args[args.index("--predictions") + 1]
    with ProcessPoolExecutor(int(workers), multiprocessing.get_context("spawn"), open_surface, (url,)) as pool:

        def slabs(array, db, jobs, what):
            jobs, t = [j for j in jobs if j[0] not in db], time.time()
            for i, (key, data) in enumerate(pool.map(one_slab, jobs), 1):
                db[key] = data
                print(f"{what}: {i} of {len(jobs)}, {time.time() - t:.0f} s", flush=True)

        def yx_range(array):
            z0, z1 = min(E.z_min, array.shape[0]), min(E.z_max, array.shape[0])
            q = [e for e in pool.map(extent, range(z0, z1, max(1, (z1 - z0) // 20))) if e]
            return np.min([e[0] for e in q], 0), np.max([e[1] for e in q], 0)

        E._run_slabs, E.find_yx_range = slabs, yx_range
        E.main(list(args))


def put_tracks(db, src, volume, batch=4000):
    """packed track store (written by villa's extractor) -> object store, the same records as villa's import tool makes"""
    import numpy as np

    if os.environ.get("SCAN_TO_INK_DLL"):
        os.add_dll_directory(os.environ["SCAN_TO_INK_DLL"])
    import vc_object_store

    a = lambda name, kind: np.fromfile(f"{src}/{name}", kind)
    xyz, off = a("coordinates.i32", np.int32).reshape(-1, 3)[:, ::-1], a("offsets.i64", np.int64)
    ids, fam, length = a("source_ids.u64", np.uint64), a("family_codes.i8", np.int8), a("arclengths.f64", np.float64)
    meta = {"coordinates": {"scale_factor": 0.25, "volume_uuid": volume}}
    st, t = vc_object_store.ObjectStore.open(str(db), "scan_to_ink"), time.time()
    for i in range(0, len(ids), batch):
        with st.write() as w:
            for k in range(i, min(i + batch, len(ids))):
                p = np.ascontiguousarray(xyz[off[k] : off[k + 1]])
                d = dict(
                    dataset_ref=str(src),
                    external_key=str(ids[k]),
                    family=("horizontal", "vertical")[int(fam[k])],
                    point_count=len(p),
                    length=float(length[k]),
                )
                u = w.upsert_object({"kind": "track", "name": str(ids[k]), "meta": meta, "track": d})
                w.put_geometry(
                    u,
                    {
                        "kind": "track",
                        "attributes": {},
                        "arrays": [{"name": "points", "dtype": "<i4", "shape": [len(p), 3], "data": p.tobytes()}],
                    },
                )
        print(min(i + batch, len(ids)), "of", len(ids), "tracks", f"{time.time() - t:.0f} s", flush=True)
    st.close()
    c = sqlite3.connect(db)
    c.execute("analyze")
    c.commit()
    n = c.execute("select count(*) from tracks").fetchone()[0]
    assert n == len(ids), (n, len(ids))


def main():
    if len(sys.argv) > 1 and sys.argv[1] in ("--put-tracks", "--tracks"):
        return dict(zip(("--put-tracks", "--tracks"), (put_tracks, tracks)))[sys.argv[1]](*sys.argv[2:])
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("scroll", choices=sorted(SCROLLS))
    a.add_argument(
        "--z",
        type=int,
        nargs=2,
        required=True,
        metavar=("FIRST", "LAST"),
        help="slices of the window; 3000 is what we use",
    )
    a.add_argument("--villa", required=True, help="villa checkout with its spiral-fitting built")
    a.add_argument("--work", required=True, help="work folder, about 20 GB for 3000 slices")
    a.add_argument(
        "--villa-wsm",
        help="another villa checkout for the winding model (18 to 30 December 2026); default: --villa, or fetched when that is newer",
    )
    a.add_argument("--fibre-fit", help="checkout of fibre-fit; fetched when not given")
    a.add_argument("--winding-model", help="winding_surface_model_v3.pt; downloaded when not given")
    a.add_argument("--ingest", default="vc_object_ingest", help="villa's vc_object_ingest, when it is not on the PATH")
    a.add_argument("--site", help="folder with villa's built Python modules, when they are not installed")
    a.add_argument("--dll-path", help="Windows: folder with the DLLs these need")
    a.add_argument(
        "--tracks-on",
        default="cpu" if os.name == "nt" else "auto",
        choices=("auto", "gpu", "cpu"),
        help="villa's choice of tool for the tracks",
    )
    a.add_argument(
        "--workers",
        type=int,
        default=min(3, os.cpu_count() or 1),
        help="processes for the tracks on the CPU, up to 3 GB of memory each",
    )
    a.add_argument("--gpu", default="0.35", help="share of the card's memory a step may use")
    a.add_argument(
        "--steps", type=int, default=0, help="steps of the fit; default 10,000 for PHerc1451 and 20,000 for the others"
    )
    a.add_argument("--seed", type=int, default=1)
    a.add_argument("--ink", help="checkpoint of an ink model for villa's program")
    a.add_argument("--winding", type=int, default=40, help="winding for the ink")
    a.add_argument(
        "--part",
        type=int,
        nargs=4,
        metavar=("ROW", "COL", "ROWS", "COLS"),
        help="only this part of the winding, in pixels",
    )
    a.add_argument("--ink-on", choices=("cpu", "cuda"))
    a.add_argument(
        "--until",
        choices=("data", "tracks", "crossings", "store", "direction", "fit", "repair"),
        help="stop after this step",
    )
    o = a.parse_args()
    r = Run(o)
    for step in ("data", "tracks", "crossings", "store", "direction", "fit", "repair") + (("ink",) if o.ink else ()):
        getattr(r, step)()
        if step == o.until:
            return
    say(f"segments, one per winding: {r.seg}")


if __name__ == "__main__":
    main()
