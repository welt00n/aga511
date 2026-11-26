import statistics
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from lab import figure_style, scaling_figures, scaling_laws, scaling_points


def analyse_strong(points, precision, folder, name):
    photons = scaling_points.medians_by(points, scaling_points.by_sms, scaling_points.photon_time)
    totals = scaling_points.medians_by(points, scaling_points.by_sms, scaling_points.whole_run_time)
    cycles = scaling_points.medians_by(points, scaling_points.by_sms, scaling_points.kernel_cycles)
    clocks = scaling_points.medians_by(points, scaling_points.by_sms, scaling_points.sm_clock)
    serial = scaling_points.medians_by(points, scaling_points.by_sms, scaling_points.serial_time)
    sms = sorted(photons)
    if len(sms) < 3 or 1 not in sms:
        return None
    photon_fit = scaling_laws.fit_amdahl(sms, [photons[n] for n in sms])
    total_fit = scaling_laws.fit_amdahl(sms, [totals[n] for n in sms])
    speedup = {n: photons[1] / photons[n] for n in sms}
    total_speedup = {n: totals[1] / totals[n] for n in sms}
    cycle_speedup = {n: cycles[1] / cycles[n] for n in sms if n in cycles and 1 in cycles}
    measured_s = statistics.median(serial.values()) / totals[1]
    clock_during_photons = scaling_points.photon_clock_mhz(cycles, photons)
    phases = scaling_points.phases_by_sms(points)
    scaling_figures.plot_phases(phases, precision, points[0]["photons"], folder)

    fig, (ax_speedup, ax_clock) = plt.subplots(1, 2, figsize=(12, 4.8), gridspec_kw={"width_ratios": [2, 1]})
    curve = np.linspace(1, max(sms), 200)
    ax_speedup.plot(curve, curve, color=figure_style.IDEAL, linewidth=1, linestyle=":", label="ideal: S = n")
    scaling_figures.plot_series(ax_speedup, sms, [speedup[n] for n in sms], figure_style.PHOTON_PHASE,
                                f"photon phase (Amdahl fit p = {photon_fit['p']:.4f})", curve, scaling_laws.amdahl_speedup(photon_fit, curve))
    scaling_figures.plot_series(ax_speedup, sms, [total_speedup[n] for n in sms], figure_style.WHOLE_RUN,
                                f"whole run (Amdahl fit p = {total_fit['p']:.4f})", curve, scaling_laws.amdahl_speedup(total_fit, curve))
    scaling_figures.plot_series(ax_speedup, sorted(cycle_speedup), [cycle_speedup[n] for n in sorted(cycle_speedup)],
                                figure_style.CYCLES,
                                "photon phase in cycles (clock removed)")
    figure_style.styled_axes(ax_speedup,
                             f"Strong scaling, FP{precision}: the same N = {points[0]['photons']:.2e} on n SMs",
                             "SMs (n)", "speedup S(n) = T(1) / T(n)")
    ax_speedup.legend(frameon=False, fontsize=9, labelcolor=figure_style.TEXT)
    scaling_figures.plot_photon_clock(ax_clock, sms, clock_during_photons)

    data = {"precision": precision, "photons": points[0]["photons"], "sms": sms,
            "photon_time": photons, "whole_run_time": totals, "kernel_cycles": cycles, "sm_clock_mhz": clocks,
            "sm_clock_during_photons_mhz": clock_during_photons, "phases": phases,
            "speedup_photon_phase": speedup, "speedup_whole_run": total_speedup, "speedup_cycles": cycle_speedup,
            "amdahl_photon_phase": photon_fit, "amdahl_whole_run": total_fit, "serial_fraction_measured": measured_s}
    figure_style.save_figure(fig, folder, name, data)
    return data


