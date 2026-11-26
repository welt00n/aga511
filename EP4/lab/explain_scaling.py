from lab.report import code, markdown

from lab import explain_basics


def strong_rows_code(label):
    return f"""
strong = load("scaling")["{label}"]
table([{{"sms": n, "photons": strong["photon_time"][str(n)], "whole": strong["whole_run_time"][str(n)],
         "s_photons": strong["speedup_photon_phase"][str(n)], "s_whole": strong["speedup_whole_run"][str(n)],
         "s_cycles": strong["speedup_cycles"].get(str(n)), "mhz": strong["sm_clock_during_photons_mhz"].get(str(n))}}
       for n in strong["sms"]],
      [("SMs", "sms", None), ("photon phase (s)", "photons", ".3f"), ("whole run (s)", "whole", ".3f"),
       ("speedup, photons", "s_photons", ".2f"), ("speedup, whole run", "s_whole", ".2f"),
       ("speedup, cycles", "s_cycles", ".2f"), ("SM clock during the photons (MHz)", "mhz", ".0f")])
"""


PHASES_CODE = """
for precision in (64, 32):
    phases = load("scaling")[f"strong-fp{precision}"]["phases"]
    print(f"Where the whole run goes, FP{precision} (median seconds)")
    table([dict(phases[n], sms=n) for n in phases],
          [("SMs", "sms", None), ("setup", "setup", ".2f"), ("zeroing", "zeroing", ".2f"), ("photons", "photons", ".2f"),
           ("copy back", "copy back", ".2f"), ("save", "save", ".2f"), ("other", "other", ".2f"),
           ("whole run", "whole", ".2f")])
    figure(f"figures/phases_fp{precision}.png")
"""


def strong_meaning(strong, precision):
    every = str(max(strong["sms"]))
    photon, whole = strong["amdahl_photon_phase"], strong["amdahl_whole_run"]
    cycles = strong["speedup_cycles"].get(every)
    return (f"- FP{precision}, N = {strong['photons']:.2e}: {strong['speedup_photon_phase'][every]:.1f}× on {every} SMs "
            f"for the photon phase (Amdahl p = {photon['p']:.4f}), {strong['speedup_whole_run'][every]:.1f}× for the "
            f"whole run (p = {whole['p']:.4f}, ceiling 1/s = {whole['ceiling']:.0f}); in cycles "
            f"{explain_basics.number(cycles)}×, so the difference from the seconds is the clock. The serial share measured from the "
            f"phases: {strong['serial_fraction_measured']:.4f} (fitted: {whole['s']:.4f}).")


def ceiling_sentence(strong, precision):
    every = str(max(strong["sms"]))
    fit = strong["amdahl_whole_run"]
    serial = strong["whole_run_time"][every] - strong["photon_time"][every]
    return (f"- FP{precision}: on {every} SMs a run is {strong['photon_time'][every]:.1f} s of photons and "
            f"{serial:.1f} s of everything else (setup, zeroing, copying back and saving the image), so the whole run "
            f"is {strong['speedup_whole_run'][every]:.1f}× faster than on one SM while the photons are "
            f"{strong['speedup_photon_phase'][every]:.1f}×. Amdahl: s = {fit['s']:.4f}, so the whole run can never "
            f"pass 1/s = {fit['ceiling']:.0f}×, however many SMs.")


