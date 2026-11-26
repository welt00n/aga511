import sys

from lab import minimum_n, prompts


def duration(seconds):
    if seconds < 90:
        return f"{seconds:.0f} s"
    if seconds < 5400:
        return f"{seconds / 60:.0f} min"
    return f"{seconds / 3600:.1f} h"


def part_rows(plan):
    parts = list(dict.fromkeys([part for entry in plan.points() for part in entry["parts"]] +
                               [task["part"] for task in plan.tasks]))
    rows = []
    for part in parts:
        entries = [entry for entry in plan.points() if part in entry["parts"]]
        own = [entry for entry in entries if entry["parts"][0] == part]
        tasks = [task for task in plan.tasks if task["part"] == part]
        photons = [entry["point"]["photons"] for entry in entries]
        verdicts = sorted({entry["validity"] for entry in entries})
        seconds = sum(entry["prediction"]["seconds"] for entry in own) + sum(task["seconds"] for task in tasks)
        span = f"{min(photons):.1e} – {max(photons):.1e}" if photons else "—"
        work = f"{len(entries)} runs" + (f" ({len(entries) - len(own)} shared)" if len(own) < len(entries) else "")
        rows.append((part, work + (f" + {len(tasks)} checks" if tasks else ""), span,
                     ", ".join(verdicts) or "—", duration(seconds)))
    return rows


def plan_lines(plan):
    rows = [("part", "work", "N", "validity", "predicted")] + part_rows(plan)
    widths = [max(len(row[column]) for row in rows) for column in range(5)]
    lines = ["  " + "  ".join(cell.ljust(width) for cell, width in zip(row, widths)) for row in rows]
    lines.insert(1, "  " + "  ".join("-" * width for width in widths))
    peak = max([entry["prediction"]["device_bytes"] for entry in plan.points()] or [0])
    disk = max([entry["prediction"]["disk_bytes"] for entry in plan.points()] or [0])
    lines += ["", f"  total: {duration(plan.total_seconds())}; {len(plan.points())} engine runs "
              f"({len(plan.shared())} shared between parts, run once); at most {peak / 1e9:.2f} GB on the "
              f"device and {disk / 1e9:.2f} GB on disk at a time"]
    sources = sorted({entry["prediction"]["speed_source"] for entry in plan.points()})
    lines.append("  speeds: " + "; ".join(sources))
    for task in plan.tasks:
        lines.append(f"  check {task['name']}: {task['detail']}")
    return lines


def minimum_lines(binaries):
    lines = ["", "  The minimum N for a valid measurement on this machine:"]
    for processor, precision, sms in binaries:
        minimum = minimum_n.minimum_photons(processor, precision, sms)
        on = f"{sms} SM" if sms else "all SMs"
        lines.append(f"    {processor}{precision} on {on}: {minimum['minimum']:.1e} = max({minimum['by_time']:.1e} for "
                     f"{minimum_n.AT_LEAST_SECONDS:g} s at {minimum['speed']:.2e}/s, {minimum['by_work']:.1e} for "
                     f"{minimum_n.AT_LEAST_CHUNKS_PER_THREAD} chunks × {minimum['resident_threads']} resident threads)")
    return lines


def show(title, plan, binaries=()):
    print(f"\n{title}\n")
    print("\n".join(plan_lines(plan) + (minimum_lines(binaries) if binaries else [])))
    invalid = plan.invalid()
    if invalid:
        print(f"\n  WARNING: {len(invalid)} runs are below the minimum N, so this is NOT a valid measurement.")
        print("  " + minimum_n.MINIMUM_RULE)


def confirmed(yes):
    if yes:
        return True
    if not sys.stdin.isatty():
        print("\nNot asked (no terminal): run again with --yes to go ahead.")
        return False
    return prompts.ask_yes("\nGo ahead?", default=True)