def analyse_weak(points, precision, folder, name):
    photons = scaling_points.medians_by(points, scaling_points.by_sms, scaling_points.photon_time)
    totals = scaling_points.medians_by(points, scaling_points.by_sms, scaling_points.whole_run_time)
    serial = scaling_points.medians_by(points, scaling_points.by_sms, scaling_points.serial_time)
    sms = sorted(photons)
    if len(sms) < 3 or 1 not in sms:
        return None
    scaled = {n: n * photons[1] / photons[n] for n in sms}
    scaled_total = {n: (serial[1] + n * photons[1]) / totals[n] for n in sms}
    efficiency = {n: photons[1] / photons[n] for n in sms}
    photon_fit = scaling_laws.fit_gustafson(sms, [scaled[n] for n in sms])
    total_fit = scaling_laws.fit_gustafson(sms, [scaled_total[n] for n in sms])
    measured_s_prime = serial[max(sms)] / totals[max(sms)]

    fig, (ax_time, ax_speedup) = plt.subplots(1, 2, figsize=(12, 4.8))
    ax_time.axhline(photons[1], color=figure_style.IDEAL, linewidth=1, linestyle=":", label="ideal: constant time")
    scaling_figures.plot_series(ax_time, sms, [photons[n] for n in sms], figure_style.PHOTON_PHASE, "photon phase")
    scaling_figures.plot_series(ax_time, sms, [totals[n] for n in sms], figure_style.WHOLE_RUN, "whole run")
    ax_time.set_ylim(bottom=0)
    figure_style.styled_axes(ax_time, f"Weak scaling, FP{precision}: N grows with the SMs", "SMs (n)", "time (s)")
    ax_time.legend(frameon=False, fontsize=9, labelcolor=figure_style.TEXT)
    curve = np.linspace(1, max(sms), 200)
    ax_speedup.plot(curve, curve, color=figure_style.IDEAL, linewidth=1, linestyle=":", label="ideal: S = n")
    scaling_figures.plot_series(ax_speedup, sms, [scaled[n] for n in sms], figure_style.PHOTON_PHASE,
                                "photon phase: n · T(1, W) / T(n, nW)")
    scaling_figures.plot_series(ax_speedup, sms, [scaled_total[n] for n in sms], figure_style.WHOLE_RUN,
                                f"whole run: (serial + n · photons(1)) / T(n)  (Gustafson fit s′ = {total_fit['s_prime']:.4f})",
                                curve, curve - total_fit["s_prime"] * (curve - 1))
    figure_style.styled_axes(ax_speedup, "Scaled speedup: one SM's time for the n-fold problem / n SMs' time",
                             "SMs (n)",
                             "scaled speedup")
    ax_speedup.legend(frameon=False, fontsize=9, labelcolor=figure_style.TEXT)

    data = {"precision": precision, "sms": sms, "photons": {p["sms"]: p["photons"] for p in points},
            "photon_time": photons, "whole_run_time": totals, "scaled_speedup_photon_phase": scaled,
            "scaled_speedup_whole_run": scaled_total, "efficiency_photon_phase": efficiency,
            "gustafson_photon_phase": photon_fit, "gustafson_whole_run": total_fit,
            "serial_fraction_measured_on_all_sms": measured_s_prime}
    figure_style.save_figure(fig, folder, name, data)
    return data


def analyse_problem_size(points, folder):
    def by_size_and_sms(point):
        return point["photons"], point["sms"]
    photons = scaling_points.medians_by(points, by_size_and_sms, scaling_points.photon_time)
    totals = scaling_points.medians_by(points, by_size_and_sms, scaling_points.whole_run_time)
    every = max(point["sms"] for point in points)
    sizes = sorted({size for size, sms in photons if (size, 1) in photons and (size, every) in photons})
    if not sizes:
        return None
    p_photons = {n: scaling_laws.parallel_fraction(photons[(n, 1)] / photons[(n, every)], every) for n in sizes}
    p_total = {n: scaling_laws.parallel_fraction(totals[(n, 1)] / totals[(n, every)], every) for n in sizes}
    fig, ax = plt.subplots(figsize=(7.5, 5))
    scaling_figures.plot_series(ax, sizes, [p_photons[n] for n in sizes], figure_style.PHOTON_PHASE, "photon phase")
    scaling_figures.plot_series(ax, sizes, [p_total[n] for n in sizes], figure_style.WHOLE_RUN, "whole run")
    ax.set_xscale("log")
    ax.axhline(1, color=figure_style.IDEAL, linewidth=1, linestyle=":")
    figure_style.styled_axes(ax, f"Amdahl's parallel fraction p grows with N (FP32, from 1 and {every} SMs)",
                             "photons N", "p")
    ax.legend(frameon=False, fontsize=9, labelcolor=figure_style.TEXT)
    data = {"sizes": sizes, "p_photon_phase": p_photons, "p_whole_run": p_total,
            "photon_time": {f"{n}_{s}": t for (n, s), t in photons.items()},
            "whole_run_time": {f"{n}_{s}": t for (n, s), t in totals.items()}}
    figure_style.save_figure(fig, folder, "problem_size", data)
    return data
