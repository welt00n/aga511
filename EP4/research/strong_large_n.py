"""Strong scaling at a large N: the measured star (1024², 300 frames, 4 observers) with N = 10¹¹ photons in FP32 on the
laptop, on 1 to 36 SMs, two repeats each, medians.

The measurement of 2026-11-22 swept the SMs at N = 4·10⁹ (FP64) and 5·10¹⁰ (FP32): small on purpose, so the runs on
one SM end in minutes, but at that N saving the 5 GB image is a large part of a run on all SMs. A real image needs
more photons (the 1024² image at SNR 10: 3,9·10¹²). Here the sweep is repeated at N = 10¹¹, where one SM takes ~5 min
in FP32, to measure how much of the whole run's speedup comes back when the photons dominate. Each run saves its image
to a scratch folder, as `measure` does. Needs the GPU, ~30 min. Writes results/strong_large_n.txt and .json."""
import json
import os
import statistics

import common
from lab import engine, key_values, part_plans

PHOTONS = 10 ** 11
PRECISION = 32
REPEATS = 2


def one_run(sms):
    config = engine.default_star_config(PHOTONS, size=1024, frames=300, sms=part_plans.on(sms))
    output = common.engine_output(config, "gpu", PRECISION)
    summary = key_values.lines_of_kind(output, "SUMMARY")[0]
    per_sm = key_values.lines_of_kind(output, "SM")
    cycles = max(line.get("CYCLES", 0) for line in per_sm) if per_sm else None
    return {"photons_time": summary["PHOTONS_TIME"], "whole_time": summary["TIME"], "save_time": summary["SAVE_TIME"],
            "cycles": cycles}


def main():
    counts = part_plans.sm_counts()
    rows = {}
    print(f"N = {PHOTONS:.0e}, FP{PRECISION}, 1024², 300 frames, 4 observers, seed 42; {REPEATS} repeats, medians.\n")
    for repeat in range(REPEATS):
        for sms in counts:
            run = one_run(sms)
            rows.setdefault(sms, []).append(run)
            print(f"  repeat {repeat + 1}, {sms:2d} SMs: photons {run['photons_time']:8.2f} s, whole run "
                  f"{run['whole_time']:8.2f} s, save {run['save_time']:5.2f} s", flush=True)
    median = {sms: {key: statistics.median(run[key] for run in runs) for key in ("photons_time", "whole_time",
                                                                               "save_time")}
              for sms, runs in rows.items()}
    one, every = median[1], median[counts[-1]]
    print("\n| SMs | photons (s) | whole run (s) | photons speedup | whole-run speedup | serial share of the run |")
    print("|---|---|---|---|---|---|")
    for sms in counts:
        row = median[sms]
        serial = 1 - row["photons_time"] / row["whole_time"]
        print(f"| {sms} | {row['photons_time']:.2f} | {row['whole_time']:.2f} | "
              f"{one['photons_time'] / row['photons_time']:.2f} | {one['whole_time'] / row['whole_time']:.2f} | "
              f"{serial:.3f} |")
    n = counts[-1]
    speedup = one["whole_time"] / every["whole_time"]
    p = (1 - 1 / speedup) / (1 - 1 / n)
    print(f"\n  whole run, 1 → {n} SMs: {speedup:.1f}×; Amdahl's p from the two ends = {p:.4f}")
    with open(os.path.join(common.RESULTS_FOLDER, "strong_large_n.json"), "w") as file:
        json.dump({"photons": PHOTONS, "precision": PRECISION, "sms": counts, "runs": rows, "median": median,
                   "whole_run_speedup": speedup, "p_two_ends": p}, file, indent=2)


with common.recorded(__file__):
    main()
