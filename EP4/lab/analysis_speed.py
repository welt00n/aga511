import os
import statistics
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from lab import build, figure_style, part_plans, part_results


def speed_label(row):
    return f"FP{row['precision']}, {row['sms']} SM" + ("s" if row["sms"] > 1 else "")


def speed_figure(rows, path):
    fig, ax = plt.subplots(figsize=(7.5, 3.4))
    values = [row["photons_per_second"]["median"] for row in rows]
    ax.barh([speed_label(row) for row in rows], values, color=[figure_style.COLORS[row["precision"]] for row in rows],
            height=0.5)
    ax.set_xscale("log")
    for row, value in enumerate(values):
        ax.text(value * 1.15, row, f"{value:.2g}", va="center", color=figure_style.TEXT, fontsize=9)
    ax.invert_yaxis()
    figure_style.styled_axes(ax, "Photons per second, photon phase: one SM and all SMs", "photons / s", "")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def speed_row(group, precision):
    cycles = [part_results.kernel_cycles(result) for result in group if part_results.kernel_cycles(result)]
    photon_times = [result["SUMMARY"]["PHOTONS_TIME"] for result in group]
    return {"precision": precision, "sms": group[0]["SUMMARY"]["COMPUTE_UNITS"], "photons": group[0]["photons"],
            "photons_per_second": part_results.spread([result["SUMMARY"]["PHOTONS_PER_SECOND"] for result in group]),
            "cycles": statistics.median(cycles) if cycles else None,
            "clock_during_photons_mhz": statistics.median(cycles) / statistics.median(photon_times) / 1e6
            if cycles else None,
            "sm_clock_mhz": part_results.monitor(group, "SM_CLOCK_MHZ_MEDIAN"), "power_w": part_results.monitor(group,
                                                                                                                "POWER_W_MEDIAN"),
            "power_cap_share": part_results.monitor(group, "POWER_CAP_SHARE")}


def analyse_speed(folder, settings, results):
    rows = [speed_row(part_results.one_of(results, settings, precision, sms=sms), precision)
            for precision in build.PRECISIONS for sms in (1, None)]
    speed = {(row["precision"], row["sms"] == 1): row["photons_per_second"]["median"] for row in rows}
    every = part_plans.all_sms()
    speed_figure(rows, os.path.join(folder, "figures", "speed.png"))
    return {"rows": rows, "all_sms": every,
            "all_sms_over_one_sm": {f"fp{p}": speed[(p, False)] / speed[(p, True)] for p in build.PRECISIONS},
            "fp32_over_fp64": {"one_sm": speed[(32, True)] / speed[(64, True)],
                               "all_sms": speed[(32, False)] / speed[(64, False)]}}
