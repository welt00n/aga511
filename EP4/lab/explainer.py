from lab.report import code, markdown

from lab import (explain_basics, explain_costs, explain_kernel, explain_occupancy, explain_opening, explain_scaling,
                 explain_speed, explain_validation)


def appendix(parts):
    fields = "\n".join(f"| `{name}` | {meaning} |" for name, meaning in explain_basics.POINT_FIELDS.items())
    files = "\n".join(f"- `parts/{name}.json`" for name in parts)
    return [markdown(f"""
## Appendix: the data

**The folder.**
- `run.json`: what was asked (the options, the reference N per binary), the machine, the status.
- `machine.json`: the GPU's limits, the software, the environment checks, the minimum N.
- `plan.json`: every planned run with its prediction (seconds, memory, passes) and its validity.
- `points/<run>.json`: one file per engine run (the name says the binary, the variant, the SMs, N and the repeat).
- `parts/<part>.json`: the analyses, which these tables read:
{files}
- `figures/`: the figures, each with a `.json` of the numbers it plots.
- `progress.log`: each run's measured vs predicted time.

**The fields of a point.**

| field | meaning |
|---|---|
{fields}
""")]


SECTIONS = {"costs": explain_costs.costs, "validation": explain_validation.validation, "speed": explain_speed.speed,
            "kernel": explain_kernel.kernel, "occupancy": explain_occupancy.occupancy,
            "scaling": explain_scaling.scaling_section}
ORDER = ("validation", "speed", "kernel", "occupancy", "scaling", "costs")


def measurement_cells(folder, record, machine, valid):
    parts = explain_basics.load_parts(folder, ORDER)
    cells = explain_opening.opening(record, machine, valid)
    for name in ORDER:
        if name in parts:
            cells += SECTIONS[name](parts[name])
    return cells + appendix(parts)
