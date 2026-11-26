import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from lab import build, compiled_kernel, device, figure_style, instruction_mix, occupancy, part_plans, part_results


def occupancy_figure(rows_by_precision, limits, path):
    fig, axes = plt.subplots(2, 1, figsize=(8, 7.5), sharex=True)
    registers = list(range(24, 129))
    axes[0].step(registers, [occupancy.occupancy_allowed_by_registers(r, limits) for r in registers], where="post",
                 color=figure_style.IDEAL, linewidth=1.2, label="what the registers allow")
    for precision in build.PRECISIONS:
        rows = rows_by_precision[f"fp{precision}"]
        x = [row["registers"] for row in rows]
        axes[0].plot(x, [row["occupancy"] for row in rows], "o", color=figure_style.COLORS[precision], markersize=8,
                     label=f"FP{precision}: the launch")
        axes[1].plot(x, [1 / row["cycles_vs_baseline"] for row in rows], "o-", color=figure_style.COLORS[precision],
                     linewidth=2,
                     markersize=7, label=f"FP{precision}")
    axes[1].axhline(1, color=figure_style.IDEAL, linewidth=1, linestyle=":")
    figure_style.styled_axes(axes[0], "Occupancy: the registers per thread decide how many warps fit", "",
                             f"occupancy (warps resident / {occupancy.max_warps(limits)})")
    figure_style.styled_axes(axes[1], "Speed in cycles (the clock removed), vs the compiler's own choice",
                             "registers per thread (after the cap)", "speed vs uncapped")
    for ax in axes:
        ax.legend(frameon=False, fontsize=8, labelcolor=figure_style.TEXT)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def add_instruction_counts(rows, precision):
    for row in rows:
        cap = None if row["cap"] == "none" else row["cap"]
        row.update(instruction_mix.instruction_count(build.binary_path("gpu", precision,
                                                                       part_plans.register_variant(cap))))
    uncapped = rows[0]["instructions"]
    for row in rows:
        row["instructions_vs_uncapped"] = row["instructions"] / uncapped


def analyse_occupancy(folder, settings, results):
    limits = device.limits()
    rows = {}
    for precision, caps in part_plans.REGISTER_CAPS.items():
        base = part_results.one_of(results, settings, precision)
        rows[f"fp{precision}"] = [
            dict(part_results.run_row(part_results.one_of(results, settings, precision,
                                                          part_plans.register_variant(cap)), base), cap=cap or "none",
                 spill_bytes=compiled_kernel.spill_bytes(precision, part_plans.register_variant(cap)) or 0)
            for cap in caps]
        for row in rows[f"fp{precision}"]:
            row["warps_allowed_by_registers"] = occupancy.warps_allowed_by_registers(row["registers"], limits)
        add_instruction_counts(rows[f"fp{precision}"], precision)
    occupancy_figure(rows, limits, os.path.join(folder, "figures", "registers_and_occupancy.png"))
    targets = [compiled_kernel.target_occupancy(target) for target in settings["targets"]]
    here = {f"fp{p}": occupancy.occupancy_row(rows[f"fp{p}"][0]["registers"], rows[f"fp{p}"][0]["spill_bytes"], limits)
            for p in build.PRECISIONS}
    return {"device": limits, "this_gpu": here, "rows": rows, "targets": targets,
            "figure": "figures/registers_and_occupancy.png"}
