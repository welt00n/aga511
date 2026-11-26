from lab.report import code, markdown


def best_and_full(rows):
    best = min(rows, key=lambda row: row["cycles_vs_baseline"] or 9)
    full = [row for row in rows if row["occupancy"] >= 0.99]
    return best, full[0] if full else None


def instructions_sentence(rows):
    unspilled = [row for row in rows[1:] if not row["spill_bytes"] and row.get("instructions_vs_uncapped")]
    if not unspilled:
        return ""
    row = unspilled[-1]
    return (f" Before any spill, the cap already changes the code: at {row['registers']} registers (0 B spilled) the "
            f"kernel has {row['instructions_vs_uncapped']:.3f}× the instructions, for "
            f"{row['cycles_vs_baseline']:.3f}× the cycles.")


def occupancy(data):
    limits, here = data["device"], data["this_gpu"]
    meaning = []
    for precision in ("fp64", "fp32"):
        best, full = best_and_full(data["rows"][precision])
        launch = data["rows"][precision][0]["occupancy"]
        line = (f"- {precision.upper()}: the uncapped build uses {here[precision]['registers']} registers, so the "
                f"registers allow occupancy {here[precision]['occupancy_at_most']:.2f}"
                + (f"; the launch gets {launch:.2f}, because blocks fit only whole" if launch < here[precision][
                    "occupancy_at_most"] - 0.005 else "")
                + f". The fewest cycles: {best['registers']} registers ({best['cycles_vs_baseline']:.3f}× the "
                f"uncapped cycles, occupancy {best['occupancy']:.2f}).")
        if full:
            line += (f" Full occupancy needs {full['registers']} registers: {full['cycles_vs_baseline']:.3f}× the "
                     f"cycles, with {full['spill_bytes']} bytes spilled to local memory.")
        line += instructions_sentence(data["rows"][precision])
        meaning.append(line)
    targets = "\n".join(
        f"- {target['device']['NAME']} ({target['target']}): FP64 {target['precisions']['fp64']['registers']} registers "
        f"→ occupancy at most {target['precisions']['fp64']['occupancy_at_most']:.2f}; FP32 "
        f"{target['precisions']['fp32']['registers']} → {target['precisions']['fp32']['occupancy_at_most']:.2f} "
        "(compiled here, not run)." for target in data["targets"]) or "- (no other target asked)"
    return [markdown(f"""
## 4. Registers and occupancy (occupancy)

**Question.** The registers each thread needs limit how many warps an SM can hold (the occupancy). Would more warps
per SM make the kernel faster?

**The arithmetic.** An SM has {limits['REGISTERS_PER_SM']} registers and holds at most
{limits['MAX_THREADS_PER_SM']} threads ({limits['MAX_THREADS_PER_SM'] // limits['WARP_SIZE']} warps of
{limits['WARP_SIZE']}). Registers are given per warp, in steps of 8 per thread: a warp of threads needing *r* registers
takes ⌈r/8⌉·8·32. So the warps that fit are {limits['REGISTERS_PER_SM']} / (⌈r/8⌉·8·32), at most
{limits['MAX_THREADS_PER_SM'] // limits['WARP_SIZE']}, and the occupancy is that over
{limits['MAX_THREADS_PER_SM'] // limits['WARP_SIZE']}.

**Method.** Rebuild the kernel with `-maxrregcount` caps; the compiler then keeps fewer values in registers and spills
the rest to local memory. Each cap runs at the same N, the caps interleaved (forward, then backward) so that a clock
drifting during the sweep hits all of them alike. The speed is compared in **cycles of the slowest SM**, which don't
depend on the clock.
"""), code("""
occupancy = load("occupancy")
print("This GPU, uncapped")
table([dict(r, precision=p) for p, r in occupancy["this_gpu"].items()],
      [("precision", "precision", None), ("registers", "registers", None), ("per warp", "registers_per_warp", None),
       ("warps the registers allow", "warps_allowed_by_registers", None), ("of", "max_warps", None),
       ("threads per SM", "threads_per_sm", None), ("occupancy at most", "occupancy_at_most", ".2f")])
for precision, rows in occupancy["rows"].items():
    print(f"The caps, {precision}")
    table(rows, [("cap", "cap", None), ("registers", "registers", None), ("warps allowed", "warps_allowed_by_registers", None),
                 ("occupancy", "occupancy", ".2f"), ("spills (B)", "spill_bytes", None),
                 ("instructions vs uncapped", "instructions_vs_uncapped", ".3f"),
                 ("local stores / loads", lambda r: f"{r.get('local_stores')} / {r.get('local_loads')}", None),
                 ("cycles vs uncapped", "cycles_vs_baseline", ".3f"), ("time vs uncapped", "time_vs_baseline", ".3f"),
                 ("MHz (photons)", "effective_mhz", ".0f"), ("power cap", "power_cap_share", ".0%"),
                 ("same image", "image_equals_baseline", lambda v: "yes" if v else "no")])
figure(occupancy["figure"])
"""), markdown("**What it means.**\n" + "\n".join(meaning) + f"""

Other GPUs, from the compiler alone:
{targets}

**Caveats.** "Power cap" is the share of `nvidia-smi` samples in which the driver held the clock down for power; the
cycles are immune to it, the times are not. On a GPU where the kernel waits on memory or on long latencies, more warps
can hide that wait; where it is bound by its arithmetic units, they can't.
""")]
