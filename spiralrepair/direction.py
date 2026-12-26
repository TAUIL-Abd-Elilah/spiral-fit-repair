"""Which way is a scroll wound?  villa's fit has to be told (`spiral_outward_sense`, or `z_direction_is_top_to_bottom` of the catalogue), and for some scrolls
the catalogue does not say. In the wrong direction the fit is a mirror image: it still runs, and loses windings.

Going once around the scroll the winding number changes by one, up or down. All windings are cut at one angle, so only the links across this cut know the direction.
We solve the winding numbers of a band of slices without these links, then ask each of them: does it fit the solution when the number goes up by one here, or when
it goes down? The solution has never seen them, so the answer is a vote. No fit is needed."""

import copy
import shutil
import numpy as np

NAME = {1: "CW", -1: "ACW"}


def votes(job, height=300):
    """share of the link weight across the cut that agrees with the solution, for +1 (villa: CW) and -1 (ACW)"""
    from .problem import Problem

    middle, L = sum(job.z) / 2, {}
    for sense in NAME:
        j = copy.copy(job)
        j.sense, j.fibres, j.work = sense, None, job.work / f"direction{sense:+d}"
        j.band = max(job.z[0], middle - height / 2), min(job.z[1], middle + height / 2)
        j.work.mkdir(parents=True, exist_ok=True)
        p = Problem(j)
        shutil.rmtree(j.work)
        L[sense] = p.links()
    key = {s: ((o[0] * o[7] + o[1]) * 64 + o[6]) * 256 + o[2] + 128 for s, o in L.items()}
    same = np.isin(key[1], key[-1])
    S = p.run(tuple(v[same] for v in L[1][:7]) + (L[1][7],))
    inside, share = (S["comp"] == S["big"]) & np.isfinite(S["x"]), {}
    for s, o in L.items():
        g = ~np.isin(key[s], key[-s]) & inside[o[0]] & inside[o[1]]
        w = np.minimum(o[4], o[5])[g]
        share[s] = float((w * (S["x"][o[0][g]] - S["x"][o[1][g]] == o[2][g])).sum() / w.sum())
    return share


def report(job):
    v = votes(job)
    s = max(v, key=v.get)
    say = f"{100 * v[1]:.0f} % of the evidence across the cut agrees with CW, {100 * v[-1]:.0f} % with ACW.\n"
    if v[s] < 0.03 or v[s] < 2 * v[-s]:
        return say + "That is too close to tell. Try a window where the sheets lie less close together."
    say += (
        f"This scroll is wound {NAME[s]}: sense {s:+d} in a job file, spiral_outward_sense {NAME[s]} for villa's fit."
    )
    if s != job.sense:
        say += f"\nTHE JOB SAYS {NAME[job.sense]}. If the villa fit was made that way, it is a mirror image: set spiral_outward_sense to {NAME[s]} and fit again."
    return say
