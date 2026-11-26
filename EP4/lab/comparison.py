import os
from lab.report import code, markdown  # noqa: E402

from lab import comparison_data, comparison_figures, files, report, runs


def cells(data):
    names = [machine["name"] for machine in data["machines"]]
    same_code = len({machine["code"] for machine in data["machines"]}) == 1
    speeds = {(row["machine"], row["precision"]): row for row in data["speeds"]}
    first = names[0]
    ratio_lines = "\n".join(
        f"- {name} vs {first}, FP{p}: {speeds[(name, p)]['photons_per_second'] / speeds[(first, p)]['photons_per_second']:.2f}× "
        f"the photons per second; per SM per GHz "
        + (f"{speeds[(name, p)]['per_sm_per_ghz'] / speeds[(first, p)]['per_sm_per_ghz']:.2f}×"
           if speeds[(name, p)]['per_sm_per_ghz'] and speeds[(first, p)]['per_sm_per_ghz'] else "—")
        for name in names[1:] for p in (64, 32)
        if speeds.get((name, p), {}).get("photons_per_second") and speeds.get((first, p), {}).get("photons_per_second"))
    digests = data["digests"]
    digest_line = ("- " + "; ".join(f"{row['binary']}: {'identical' if row['identical'] else 'different'}"
                                    for row in digests)) if digests else "- (no digests)"
    return [markdown(f"""
# EP4 comparison: {' vs '.join(names)}

**What this is.** The measurements of several machines side by side, read from their own folders (listed below).
Each one ran the same `measure` with the same engine code{'' if same_code else ' — **NOT the same engine code: see the table**'}.
"""), code("""
data = load("comparison")
table(data["machines"], [("machine", "name", None), ("SMs", "sms", None), ("cc", "cc", None),
                         ("threads/SM", "threads_per_sm", None), ("registers/SM", "registers_per_sm", None),
                         ("code", "code", None), ("driver", "driver", None), ("folder", "folder", None)])
"""), markdown("""
## Speed

Photons per second on all SMs (the photon phase); per SM; and per SM per GHz, which removes the number of SMs and the
clock and leaves what one SM does per cycle.
"""), code("""
table(data["speeds"], [("machine", "machine", None), ("FP", "precision", None),
                       ("photons/s", "photons_per_second", ".3g"), ("per SM", "per_sm", ".3g"),
                       ("per SM per GHz", "per_sm_per_ghz", ".3g"), ("clock (MHz)", "clock_mhz", ".0f"),
                       ("power (W)", "power_w", ".0f"), ("power cap", "power_cap_share", ".0%"),
                       ("one SM", "one_sm", ".3g")])
figure("figures/speeds.png")
"""), markdown("**What it means.**\n" + (ratio_lines or "- one machine only")), markdown("## Scaling"), code("""
table(data["scaling"], [("machine", "machine", None), ("FP", "precision", None), ("SMs", "sms", None),
                        ("strong speedup", "strong_speedup", ".1f"), ("Amdahl p (photons)", "strong_p", ".4f"),
                        ("Amdahl p (whole run)", "whole_p", ".4f"), ("speedup in cycles", "cycles_speedup", ".1f"),
                        ("weak efficiency", "weak_efficiency", ".3f"), ("Gustafson s′", "s_prime", ".4f")])
figure("figures/strong.png")
"""), markdown("## Registers and occupancy"), code("""
table(data["occupancy"], [("machine", "machine", None), ("precision", "precision", None),
                          ("registers", "registers", None), ("occupancy", "occupancy", ".2f"),
                          ("fewest cycles at", "best_registers", None), ("its occupancy", "best_occupancy", ".2f"),
                          ("its cycles vs uncapped", "best_cycles", ".3f")])
figure("figures/occupancy.png")
"""), markdown("## The same images?\n\nA fixed run (N = 10⁸, the measured star) on each machine, its images hashed. "
               "Identical hashes mean identical images, bit for bit.\n\n" + digest_line), code("""
table(data["digests"], [("binary", "binary", None)] + [(m["name"], m["name"], None) for m in data["machines"]]
      + [("identical", "identical", lambda v: "yes" if v else "NO")])
""")]


def unique_names(measured):
    plain = [each["name"] for each in measured]
    for each in measured:
        if plain.count(each["name"]) > 1:
            each["name"] = f"{each['name']} ({each['record']['started'].replace('T', ' ')[:16]})"


def compare(folders):
    measured = [comparison_data.measurement(folder) for folder in folders]
    unique_names(measured)
    names = [each["name"] for each in measured]
    data = {"machines": [comparison_data.machine_row(each) for each in measured],
            "speeds": comparison_data.speed_rows(measured),
            "scaling": comparison_data.scaling_rows(measured), "occupancy": comparison_data.occupancy_rows(measured), "digests": comparison_data.digest_rows(measured)}
    label = "-vs-".join(each["record"]["host"] for each in measured)
    with runs.Run("compare", label, {"measurements": [each["folder"] for each in measured]}) as run:
        os.makedirs(run.path("parts"), exist_ok=True)
        os.makedirs(run.path("figures"), exist_ok=True)
        files.save_json(data, run.path("parts", "comparison.json"))
        comparison_figures.speed_figure(data["speeds"], names, run.path("figures", "speeds.png"))
        comparison_figures.strong_figure(measured, run.path("figures", "strong.png"))
        comparison_figures.occupancy_figure(measured, run.path("figures", "occupancy.png"))
        _, document = report.write_report("EP4 comparison: " + " vs ".join(names), cells(data), run.folder)
        lines = [f"**The report:** [{os.path.basename(document)}]({os.path.basename(document)}), "
                 "[report.ipynb](report.ipynb)", ""] + [f"- {row['name']}: `{row['folder']}`" for row in data["machines"]]
        run.finish(f"{' vs '.join(names)}: see the report", lines,
                   ["figures/speeds.png", "figures/strong.png", "figures/occupancy.png"])
    return True
