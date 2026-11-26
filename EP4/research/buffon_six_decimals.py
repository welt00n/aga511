import math
import os
import re
import statistics

import common
from lab import engine

EP3_FOLDER = os.path.join(common.EP4_FOLDER, "..", "EP3")
EP3_RUNS = {64: "2026-11-08_20-36-22-gpu-fp64", 32: "2026-11-08_21-28-23-gpu-fp32"}
SEEDS = {64: [42], 32: [42, 43, 44]}
SIX_DECIMALS = 1e-6
WARM_UP_NEEDLES = 10 ** 11


def ep3_model(precision):
    text = open(os.path.join(EP3_FOLDER, "runs", EP3_RUNS[precision], "summary.txt")).read()
    k = float(re.search(r"k = ([\d.]+) ±", text).group(1))
    a = float(re.search(r"a = ([\d.]+) ±", text).group(1))
    b = float(re.search(r"b = \(([\d.]+) ± [\d.]+\)e(-?\d+)", text).group(1)) * 10.0 ** int(
        re.search(r"b = \([\d.]+ ± [\d.]+\)e(-?\d+)", text).group(1))
    return k, a, b


def build_ep3():
    folder = common.scratch_folder("buffon_six_decimals")
    binary = os.path.join(folder, "buffon")
    common.run([engine.NVCC, os.path.join(EP3_FOLDER, "buffon.cu"), "-o", binary, "-O2", "-arch=native"])
    return binary


def throw(binary, needles, seed, precision):
    output = common.run([binary, "-n", needles, "-s", seed, "-p", precision, "-m", 0])
    return {key: value for key, value in (item.split("=", 1) for item in output.split() if "=" in item)}


def measure(binary, precision):
    k, a, b = ep3_model(precision)
    needles = round((k / SIX_DECIMALS) ** 2)
    predicted = a + b * needles
    print(f"\nFP{precision}: EP3's fit (run {EP3_RUNS[precision]}): error = {k}/√N, T = {a} s + {b:.4g} s × N")
    print(f"   6 decimals (error 1e-6) need N = ({k}/1e-6)² = {needles:.3e} needles: predicted {predicted:.1f} s")
    throw(binary, WARM_UP_NEEDLES, 1, precision)
    times = []
    for seed in SEEDS[precision]:
        row = throw(binary, needles, seed, precision)
        pi, sigma, seconds = float(row["PI"]), float(row["SIGMA"]), float(row["TIME"])
        times.append(seconds)
        print(f"   seed {seed}: π = {pi:.9f} ± {sigma:.2e}, off by {pi - math.pi:+.2e} ({(pi - math.pi) / sigma:+.1f}σ); "
              f"{seconds:.1f} s on {row['SMS_USED']} SMs at {row['CLOCK_MHZ']} MHz")
    measured = statistics.median(times)
    print(f"   measured {measured:.1f} s (median of {len(times)}) vs predicted {predicted:.1f} s: ratio {measured / predicted:.3f}")


with common.recorded(__file__):
    print("EP3's slide says 6 decimals of π take 14 min in FP64 and 51 s in FP32 on the laptop's GPU. Those are")
    print("predictions of EP3's measured model (error = k/√N, T = a + bN), whose largest runs had 3.2e10 (FP64) and")
    print("1e11 (FP32) needles. Here EP3's engine (EP3/buffon.cu as committed, built as buffon.py builds it) runs")
    print("that N directly, on all SMs, after a warm-up.")
    binary = build_ep3()
    for precision in (32, 64):
        measure(binary, precision)
