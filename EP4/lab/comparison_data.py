import os

from lab import explain_basics, explainer, files, paths


def measurement(folder):
    record = files.read_json(os.path.join(folder, "run.json"))
    if record["kind"] != "measure" or record["status"] != "done":
        raise ValueError(f"{folder} is not a finished measurement ({record['kind']}, {record['status']})")
    machine = files.read_json(os.path.join(folder, "machine.json"))
    parts = explain_basics.load_parts(folder, explainer.ORDER)
    name = (machine["gpu"] or {}).get("NAME", record["host"])
    return {"folder": os.path.relpath(folder, paths.RUNS_FOLDER), "name": name, "record": record, "machine": machine,
            "parts": parts}


def baseline_row(each, precision):
    rows = each["parts"].get("kernel", {}).get("variants", {}).get(f"fp{precision}", [])
    return next((row for row in rows if row["variant"] == "baseline"), None)


def speed_of(each, precision, one_sm=False):
    rows = each["parts"].get("speed", {}).get("rows", [])
    return next((row["photons_per_second"]["median"] for row in rows
                 if row["precision"] == precision and (row["sms"] == 1) == one_sm), None)


def machine_row(each):
    gpu = each["machine"]["gpu"] or {}
    return {"name": each["name"], "folder": each["folder"], "host": each["record"]["host"],
            "code": each["record"]["code_hash"], "started": each["record"]["started"], "sms": gpu.get("SMS"),
            "cc": gpu.get("COMPUTE_CAPABILITY"), "threads_per_sm": gpu.get("MAX_THREADS_PER_SM"),
            "registers_per_sm": gpu.get("REGISTERS_PER_SM"),
            "driver": each["machine"].get("driver"), "nvcc": each["machine"].get("nvcc")}


def speed_rows(measured):
    rows = []
    for each in measured:
        sms = (each["machine"]["gpu"] or {}).get("SMS")
        for precision in (64, 32):
            speed, base = speed_of(each, precision), baseline_row(each, precision)
            clock = base["effective_mhz"] if base else None
            rows.append({"machine": each["name"], "precision": precision, "photons_per_second": speed,
                         "per_sm": speed / sms if speed and sms else None,
                         "per_sm_per_ghz": speed / sms / (clock / 1e3) if speed and sms and clock else None,
                         "clock_mhz": clock, "power_w": base["power_w"] if base else None,
                         "power_cap_share": base["power_cap_share"] if base else None,
                         "one_sm": speed_of(each, precision, one_sm=True)})
    return rows


def scaling_rows(measured):
    rows = []
    for each in measured:
        found = each["parts"].get("scaling")
        if not found:
            continue
        for precision in (64, 32):
            strong, weak = found[f"strong-fp{precision}"], found[f"weak-fp{precision}"]
            every = str(max(strong["sms"]))
            rows.append({"machine": each["name"], "precision": precision, "sms": int(every),
                         "strong_speedup": strong["speedup_photon_phase"][every],
                         "strong_p": strong["amdahl_photon_phase"]["p"], "whole_p": strong["amdahl_whole_run"]["p"],
                         "cycles_speedup": strong["speedup_cycles"].get(every),
                         "weak_efficiency": weak["efficiency_photon_phase"][every],
                         "s_prime": weak["gustafson_whole_run"]["s_prime"]})
    return rows


def occupancy_rows(measured):
    rows = []
    for each in measured:
        found = each["parts"].get("occupancy")
        if not found:
            continue
        for precision in ("fp64", "fp32"):
            caps = found["rows"][precision]
            best = min(caps, key=lambda row: row["cycles_vs_baseline"] or 9)
            rows.append({"machine": each["name"], "precision": precision, "registers": caps[0]["registers"],
                         "occupancy": caps[0]["occupancy"], "best_registers": best["registers"],
                         "best_occupancy": best["occupancy"], "best_cycles": best["cycles_vs_baseline"]})
    return rows


def digest_rows(measured):
    binaries = sorted({binary for each in measured for binary in each["parts"].get("validation", {})
                       .get("digests", {})})
    rows = []
    for binary in binaries:
        digests = [each["parts"].get("validation", {}).get("digests", {}).get(binary) for each in measured]
        rows.append({"binary": binary, **{each["name"]: digest for each, digest in zip(measured, digests)},
                     "identical": len(set(digests)) == 1 and None not in digests})
    return rows
