"""Does the reader of the winding test work in villa's own environment, as winding_test/README.md says it?  (.github/workflows/villa-linux.yml)
One layer of PHerc0343P was read with the team's v3 on a processor; the counts are compared with the stored ones, which come from a graphics card.
reader.py COUNTS PLACES"""

import sys
from pathlib import Path

import numpy as np

TEST = Path(__file__).resolve().parents[2] / "winding_test"
sys.path.insert(0, str(TEST))
from score import number, table

places, mine = table(str(TEST / "stretches.csv.gz")), table(sys.argv[1])
assert (places["line"] == mine["line"]).all()
a, b = number(mine["count"]), number(places["v3_phase"])
k = np.isfinite(a) & np.isfinite(b)
d = np.abs(a - b)[k]
print(f"{k.sum()} places: median difference {np.median(d):.5f}, largest {d.max():.4f} windings, same number at {np.mean(np.round(a[k]) == np.round(b[k])):.1%}")
assert k.sum() == int(sys.argv[2]) and np.median(d) < 0.01 and np.mean(np.round(a[k]) == np.round(b[k])) > 0.95
