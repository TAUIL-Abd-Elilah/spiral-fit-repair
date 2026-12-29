"""Count the winding errors of a model on the test stretches.

python score.py [COUNTS.csv.gz]        COUNTS from read_model.py; without it: what is stored for the team's v3

One error = one winding too many or too few on a stretch that crosses 4 to 8 numbered windings.
The range comes from drawing whole blocks (10 degrees of the turn at one height) 10,000 times.
"""

import csv
import gzip
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))


def table(path):
    with gzip.open(path, "rt", encoding="utf-8", newline="") as f:
        rows = list(csv.reader(f))
    return {name: np.array(col) for name, col in zip(rows[0], zip(*rows[1:]))}


def number(col):
    return np.array([float(v) if v else np.nan for v in col])


def ratio(old, new):
    """change of the number of errors; none at all in both: no change, only in the new one: no limit"""
    return np.where(old > 0, new / np.maximum(old, 1), np.where(new > 0, 1e9, 1.0)) - 1


def percent(v):
    return f"{v:+.0%}" if v < 99 else "no limit"


def compare(right, old, new, block, draws=10000):
    """errors of two models on the stretches that both can read, change, 95 % range of the change"""
    k = np.isfinite(old) & np.isfinite(new)
    if not k.any():
        return None
    a, b = np.abs(np.round(old[k]) - right[k]), np.abs(np.round(new[k]) - right[k])
    blocks, i = np.unique(block[k], return_inverse=True)
    x, y = np.bincount(i, a), np.bincount(i, b)
    w = np.random.default_rng(1).multinomial(len(blocks), np.ones(len(blocks)) / len(blocks), draws)
    z = ratio(w @ x, w @ y)
    return dict(
        places=int(k.sum()),
        blocks=len(blocks),
        old=int(a.sum()),
        new=int(b.sum()),
        change=float(ratio(a.sum(), b.sum())),
        low=float(np.quantile(z, 0.025)),
        high=float(np.quantile(z, 0.975)),
    )


def main():
    lines, st = table(os.path.join(HERE, "lines.csv.gz")), table(os.path.join(HERE, "stretches.csv.gz"))
    row = {int(v): i for i, v in enumerate(lines["line"])}
    at = np.array([row[int(v)] for v in st["line"]])
    scroll, part = lines["scroll"][at], lines["part"][at]
    right = st["to_winding"].astype(int) - st["from_winding"].astype(int)
    block, around = st["block"].astype(int), number(st["around_um"])
    phase, sheets = number(st["v3_phase"]), number(st["v3_sheets"])
    strip = st["strip"].astype(int) > 0  # the segments run on a neighbouring sheet there, or miss one (README)
    if len(sys.argv) > 1:
        name, new = os.path.basename(sys.argv[1]), number(table(sys.argv[1])["count"])
        if len(new) != len(right):
            sys.exit("COUNTS must have one row for every row of stretches.csv.gz")
    elif "trained_phase" in st:
        name, new = "v3 trained further", number(st["trained_phase"])
    else:
        name, new = None, None
    for sc in dict.fromkeys(scroll):
        if new is not None and not np.isfinite(new[scroll == sc]).any():
            continue
        print(f"\n{sc}")
        for what, k in (
            ("all places", (scroll == sc) & (part != "crushed")),
            ("without strips", (scroll == sc) & (part != "crushed") & ~strip),
            ("crushed places", (scroll == sc) & (around < 10.5 * 9.596)),
            ("open places", (scroll == sc) & (part != "crushed") & (around >= 14 * 9.596)),
        ):
            if not k.any() or (what == "without strips" and not strip[scroll == sc].any()):
                continue
            for way, v3 in (("phase", phase), ("sheets", sheets)):
                e = np.abs(np.round(v3[k]) - right[k])
                e = e[np.isfinite(e)]
                if new is None:
                    print(f"  {what:15s} v3 by its {way:6s}: {len(e):6d} places, {int(e.sum()):5d} errors, wrong {np.mean(e > 0):.1%}")
                    continue
                r = compare(right[k], v3[k], new[k], block[k])
                if r:
                    print(
                        f"  {what:15s} v3 by its {way:6s} -> {name}: {r['places']:6d} places in {r['blocks']:3d} blocks,"
                        f" errors {r['old']:5d} -> {r['new']:5d}, {percent(r['change'])} ({percent(r['low'])} to {percent(r['high'])})"
                    )


if __name__ == "__main__":
    main()
