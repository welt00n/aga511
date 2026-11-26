import os

from lab import build, part_plans, scaling, scaling_figures


def scaling_points(results, label):
    total = part_plans.all_sms()
    return [dict(result, sms=result["sms"] or total) for result in results if label in result["parts"]]


def analyse_scaling(folder, settings, results):
    figures = os.path.join(folder, "figures")
    found = {}
    for precision in build.PRECISIONS:
        found[f"strong-fp{precision}"] = scaling.analyse_strong(scaling_points(results, f"strong-fp{precision}"),
                                                                precision, figures, f"strong_fp{precision}")
        found[f"weak-fp{precision}"] = scaling.analyse_weak(scaling_points(results, f"weak-fp{precision}"),
                                                            precision, figures, f"weak_fp{precision}")
        scaling_figures.plot_strong_vs_weak(found[f"strong-fp{precision}"], found[f"weak-fp{precision}"], precision,
                                            figures)
        scaling_figures.plot_amdahl_ceiling(found[f"strong-fp{precision}"], precision, figures)
    found["problem-size-fp32"] = scaling.analyse_problem_size(scaling_points(results, "problem-size-fp32"), figures)
    return found
