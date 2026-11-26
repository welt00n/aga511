import os
import statistics
from collections import defaultdict
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from lab import budget, build, figure_style, minimum_n, part_plans, part_results, speeds


def measured_speed(results, settings, precision):
    try:
        group = part_results.one_of(results, settings, precision)
        return statistics.median(result["SUMMARY"]["PHOTONS_PER_SECOND"] for result in group), "measured in this run"
    except LookupError:
        return speeds.speed_of("gpu", precision)[0], "this host's stored speed"


def memory_for_image(results):
    gpu = [result for result in results if result["processor"] == "gpu"]
    if gpu:
        return gpu[0]["SUMMARY"]["MEMORY_FOR_IMAGE"]
    return minimum_n.described("gpu", 32, None, None, "{}")["MEMORY_FOR_IMAGE"]


def compute_figure(rows, path):
    fig, (ax_photons, ax_blur) = plt.subplots(1, 2, figsize=(12, 4.6))
    for size, color in zip(part_plans.COST_SIZES, (figure_style.CYCLES, figure_style.PHOTON_PHASE,
                                                   figure_style.WHOLE_RUN)):
        mine = [row for row in rows if row["size"] == size and row["observers"] == part_plans.COST_OBSERVERS[0]]
        frames = [row["frames"] for row in mine]
        ax_photons.plot(frames, [row["photons"] for row in mine], "o-", color=color, linewidth=2, label=f"{size}²")
        ax_blur.plot(frames, [row["rotation_blur_px"] for row in mine], "o-", color=color, linewidth=2,
                     label=f"{size}²: rotation and equator")
        ax_blur.plot(frames, [row["pole_blur_px"] for row in mine], "o--", color=color, linewidth=1.2,
                     label=f"{size}²: polar bin")
    ax_photons.set_yscale("log")
    ax_blur.set_yscale("log")
    figure_style.styled_axes(ax_photons, f"Photons for SNR {part_plans.COST_SNR} at the limb: N ∝ nμ · frames · size²",
                             "frames (nμ = frames/π)", "photons N")
    figure_style.styled_axes(ax_blur, "The blur those bins leave in the image", "frames (nμ = frames/π)",
                             "blur (pixels)")
    ax_photons.legend(frameon=False, fontsize=8, labelcolor=figure_style.TEXT)
    ax_blur.legend(frameon=False, fontsize=7, labelcolor=figure_style.TEXT, loc="center right")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def memory_figure(rows, memory, path):
    fig, ax = plt.subplots(figsize=(8, 4.6))
    frames = 300
    width = 0.38
    for offset, observers, color in ((-width / 2, part_plans.COST_OBSERVERS[0], figure_style.PHOTON_PHASE),
                                     (width / 2, part_plans.COST_OBSERVERS[1], figure_style.WHOLE_RUN)):
        mine = [row for row in rows if row["frames"] == frames and row["observers"] == observers]
        x = [index + offset for index in range(len(mine))]
        bars = ax.bar(x, [row["bytes"] / 1e9 for row in mine], width * 0.9, color=color,
                      label=f"{observers} observers")
        for bar, row in zip(bars, mine):
            note = f"{row['passes']} pass" + ("es" if row["passes"] and row["passes"] > 1 else "") if row["passes"] \
                else "does not fit"
            ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() * 1.08, note, ha="center", fontsize=8,
                    color=figure_style.TEXT)
    ax.axhline(memory / 1e9, color=figure_style.IDEAL, linestyle=":", linewidth=1.2,
               label=f"memory for the image on this GPU ({memory / 1e9:.1f} GB)")
    ax.set_xticks(range(len(part_plans.COST_SIZES)), [f"{size}²" for size in part_plans.COST_SIZES])
    ax.set_yscale("log")
    plain = matplotlib.ticker.FuncFormatter(lambda value, _: f"{value:g}")
    ax.yaxis.set_major_formatter(plain)
    ax.yaxis.set_minor_formatter(plain)
    figure_style.styled_axes(ax, f"Memory of one run's image ({frames} frames): observers × frames × size² × 4 bytes",
                             "image size", "GB")
    ax.legend(frameon=False, fontsize=8, labelcolor=figure_style.TEXT)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


LARGE_N = (10 ** 11, 10 ** 12, 10 ** 13)


def median_of(group, key):
    return statistics.median(result["SUMMARY"][key] for result in group)


def whole_run_model(results, settings, precision):
    one, every = part_results.one_of(results, settings, precision, sms=1), part_results.one_of(results, settings,
                                                                                               precision)
    serial = statistics.median(result["SUMMARY"]["TIME"] - result["SUMMARY"]["PHOTONS_TIME"] for result in every)
    return {"one_sm": median_of(one, "PHOTONS_PER_SECOND"), "all_sms": median_of(every, "PHOTONS_PER_SECOND"),
            "serial_seconds": serial}


