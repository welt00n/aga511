import statistics
from collections import defaultdict


def photon_time(point):
    return point["SUMMARY"]["PHOTONS_TIME"]


def whole_run_time(point):
    return point["SUMMARY"]["TIME"]


def kernel_cycles(point):
    return point["SMS"][0]["CYCLES"] if point["SMS"] else None


def sm_clock(point):
    return point["GPU_MONITOR"].get("SM_CLOCK_MHZ_MEDIAN")


def serial_time(point):
    return whole_run_time(point) - photon_time(point)


PHASES = (("setup", "SETUP_TIME"), ("zeroing", "ZERO_TIME"), ("photons", "PHOTONS_TIME"),
          ("copy back", "COPY_TIME"), ("save", "SAVE_TIME"))


def phase_time(key):
    return lambda point: point["SUMMARY"].get(key)


def medians_by(points, key, measure):
    groups = defaultdict(list)
    for point in points:
        value = measure(point)
        if value is not None:
            groups[key(point)].append(value)
    return {group: statistics.median(values) for group, values in sorted(groups.items())}


def by_sms(point):
    return point["sms"]


def photon_clock_mhz(cycles, photons):
    return {n: cycles[n] / photons[n] / 1e6 for n in photons if n in cycles}


def at(series, n):
    return series[n] if n in series else series[str(n)]


def phases_by_sms(points):
    medians = {name: medians_by(points, by_sms, phase_time(key)) for name, key in PHASES}
    totals = medians_by(points, by_sms, whole_run_time)
    phases = {}
    for n, whole in totals.items():
        times = {name: medians[name].get(n) or 0.0 for name, _ in PHASES}
        phases[n] = dict(times, other=max(0.0, whole - sum(times.values())), whole=whole)
    return phases
