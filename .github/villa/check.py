"""Does villa's own environment read a fit as it should?  Run from the folder of the repository, with the published inputs in data/ and villa in villa/ (.github/workflows/villa-linux.yml).
The published fit of PHerc1451, slices 9000 to 12000, is read at 2,000 points and compared with what our own PC reads there."""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from spiralrepair.evidence import read_tracks
from spiralrepair.job import Job
from spiralrepair.spiral import can_read_fits, winding

job = Job("jobs/PHerc1451_z09000.json")
can_read_fits(job)
print("villa's code can be loaded", flush=True)
r = np.load(Path(__file__).with_name("PHerc1451_z09000.npz"))
d = winding(job, r["points"]) - r["winding"]
d = np.abs(d - np.round(np.median(d)))
print(f"{len(d)} points: median difference {np.median(d):.5f}, largest {d.max():.4f} windings")
P, I, F = read_tracks(job.tracks)
print(f"{I.max() + 1} surface tracks with {len(P)} points")
assert np.median(d) < 0.001 and np.mean(d > 0.05) < 0.005 and I.max() + 1 == 145403