def predicted_scaling(model, photons):
    one = photons / model["one_sm"] + model["serial_seconds"]
    every = photons / model["all_sms"] + model["serial_seconds"]
    sweep = sum(photons / (model["one_sm"] * min(n,
                                                 part_plans.all_sms())) + model["serial_seconds"] for n in part_plans.sm_counts())
    return {"photons": photons, "one_sm_seconds": one, "all_sms_seconds": every, "whole_run_speedup": one / every,
            "strong_sweep_seconds": sweep, "weak_sweep_seconds": len(part_plans.sm_counts()) * every}


def measured_whole_run(results, precision):
    pairs = defaultdict(dict)
    for result in results:
        if result["processor"] == "gpu" and result["precision"] == precision and result["variant"] is None \
                and result["sms"] in (None, 1):
            pairs[result["photons"]].setdefault(result["sms"], []).append(result["SUMMARY"]["TIME"])
    return {photons: statistics.median(times[1]) / statistics.median(times[None])
            for photons, times in sorted(pairs.items()) if 1 in times and None in times}


def large_n_figure(models, measured, path):
    fig, ax = plt.subplots(figsize=(9, 5.2))
    curve = [10 ** (9 + step / 20) for step in range(0, 101)]
    for precision, model in models.items():
        ax.plot(curve, [predicted_scaling(model, n)["whole_run_speedup"] for n in curve],
                color=figure_style.COLORS[precision],
                linewidth=2, label=f"FP{precision}: predicted from the measured speeds and serial part")
        points = measured[precision]
        ax.plot(list(map(float, points)), list(points.values()), "o", color=figure_style.COLORS[precision],
                markersize=8,
                label=f"FP{precision}: measured")
    ax.axhline(part_plans.all_sms(), color=figure_style.IDEAL, linestyle=":", linewidth=1.2,
               label=f"ideal: {part_plans.all_sms()}×")
    for photons in LARGE_N:
        hours = predicted_scaling(models[32], photons)["one_sm_seconds"] / 3600
        ax.annotate(f"FP32 on 1 SM:\n{hours * 60:.0f} min" if hours < 1.5 else f"FP32 on 1 SM:\n{hours:.1f} h",
                    (photons, 3), ha="center", fontsize=8, color=figure_style.TEXT)
    ax.set_xscale("log")
    ax.set_ylim(0, part_plans.all_sms() * 1.1)
    figure_style.styled_axes(ax,
                             "The whole run (photons + saving the image) on all SMs vs one: the larger N, the closer "
                             "to ideal", "photons N", "speedup, whole run")
    ax.legend(frameon=False, fontsize=8, labelcolor=figure_style.TEXT, loc="center right")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def large_n(folder, settings, results):
    models = {precision: whole_run_model(results, settings, precision) for precision in build.PRECISIONS}
    measured = {precision: measured_whole_run(results, precision) for precision in build.PRECISIONS}
    large_n_figure(models, measured, os.path.join(folder, "figures", "costs_large_n.png"))
    rows = [dict(predicted_scaling(models[precision], photons), precision=precision)
            for precision in build.PRECISIONS
            for photons in (part_plans.reference(settings, "gpu", precision), *LARGE_N)]
    return {"models": {f"fp{p}": model for p, model in models.items()},
            "measured_whole_run": {f"fp{p}": {str(n): s for n, s in points.items()} for p, points in measured.items()},
            "rows": rows}


def analyse_costs(folder, settings, results):
    speed32, source = measured_speed(results, settings, 32)
    speed64, _ = measured_speed(results, settings, 64)
    memory = memory_for_image(results)
    rows = []
    for size in part_plans.COST_SIZES:
        for frames in part_plans.COST_FRAMES:
            for observers in part_plans.COST_OBSERVERS:
                row = budget.configuration(size, frames, observers, part_plans.COST_SNR, speed32, memory)
                row["seconds_fp64"] = row["passes"] * row["photons"] / speed64 if row["passes"] else None
                rows.append(row)
    compute_figure(rows, os.path.join(folder, "figures", "costs_compute.png"))
    memory_figure(rows, memory, os.path.join(folder, "figures", "costs_memory.png"))
    found = {"rows": rows, "snr": part_plans.COST_SNR, "speed_fp32": speed32, "speed_fp64": speed64,
             "speed_source": source,
             "memory_for_image": memory}
    try:
        found["large_n"] = large_n(folder, settings, results)
    except LookupError:
        found["large_n"] = None
    return found
