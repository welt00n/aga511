import json
import math
import os

import common

RUN = os.path.join(common.EP4_FOLDER, "runs", "make", "2026-11-23_02-19-28-2048-f300-gpu32-snr10", "make.json")
UMBRA, PENUMBRA, ESCAPE = 0.05, 0.10, 0.6


def cap(angle):
    return (1 - math.cos(angle)) / 2


def predicted_fractions(spots):
    umbra = spots * cap(UMBRA)
    penumbra = spots * (cap(PENUMBRA) - cap(UMBRA))
    return umbra, penumbra, umbra + (1 - ESCAPE) * penumbra


with common.recorded(__file__):
    print("Photons leave from points drawn uniformly on the surface, so the share blocked by the spots must be the")
    print("umbras' area plus 40% of the penumbras' (a penumbra lets 60% through). The run of the 2048² image has")
    print("1.56e13 distinct photons (every chunk once), so the comparison has its full statistical power.\n")
    summary = json.load(open(RUN))["summary"]
    umbra, penumbra, blocked = predicted_fractions(summary["SPOTS"])
    print(f"{summary['SPOTS']} spots, umbra {UMBRA} rad, penumbra {PENUMBRA} rad, escape probability {ESCAPE}:")
    print(f"  the umbras cover {umbra:.6%} of the surface, the penumbras {penumbra:.6%}")
    print(f"  predicted blocked: {blocked:.6%}")
    measured = summary["BLOCKED"] / summary["PHOTONS"]
    sigma = math.sqrt(blocked * (1 - blocked) / summary["PHOTONS"])
    print(f"  counted: {summary['BLOCKED']:,} of {summary['PHOTONS']:,} photons = {measured:.6%}, "
          f"{(measured - blocked) / sigma:+.2f} sigma from the prediction")
