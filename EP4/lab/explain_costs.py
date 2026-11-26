from lab.report import code, markdown

from lab import plan_display


def cost_row(data, size, frames, observers):
    return next(row for row in data["rows"] if (row["size"], row["frames"], row["observers"]) == (size, frames,
                                                                                                  observers))


def cost_sentence(row):
    time = plan_display.duration(row["seconds"]) if row["seconds"] else "—"
    passes = f"{row['passes']} pass" + ("es" if row["passes"] and row["passes"] > 1 else "") if row["passes"] \
        else "does not fit"
    return (f"{row['size']}², {row['frames']} frames (nμ {row['nmu']}), {row['observers']} observers: "
            f"N = {row['photons']:.1e}, {time} in FP32, {row['bytes'] / 1e9:.1f} GB ({passes}); blur "
            f"{row['rotation_blur_px']:.0f} px (rotation, equator), {row['pole_blur_px']:.0f} px (polar bin)")


def large_n_row(rows, precision, photons):
    return next(row for row in rows if row["precision"] == precision and row["photons"] == photons)


def large_n_cells(data):
    found = data.get("large_n")
    if not found:
        return []
    rows, fp32, fp64 = found["rows"], found["models"]["fp32"], found["models"]["fp64"]
    top32, mid32, mid64 = large_n_row(rows, 32, 10 ** 13), large_n_row(rows, 32, 10 ** 12), large_n_row(rows, 64,
                                                                                                        10 ** 11)
    return [markdown(f"""
### 6.1 How large an N for the best scaling, and what it costs to measure

**Question.** The whole run (photons + saving the image) scales less than the photons, because the image's serial part
is fixed. How large must N be for the whole run to come close to ideal, and how long would that take to measure?

**Method.** From this measurement: the speed on one SM and on all of them, and the serial part of a run
({fp32['serial_seconds']:.1f} s in FP32, {fp64['serial_seconds']:.1f} s in FP64: setup, copying back and saving the
image). Then T(n) = N / speed(n) + serial, for any N. A strong sweep needs the same N on every SM count, so its cost
is dominated by the run on one SM.
"""), code("""
large = load("costs")["large_n"]
def hours(seconds):
    return f"{seconds:.0f} s" if seconds < 90 else f"{seconds / 60:.0f} min" if seconds < 5400 else f"{seconds / 3600:.1f} h"
table(large["rows"], [("precision", lambda r: f"FP{r['precision']}", None), ("N", "photons", ".0e"),
                      ("1 SM", lambda r: hours(r["one_sm_seconds"]), None),
                      ("all SMs", lambda r: hours(r["all_sms_seconds"]), None),
                      ("whole-run speedup", "whole_run_speedup", ".1f"),
                      ("strong sweep (1 repeat)", lambda r: hours(r["strong_sweep_seconds"]), None),
                      ("weak sweep (1 repeat)", lambda r: hours(r["weak_sweep_seconds"]), None)])
figure("figures/costs_large_n.png")
"""), markdown(f"""
**What it means.**
- The measured points sit on the predicted curve: the whole run's speedup is the photons' speedup diluted by the fixed
  serial part, nothing else.
- FP32 at N = 10¹²: {mid32['whole_run_speedup']:.0f}× on the whole run, and a strong sweep of
  {plan_display.duration(mid32['strong_sweep_seconds'])} (one repeat). At 10¹³: {top32['whole_run_speedup']:.1f}×, but the run
  on one SM alone takes {plan_display.duration(top32['one_sm_seconds'])}.
- FP64 gets there sooner, because each photon costs more: at 10¹¹ it is already {mid64['whole_run_speedup']:.0f}×
  ({plan_display.duration(mid64['strong_sweep_seconds'])} for the sweep).
- The cheap way to show near-ideal scaling at large N is the weak sweep: every point runs about as long as the run on
  all SMs.
""")]


