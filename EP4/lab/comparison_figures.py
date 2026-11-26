import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from lab import figure_style


def speed_figure(rows, names, path):
    fig, ax = plt.subplots(figsize=(8, 3.8))
    width = 0.8 / len(names)
    for index, name in enumerate(names):
        values = [next((row["photons_per_second"] or 0 for row in rows
                        if row["machine"] == name and row["precision"] == precision), 0) for precision in (64, 32)]
        ax.bar(np.arange(2) + index * width, values, width * 0.9, color=figure_style.MACHINE_COLORS[index % 4],
               label=name)
    ax.set_xticks(np.arange(2) + width * (len(names) - 1) / 2, ["FP64", "FP32"])
    ax.set_yscale("log")
    figure_style.styled_axes(ax, "Photons per second on all SMs", "", "photons / s")
    ax.legend(frameon=False, fontsize=8, labelcolor=figure_style.TEXT)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def strong_figure(measured, path):
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.6))
    for ax, precision in zip(axes, (64, 32)):
        for index, each in enumerate(each for each in measured if "scaling" in each["parts"]):
            strong = each["parts"]["scaling"][f"strong-fp{precision}"]
            ax.plot(strong["sms"], [strong["speedup_photon_phase"][str(n)] for n in strong["sms"]], "o-",
                    color=figure_style.MACHINE_COLORS[index % 4], linewidth=2, label=each["name"])
        top = max([max(each["parts"]["scaling"]["strong-fp64"]["sms"]) for each in measured
                   if "scaling" in each["parts"]] or [1])
        ax.plot([1, top], [1, top], color=figure_style.IDEAL, linestyle=":", linewidth=1, label="ideal")
        figure_style.styled_axes(ax, f"Strong scaling, FP{precision}, photon phase", "SMs", "speedup")
        ax.legend(frameon=False, fontsize=8, labelcolor=figure_style.TEXT)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def occupancy_figure(measured, path):
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.6))
    for ax, precision in zip(axes, ("fp64", "fp32")):
        for index, each in enumerate(each for each in measured if "occupancy" in each["parts"]):
            rows = each["parts"]["occupancy"]["rows"][precision]
            ax.plot([row["registers"] for row in rows], [1 / row["cycles_vs_baseline"] for row in rows], "o-",
                    color=figure_style.MACHINE_COLORS[index % 4], linewidth=2, label=each["name"])
        ax.axhline(1, color=figure_style.IDEAL, linestyle=":", linewidth=1)
        figure_style.styled_axes(ax, f"{precision.upper()}: speed in cycles vs the compiler's choice",
                                 "registers per thread (capped)", "speed vs uncapped")
        ax.legend(frameon=False, fontsize=8, labelcolor=figure_style.TEXT)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
