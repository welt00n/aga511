import math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from lab import figure_style, scaling_laws, scaling_points


def plot_series(ax, x, y, color, label, fit_x=None, fit_y=None):
    ax.plot(x, y, color=color, linewidth=2, marker="o", markersize=6, label=label)
    if fit_x is not None:
        ax.plot(fit_x, fit_y, color=color, linewidth=1.5, linestyle="--", alpha=0.8)


CLOCK_STEP_MHZ = 500


def plot_photon_clock(ax, sms, clock, xlim=None):
    values = [scaling_points.at(clock, n) for n in sms]
    ax.plot(sms, values, color=figure_style.PHOTON_PHASE, linewidth=2, marker="o", markersize=6)
    low = math.floor(min(values) / CLOCK_STEP_MHZ) * CLOCK_STEP_MHZ
    ax.set_ylim(low, max(low + CLOCK_STEP_MHZ, math.ceil(max(values) / CLOCK_STEP_MHZ) * CLOCK_STEP_MHZ))
    if xlim:
        ax.set_xlim(0, xlim)
    figure_style.styled_axes(ax, "SM clock during the photons (cycles ÷ time)", "SMs (n)", "MHz")


def plot_phases(phases, precision, photons, folder):
    shown = [min(phases), max(phases)]
    names = [name for name, _ in scaling_points.PHASES] + ["other"]
    fig, ax = plt.subplots(figsize=(11, 3.2))
    for row, n in enumerate(shown):
        left = 0.0
        for name in names:
            share = phases[n][name] / phases[n]["whole"]
            ax.barh(row, share, left=left, color=figure_style.PHASE_COLORS[name], height=0.55, edgecolor="white",
                    label=name if row == 0 else None)
            if share > 0.06:
                ax.text(left + share / 2, row, f"{name}\n{phases[n][name]:.1f} s", ha="center", va="center",
                        fontsize=9, color="white" if name in ("photons", "save") else figure_style.TEXT)
            left += share
    ax.set_yticks(range(len(shown)), [f"{n} SM" + ("s" if n > 1 else "") + f"\n{phases[n]['whole']:.1f} s"
                                      for n in shown])
    ax.set_xlim(0, 1)
    ax.invert_yaxis()
    ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1))
    figure_style.styled_axes(ax, f"Where the whole run goes, FP{precision}, N = {photons:.1e}: share of each phase",
                             "share of the whole run", "")
    ax.legend(frameon=False, fontsize=8, labelcolor=figure_style.TEXT, ncol=len(names), loc="upper center",
              bbox_to_anchor=(0.5, -0.32))
    figure_style.save_figure(fig, folder, f"phases_fp{precision}", {str(n): phases[n] for n in phases})


def plot_strong_vs_weak(strong, weak, precision, folder):
    fig, ax = plt.subplots(figsize=(7.5, 5))
    curve = np.linspace(1, max(strong["sms"]), 200)
    ax.plot(curve, curve, color=figure_style.IDEAL, linewidth=1, linestyle=":", label="ideal")
    sms = strong["sms"]
    plot_series(ax, sms, [strong["speedup_whole_run"][n] for n in sms], figure_style.WHOLE_RUN,
                "strong (Amdahl): the same problem, more SMs")
    sms = weak["sms"]
    plot_series(ax, sms, [weak["scaled_speedup_whole_run"][n] for n in sms], figure_style.PHOTON_PHASE,
                "weak (Gustafson): a bigger problem with more SMs")
    figure_style.styled_axes(ax, f"Strong vs weak scaling, FP{precision}, whole run", "SMs (n)", "speedup")
    ax.legend(frameon=False, fontsize=9, labelcolor=figure_style.TEXT)
    figure_style.save_figure(fig, folder, f"strong_vs_weak_fp{precision}", {"strong": strong["speedup_whole_run"],
                                                                            "weak": weak["scaled_speedup_whole_run"]})


CEILING_MARGIN = 1.1


def photon_fit_line(fit, curve):
    if fit["s"] <= 0:
        return (f"photon phase, in seconds; fit p = {fit['p']:.4f} > 1, not extended",)
    return f"photon phase, in seconds; Amdahl fit p = {fit['p']:.4f}", curve, scaling_laws.amdahl_speedup(fit, curve)


def plot_amdahl_ceiling(strong, precision, folder):
    fig, (ax, ax_clock) = plt.subplots(1, 2, figsize=(12, 5.2), gridspec_kw={"width_ratios": [2, 1]})
    sms = strong["sms"]
    photon_fit, whole_fit = strong["amdahl_photon_phase"], strong["amdahl_whole_run"]
    reach = math.ceil(CEILING_MARGIN * max(sms) / 10) * 10
    curve = np.linspace(1, reach, 300)
    ax.plot(curve, curve, color=figure_style.IDEAL, linewidth=1, linestyle=":", label="ideal: S = n")
    plot_series(ax, sms, [scaling_points.at(strong["speedup_photon_phase"], n) for n in sms], figure_style.PHOTON_PHASE,
                *photon_fit_line(photon_fit, curve))
    plot_series(ax, sms, [scaling_points.at(strong["speedup_cycles"], n) for n in sms], figure_style.CYCLES,
                "photon phase, in cycles (the clock removed)")
    plot_series(ax, sms, [scaling_points.at(strong["speedup_whole_run"], n) for n in sms], figure_style.WHOLE_RUN,
                f"whole run, in seconds; Amdahl fit p = {whole_fit['p']:.4f}", curve, scaling_laws.amdahl_speedup(whole_fit, curve))
    ax.axhline(whole_fit["ceiling"], color=figure_style.WHOLE_RUN, linewidth=1, linestyle=":",
               label=f"whole run's ceiling 1/s = {whole_fit['ceiling']:.0f}, however many SMs")
    ax.axvline(max(sms), color=figure_style.GRID, linewidth=1.5)
    ax.set_xlim(0, reach)
    ax.set_ylim(0, reach)
    figure_style.styled_axes(ax,
                             f"Amdahl's ceiling, FP{precision}, N = {strong['photons']:.1e}: measured up to {max(sms)} SMs, "
                             f"the fits beyond", "SMs (n)", "speedup S(n) = T(1) / T(n)")
    ax.legend(frameon=False, fontsize=9, labelcolor=figure_style.TEXT, loc="best")
    plot_photon_clock(ax_clock, sms, strong["sm_clock_during_photons_mhz"], xlim=max(sms) * 1.05)
    figure_style.save_figure(fig, folder, f"amdahl_ceiling_fp{precision}",
                             {"photon_phase": strong["speedup_photon_phase"], "cycles": strong["speedup_cycles"],
                              "whole_run": strong["speedup_whole_run"], "amdahl_photon_phase": photon_fit,
                              "amdahl_whole_run": whole_fit, "sm_clock_during_photons_mhz": strong["sm_clock_during_photons_mhz"]})