def costs(data):
    showcase, wide = cost_row(data, 1024, 300, 4), cost_row(data, 1024, 300, 7)
    big, sharp_big = cost_row(data, 2048, 300, 4), cost_row(data, 2048, 600, 4)
    return [markdown(f"""
## 6. Resolution and image size: what each one costs (costs)

**Question.** What does a sharper picture cost, and what does a bigger one cost? They are two different axes.

**Axis 1, resolution: the bins, and so the computation.** A photon leaves the star in one direction; the direction
picks its frame (one of `frames` bins of the rotation) and its μ bin (one of nμ bins of μ = cos i). A frame of one
observer collects every photon of its cell, each projected along its own direction, so it **blends the views inside
the cell**: a blur of about R·2π/frames pixels along the rotation, and R·Δi across it, where Δi ≈ (2/nμ)/sin i is the
cell's width in inclination (R = size/2 pixels). Bins equal in μ are equal in photons but not in angle: Δi is
smallest at the equator and largest at the poles (the polar bin spans 0 to ≈ 2/√nμ radians). With nμ = frames/π the
two blurs match at the equator. Finer bins share the photons among more cells, so the photons needed for an SNR are

N = SNR² · nμ · frames · (π/4)·size² · (1 + 2a/3), and the time is passes × N / (photons per second).

**Axis 2, image size: the bytes, and so the memory.** One observer's image is frames × size² counts of 4 bytes; a run
holds all its observers: observers × frames × size² × 4 bytes. When they don't fit in the GPU's memory, the run makes
**passes**, and each pass traces all N photons again: memory turns into time.

**Which knob is on which axis.** The **observers** are only on the memory axis: each one keeps the photons of its
own bin, whatever the others do, so more observers need no more photons, only more memory (and passes). The
**frames** are on both: they sharpen the rotation, cost photons, and multiply the bytes. The **size** is on both:
more pixels need more photons for the same SNR, and more bytes. nμ only costs photons.

**Method.** Not a run: the formulas above with this GPU's measured speed ({data['speed_fp32']:.3g} photons/s in FP32,
{data['speed_fp64']:.3g} in FP64; {data['speed_source']}) and its memory for the image
({data['memory_for_image'] / 1e9:.2f} GB), for SNR {data['snr']} at the limb. The SNR formula is checked by every
`make` (measured = predicted), and the passes by the engine's `--describe`.
"""), code("""
costs = load("costs")
def hours(seconds):
    return "—" if seconds is None else f"{seconds / 60:.1f} min" if seconds < 5400 else f"{seconds / 3600:.1f} h"
table(costs["rows"], [("size", lambda r: f"{r['size']}²", None), ("frames", "frames", None), ("nμ", "nmu", None),
                      ("observers", "observers", None), ("N for the SNR", "photons", ".1e"),
                      ("time FP32", lambda r: hours(r["seconds"]), None),
                      ("time FP64", lambda r: hours(r["seconds_fp64"]), None),
                      ("GB", lambda r: r["bytes"] / 1e9, ".2f"), ("passes", "passes", None),
                      ("blur: rotation (px)", "rotation_blur_px", ".1f"), ("blur: polar bin (px)", "pole_blur_px", ".0f"),
                      ("video (s at 30 fps)", "video_seconds_at_30fps", ".0f")])
figure("figures/costs_compute.png")
figure("figures/costs_memory.png")
"""), markdown(f"""
**What it means.**
- The showcase: {cost_sentence(showcase)}.
- The same with 7 observers: {cost_sentence(wide)}. More observers, the same N: only the memory grew, and with it the
  passes, which each trace all N again.
- Twice the size: {cost_sentence(big)}. Four times the pixels: 4× the photons and 4× the bytes, and the blur doubles in
  pixels (it is the same in angle).
- Twice the size **and** the same blur in pixels: {cost_sentence(sharp_big)}. Twice the frames and twice nμ on top of
  4× the pixels: about 16× the photons of the 1k showcase. Sharpness at a fixed pixel scale grows as size⁴.
- A picture as sharp as its pixels (a blur of 1 px) would need frames ≈ π·size and nμ ≈ size: at 1k about 3200 frames
  and 1019 bins, ~10¹⁴–10¹⁵ photons: out of reach with this algorithm. The honest description of an image is its
  pixels **and** its blur.

""")] + large_n_cells(data) + [markdown("""
**Caveats.** The times are predictions from the measured speed (`make` prints the same prediction and then measures
it). The polar bin is always the blurriest with equal-μ bins; observers away from the exact poles are sharper. An
algorithm that adds every photon to every observer and frame with its exact geometry ("peel-off") would remove the
blur and the 1/(nμ·frames) dilution, but it is not EP2's algorithm.
""")]