def scaling_section(data):
    size = data["problem-size-fp32"]
    sizes = [str(n) for n in size["sizes"]]
    weak_lines = "\n".join(
        f"- FP{p}: on {max(data[f'weak-fp{p}']['sms'])} SMs the efficiency is "
        f"{data[f'weak-fp{p}']['efficiency_photon_phase'][str(max(data[f'weak-fp{p}']['sms']))]:.3f}; Gustafson's "
        f"serial share fitted s′ = {data[f'weak-fp{p}']['gustafson_whole_run']['s_prime']:.4f}, measured "
        f"{data[f'weak-fp{p}']['serial_fraction_measured_on_all_sms']:.4f}." for p in (64, 32))
    return [markdown("""
## 5. Scaling: Amdahl and Gustafson (scaling)

**Question.** How does the time change with the number of SMs, for a fixed problem (strong scaling, Amdahl) and for a
problem that grows with the SMs (weak scaling, Gustafson)?

**Method.** The engine's `--sms n` keeps the work on n SMs. Strong: the same N on every n. Weak: N proportional to n.
Each point is repeated, interleaved; medians are used. Two times are kept: the **photon phase** (the kernel) and the
**whole run** (with the setup, zeroing and saving, which don't get faster with more SMs). Amdahl's law
T(n) = T(1)·(s + p/n) is fitted by least squares; Gustafson's scaled speedup is n − s′(n − 1).

### 5.1 Strong scaling
"""), code(strong_rows_code("strong-fp64") + '\nfigure("figures/strong_fp64.png")'),
            code(strong_rows_code("strong-fp32") + '\nfigure("figures/strong_fp32.png")'),
            code(PHASES_CODE),
            markdown("**What it means.**\n" + strong_meaning(data["strong-fp64"], 64) + "\n" +
                     strong_meaning(data["strong-fp32"], 32)),
            markdown("### 5.2 Weak scaling"),
            code("""
for precision in (64, 32):
    weak = load("scaling")[f"weak-fp{precision}"]
    print(f"FP{precision}")
    table([{"sms": n, "photons": weak["photons"][str(n)], "time": weak["photon_time"][str(n)],
            "whole": weak["whole_run_time"][str(n)], "scaled": weak["scaled_speedup_whole_run"][str(n)],
            "efficiency": weak["efficiency_photon_phase"][str(n)]} for n in weak["sms"]],
          [("SMs", "sms", None), ("N", "photons", ".2e"), ("photon phase (s)", "time", ".3f"),
           ("whole run (s)", "whole", ".3f"), ("scaled speedup", "scaled", ".2f"), ("efficiency", "efficiency", ".3f")])
    figure(f"figures/weak_fp{precision}.png")
    figure(f"figures/strong_vs_weak_fp{precision}.png")
"""), markdown("**What it means.**\n" + weak_lines),
            markdown("### 5.3 Amdahl's ceiling, at valid N: the image is the serial part"),
            code('figure("figures/amdahl_ceiling_fp64.png")\nfigure("figures/amdahl_ceiling_fp32.png")'),
            markdown("**What it means.**\n" + ceiling_sentence(data["strong-fp64"], 64) + "\n" +
                     ceiling_sentence(data["strong-fp32"], 32) + """
- The photons are the parallel part; the image is the serial part: one disk saves it, one PCIe link copies it, and
  that time doesn't shrink with the SMs. The bigger the image, the lower the ceiling.
"""),
            markdown("### 5.4 p(N): the parallel fraction grows with the problem (valid N only)"),
            code("""
size = load("scaling")["problem-size-fp32"]
table([{"n": int(n), "p_photons": size["p_photon_phase"][str(n)], "p_whole": size["p_whole_run"][str(n)]}
       for n in size["sizes"]], [("N", "n", ".0e"), ("p, photon phase", "p_photons", ".5f"), ("p, whole run", "p_whole", ".5f")])
figure("figures/problem_size.png")
"""),
            markdown(f"""
**What it means.** Amdahl's p is not a property of the program alone: from N = {float(sizes[0]):.0e} to
{float(sizes[-1]):.0e} it goes from {size['p_photon_phase'][sizes[0]]:.3f} to {size['p_photon_phase'][sizes[-1]]:.5f}
for the photon phase, and from {size['p_whole_run'][sizes[0]]:.3f} to {size['p_whole_run'][sizes[-1]]:.4f} for the
whole run. The work grows with N; the serial part (the image) doesn't, so the more photons, the larger the share
that the SMs can share.

**Caveats.** On many SMs in FP32 the clock falls under the power cap, so seconds understate the scaling; the cycles
don't (the "speedup, cycles" column). Every run here is above the minimum N: none is too short to be a measurement.
""")]
