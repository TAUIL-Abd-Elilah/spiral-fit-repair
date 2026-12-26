"""python -m spiralrepair example [FOLDER]

The whole repair on a small piece of PHerc1451 (600 slices of 9.6 um, 5.8 mm of the scroll), to see that everything works and what comes out.
One download, no villa checkout, no graphics card: villa's fit comes as a grid of winding numbers. The last step, snapping onto the papyrus, is left
out because it reads the CT. FOLDER (default: example) then holds

work/segments/    one tifxyz segment per winding, for VC3D
picture.png       a cut through the scan with the sheets of villa's fit (left) and of the repaired fit (right), with their winding numbers
result.json       how much of the length of the hand-traced fibres stays on one winding, before and after"""

import json
import time
import urllib.request
import zipfile
from pathlib import Path
import numpy as np
from .geometry import TW, axis, umbilicus
from .job import Job

URL = "https://github.com/TAUIL-Abd-Elilah/spiral-fit-repair/releases/download/v1.2/example.zip"
COLOURS = (255, 90, 90), (70, 200, 255), (255, 210, 60), (110, 230, 120), (235, 130, 255), (255, 150, 50)
FONT = "75557 26227 71747 71717 55711 74717 74757 71111 75757 75717".split()  # digits of 5 rows and 3 columns


def download(url, file):
    print(f"downloading {url}", flush=True)
    part = Path(str(file) + ".part")
    with urllib.request.urlopen(url, timeout=60) as r, open(part, "wb") as f:
        total, n, said = int(r.headers.get("Content-Length") or 0), 0, 0
        while b := r.read(1 << 20):
            f.write(b)
            n += len(b)
            if total and n * 5 // total > said:
                said = n * 5 // total
                print(f"   {n / 1e6:.0f} of {total / 1e6:.0f} MB", flush=True)
    part.replace(file)


def number(A, x, y, n, colour, size=3):
    for c in str(n):
        for i, row in enumerate(FONT[int(c)]):
            for j in range(3):
                if int(row) >> (2 - j) & 1:
                    A[y + i * size : y + (i + 1) * size, x + j * size : x + (j + 1) * size] = colour
        x += 4 * size


def panel(cut, m, U, zoom=3):
    """the cut with the sheets m drawn on it; also returns how many sheets cross the line outwards through its middle"""
    img, x0, y0, z = cut["img"], int(cut["x0"]), int(cut["y0"]), float(cut["z"])
    A = np.repeat(np.repeat(np.repeat(img[:, :, None], 3, 2), zoom, 0), zoom, 1)
    ax, ay = (float(v) for v in axis(U, np.array(z)))
    r = m["r"][:, int(round((z - float(m["z0"])) / int(m["dz"])))]
    nt = int(m["nt"])
    t = -np.pi + (np.arange(nt) + 0.5) * TW / nt
    fine = np.linspace(t[0], t[-1], nt * 40)
    middle = np.arctan2(y0 + img.shape[0] / 2 - ay, x0 + img.shape[1] / 2 - ax)
    inside = lambda q, p, d=0: (q >= d) & (p >= d) & (q < A.shape[0] - d) & (p < A.shape[1] - d)
    names = []
    for i in range(len(r)):
        R = np.interp(fine, t, r[i])  # stays empty beside a missing node
        k, c = i + int(m["kmin"]), COLOURS[(i + int(m["kmin"])) % len(COLOURS)]
        p, q = ((ax + R * np.cos(fine) - x0 + 0.5) * zoom, (ay + R * np.sin(fine) - y0 + 0.5) * zoom)
        g = np.isfinite(R)
        p, q = p[g].astype(int), q[g].astype(int)
        for d, e in ((0, 0), (0, 1), (1, 0), (1, 1)):
            o = inside(q + d, p + e)
            A[q[o] + d, p[o] + e] = c
        a = np.interp(middle, t, r[i])
        if np.isfinite(a):
            p, q = int((ax + a * np.cos(middle) - x0) * zoom), int((ay + a * np.sin(middle) - y0) * zoom)
            if inside(q, p, 2):
                names.append((p, q, k, c))
    last = -99
    for p, q, k, c in sorted(names):
        w = 12 * len(str(k)) + 3
        y, x = min(max(q - 9, 0), A.shape[0] - 45), min(max(p - w // 2, 0), A.shape[1] - w - 1)
        if x < last:  # no room beside the number before
            y += 24
        last = x + w
        A[y : y + 21, x : x + w] = 0
        number(A, x + 3, y + 3, k, c)
    return A, len(names)


def example(folder):
    from . import score, segments, sheets
    from .__main__ import say, sheets_step

    t0 = time.time()
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    if not (folder / "job.json").exists():
        if not (folder / "example.zip").exists():
            download(URL, folder / "example.zip")
        zipfile.ZipFile(folder / "example.zip").extractall(folder)
    t1 = time.time()
    job = Job(folder / "job.json")
    sheets_step(job, with_fit=True)
    U = umbilicus(job.umbilicus, job.level)
    fit, new = (sheets.load(job.path(f)) for f in ("sheets_fit.npz", "sheets.npz"))
    segments.write(
        U, sheets.load(job.path("sheets.npz"), False), str(job.path("segments")), job.info, support=new, level=job.level
    )
    say("segments written")
    cut = dict(np.load(folder / "cut.npz"))
    (A, a), (B, b) = panel(cut, fit, U), panel(cut, new, U)
    from imagecodecs import png_encode

    (folder / "picture.png").write_bytes(png_encode(np.concatenate([A, np.full((len(A), 12, 3), 255, np.uint8), B], 1)))
    F = score.fibres(folder / "hand_fibres.npz", *job.z)
    print(f"{len(F)} hand-traced fibres in this piece, {sum(len(x) for _, x in F) * 0.0768 / 1000:.2f} m")
    R = score.read(F, U, dict(fit=str(job.path("sheets_fit.npz")), repaired=str(job.path("sheets.npz"))), 8.64, None)
    names = dict(fit="villa's fit", repaired="fit + repair")
    out = {
        k: dict(kept=R[k]["kept"], kept_um=R[k]["kept_um"], sheets_on_the_line=n)
        for k, n in (("fit", a), ("repaired", b))
    }
    json.dump(out, open(folder / "result.json", "w"), indent=1)
    want = json.load(open(folder / "expected.json")) if (folder / "expected.json").exists() else None
    print(f"\n{'':14s}{'on one winding':>18s}{'within 42 um':>16s}{'sheets on the line of the picture':>36s}")
    for k in out:
        print(
            f"{names[k]:14s}{out[k]['kept']['0.25']:>18.1%}{out[k]['kept_um']['42']:>16.1%}{out[k]['sheets_on_the_line']:>36d}"
        )
    if want:
        same = all(abs(out[k]["kept"]["0.25"] - want[k]["kept"]["0.25"]) < 0.01 for k in out)
        print(
            "\nThis is the expected result."
            if same
            else f"\nExpected: {want}. Please open an issue with what was printed."
        )
    print(f"\nin {folder}: picture.png (left villa's fit, right the repaired fit), result.json, work/segments for VC3D")
    print(f"{time.time() - t1:.0f} s without the download")
