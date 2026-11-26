from lab.report import code, markdown

from lab import explain_basics


def scene_sentence(by_name):
    ratios = [by_name[p]["scene_in_global"]["time_vs_baseline"] for p in ("fp64", "fp32")]
    measured = f"{explain_basics.times(ratios[0])} the time in FP64, {explain_basics.times(ratios[1])} in FP32"
    if all(explain_basics.about_one(ratio, 0.03) for ratio in ratios):
        return (f"Constant vs global memory for the scene: no difference ({measured}). Every thread of a warp reads the "
                "same scene value at the same time, which the constant cache broadcasts, and L1 serves just as well.")
    return f"Constant vs global memory for the scene: {measured}."


def fma_sentence(by_name):
    fp64 = by_name["fp64"]["no_fma"]
    measured = (f"No FMA (separate multiply and add): {explain_basics.times(fp64['time_vs_baseline'])} the time in FP64, "
                f"{explain_basics.times(by_name['fp32']['no_fma']['time_vs_baseline'])} in FP32")
    if fp64["image_equals_baseline"]:
        return measured + "; the FP64 image is the same: fusing changed no photon's pixel here."
    return measured + "; the FP64 image changes, because a fused multiply-add rounds once instead of twice."


def sections_sentence(by_name, top):
    ratios = [by_name[p]["sections"]["time_vs_baseline"] for p in ("fp64", "fp32")]
    cost = (f"The section timers cost {explain_basics.times(ratios[0])} (FP64) and {explain_basics.times(ratios[1])} (FP32)"
            + (": almost nothing." if all(explain_basics.about_one(r) for r in ratios) else ": measuring changes what is measured."))
    return (cost + f" The largest section is *{top['fp64']['name']}* ({top['fp64']['share']:.0%} of the cycles, FP64) "
            f"and *{top['fp32']['name']}* ({top['fp32']['share']:.0%}, FP32).")


def kernel(data):
    by_name = {precision: {row["variant"]: row for row in data["variants"][precision]} for precision in ("fp64",
                                                                                                         "fp32")}
    top = {precision: max(data["sections"][precision], key=lambda s: s["share"]) for precision in ("fp64", "fp32")}
    return [markdown("""
## 3. What the kernel is made of (kernel)

**Question.** What does the compiler make of `trace_photons`, and which changes to it matter?

**Method.** The resources come from the compiler (`ptxas -v`) and the CUDA runtime (`cudaFuncGetAttributes`, the
occupancy API). The instruction mix counts the instructions in the kernel's machine code (SASS) by the unit that runs
them. Each variant is a rebuild with one change, run at the same N as the baseline:
- `scene_in_global`: the scene in global memory instead of constant memory;
- `no_fma`: no fused multiply-adds (`--fmad=false`);
- `sections`: timers around each piece of the photon (cycles per section), to see where the time goes.
"""), code("""
kernel = load("kernel")
print("Resources")
table([dict(r, precision=p) for p, r in kernel["resources"].items()],
      [("precision", "precision", None), ("registers", "registers", None), ("spills (B)", "spill_bytes", None),
       ("constant (B)", "constant_bytes", None), ("threads/block", "threads_per_block", None),
       ("blocks/SM", "blocks_per_sm", None), ("occupancy", "occupancy", ".2f")])
mix = kernel["instruction_mix"]
units = sorted({unit for counts in mix.values() for unit in counts})
print("Instruction mix (static: instructions in the code, not how often they run)")
table([dict({"unit": unit}, **{name: counts.get(unit, 0) for name, counts in mix.items()}) for unit in units],
      [("unit", "unit", None)] + [(name, name, None) for name in mix])
for precision, rows in kernel["variants"].items():
    print(f"Variants, {precision}")
    table(rows, [("variant", "variant", None), ("registers", "registers", None), ("spills (B)", "spill_bytes", None),
                 ("kernel (s)", lambda r: r["kernel_time"]["median"], ".3f"),
                 ("time vs baseline", "time_vs_baseline", ".3f"), ("cycles vs baseline", "cycles_vs_baseline", ".3f"),
                 ("same image", "image_equals_baseline", lambda v: "yes" if v else "no")])
for precision, sections in kernel["sections"].items():
    print(f"Where the time goes, {precision} (cycles per section, the sections build)")
    table(sorted(sections, key=lambda s: -s["share"]), [("section", "name", None), ("share", "share", ".1%")])
"""), markdown(f"""
**What it means.**
- Registers: {data['resources']['fp64']['registers']} (FP64) and {data['resources']['fp32']['registers']} (FP32),
  spills {data['resources']['fp64']['spill_bytes']} / {data['resources']['fp32']['spill_bytes']} bytes; the launch
  gives occupancy {data['resources']['fp64']['occupancy']:.2f} / {data['resources']['fp32']['occupancy']:.2f}
  (section 4 explains why).
- {scene_sentence(by_name)}
- {fma_sentence(by_name)}
- {sections_sentence(by_name, top)}

**Caveats.** The mix is static: a `NOP` or an FP64 instruction in a branch that never runs is counted like any other
(`research/nop_runs.py`, `research/fp64_in_fp32_kernel.py`). Times are medians of the repeats; their spread is in
`parts/kernel.json`.
""")]
