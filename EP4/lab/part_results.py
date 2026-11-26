import statistics
from collections import defaultdict

from lab import part_plans, plan


def without_repeat(result):
    return plan.key(dict({name: result[name] for name in ("processor", "precision", "sms", "photons", "variant",
                                                          "star")}, repeat=0))


def grouped(results):
    groups = defaultdict(list)
    for result in results:
        groups[without_repeat(result)].append(result)
    return groups


def kernel_time(result):
    return sum(kernel["KERNEL_TIME"] for kernel in result["KERNEL"]) or result["SUMMARY"]["PHOTONS_TIME"]


def kernel_cycles(result):
    return sum(sms["CYCLES"] for sms in result["SMS"]) or None


def spread(values):
    middle = statistics.median(values)
    return {"median": middle, "min": min(values), "max": max(values),
            "spread": (max(values) - min(values)) / middle if middle else 0.0, "repeats": len(values)}


def monitor(results, name):
    values = [result["GPU_MONITOR"].get(name) for result in results if result["GPU_MONITOR"].get(name) is not None]
    return statistics.median(values) if values else None


def one_of(results, settings, precision, variant=None, sms=None):
    photons = part_plans.reference(settings, "gpu", precision)
    for group in grouped(results).values():
        each = group[0]
        if (each["processor"], each["precision"], each["variant"], each["sms"], each["photons"]) == \
                ("gpu", precision, variant, sms, photons):
            return group
    raise LookupError(f"no gpu{precision} {variant or 'baseline'} run on {sms or 'all'} SMs at N = {photons:.1e}")


def run_row(group, baseline_group=None):
    first = group[0]["SUMMARY"]
    times = spread([kernel_time(result) for result in group])
    cycles = [kernel_cycles(result) for result in group if kernel_cycles(result)]
    row = {"photons": group[0]["photons"], "registers": first.get("REGISTERS_PER_THREAD"),
           "occupancy": first.get("OCCUPANCY"), "threads_per_block": first.get("THREADS_PER_BLOCK"),
           "blocks_per_sm": first.get("BLOCKS_PER_UNIT"), "kernel_time": times,
           "photons_per_second": group[0]["photons"] / times["median"],
           "cycles": statistics.median(cycles) if cycles else None,
           "effective_mhz": statistics.median(c / kernel_time(r) / 1e6 for r, c in zip(group,
                                                                                       cycles)) if cycles else None,
           "sm_clock_mhz": monitor(group, "SM_CLOCK_MHZ_MEDIAN"), "power_w": monitor(group, "POWER_W_MEDIAN"),
           "power_cap_share": monitor(group, "POWER_CAP_SHARE"), "image_digest": group[0]["IMAGE_DIGEST"],
           "same_image_every_repeat": len({result["IMAGE_DIGEST"] for result in group}) == 1}
    if baseline_group:
        base = run_row(baseline_group)
        row["time_vs_baseline"] = times["median"] / base["kernel_time"]["median"]
        row["cycles_vs_baseline"] = row["cycles"] / base["cycles"] if row["cycles"] and base["cycles"] else None
        row["image_equals_baseline"] = row["image_digest"] == base["image_digest"]
    return row
