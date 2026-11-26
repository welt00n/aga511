import json
import os
import re
import statistics

import common

MEASUREMENTS = os.path.join(common.EP4_FOLDER, "runs", "measure")
A30 = "2026-11-23_16-18-11-pituna-all"
LAPTOP = "2026-11-22_20-25-24-Welton-all"
A30_LOG = os.path.join(common.EP4_FOLDER, "runs", "a30_2026-11-23_16-14-31.log")
WINDOW = 40
STRONG_SWEEPS = ("strong-fp64", "strong-fp32")


def runs_in_order(folder):
    for line in open(os.path.join(MEASUREMENTS, folder, "progress.log")):
        match = re.match(r"(\S+)\s+(\d+)/\d+ (\S+): [\d.]+ s", line)
        if match:
            stamp, number, key = match.groups()
            summary = json.load(open(os.path.join(MEASUREMENTS, folder, "points", key + ".json")))["SUMMARY"]
            yield {"time": stamp[11:19], "number": int(number), "key": key, "sms": summary["COMPUTE_UNITS"],
                   "save": summary["SAVE_TIME"], "photons": summary["PHOTONS_TIME"]}


def spread(label, saves):
    print(f"   {label:34s} {len(saves):4d} runs: median {statistics.median(saves):5.2f} s, "
          f"from {min(saves):5.2f} to {max(saves):5.2f} s")


def saves_over_time(rows):
    for start in range(0, len(rows), WINDOW):
        window = rows[start:start + WINDOW]
        spread(f"runs {start + 1}–{start + len(window)} ({window[0]['time'][:5]}–{window[-1]['time'][:5]})",
               [row["save"] for row in window])


def saves_per_sm_count(rows):
    for sms in sorted({row["sms"] for row in rows}):
        spread(f"on {sms} SMs", [row["save"] for row in rows if row["sms"] == sms])


def describe(folder, title):
    rows = list(runs_in_order(folder))
    print(f"\n{title} ({folder}): saving the 5.03 GB image, in the order the runs were made")
    spread("every run", [row["save"] for row in rows])
    saves_over_time(rows)
    print("   per SM count:")
    saves_per_sm_count(rows)
    return rows


def strong_sweep_keys(folder):
    scaling = json.load(open(os.path.join(MEASUREMENTS, folder, "parts", "scaling.json")))
    for name in STRONG_SWEEPS:
        n = f"n{scaling[name]['photons']:.2e}".replace("e+", "e")
        yield f"gpu{scaling[name]['precision']}-{n}"
        yield f"gpu{scaling[name]['precision']}-sms01-{n}"


def strong_sweep_ends(folder, rows, every_sm):
    keys = set(strong_sweep_keys(folder))
    print(f"\n   the strong sweeps' runs on 1 and {every_sm} SMs (the two ends of the whole-run speedup):")
    for row in rows:
        if row["key"].rsplit("-r", 1)[0] in keys:
            print(f"     {row['time']} run {row['number']:3d} {row['key']:42s} save {row['save']:6.2f} s")


def disk_left():
    machine = json.load(open(os.path.join(MEASUREMENTS, A30, "machine.json")))
    at_start = next(int(re.search(r"(\d+) GB", check["detail"]).group(1))
                    for check in machine["environment"] if check["name"] == "disk")
    later = [(stamp, int(free)) for stamp, free in
             re.findall(r"=== (\S+ \S+) make 2k\n(?:.*\n)*?.*disk: (\d+) GB free", open(A30_LOG).read())]
    print(f"\n   free on pituna's /dados: {at_start} GB when the measurement started (16:18), "
          + ", ".join(f"{free} GB at {stamp[11:16]}" for stamp, free in later)
          + "; our runs kept at most 5 GB at a time")


def whole_run(folder, every_sm):
    scaling = json.load(open(os.path.join(MEASUREMENTS, folder, "parts", "scaling.json")))["strong-fp64"]
    one, every = scaling["phases"]["1"], scaling["phases"][str(every_sm)]
    print(f"\n   FP64 strong sweep, medians of 3 (parts/scaling.json): 1 SM vs {every_sm} SMs")
    for phase in ("photons", "save", "whole"):
        print(f"     {phase:8s} {one[phase]:7.2f} s → {every[phase]:6.2f} s: {one[phase] / every[phase]:5.1f}×")


with common.recorded(__file__):
    print("On the A30 the whole run scaled only 2.9× (FP64, 56 SMs vs 1): the save took ~13 s at 1 and 56 SMs,")
    print("~7 s in between. Is that the SM count, or the moment? Every run's save time, in the order they ran.")
    a30 = describe(A30, "A30, pituna")
    strong_sweep_ends(A30, a30, 56)
    disk_left()
    whole_run(A30, 56)
    laptop = describe(LAPTOP, "Laptop")
    strong_sweep_ends(LAPTOP, laptop, 36)
    whole_run(LAPTOP, 36)
