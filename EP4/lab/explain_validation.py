from lab.report import code, markdown


def validation(data):
    found = {f"{check['name']}-{check['processor']}{check['precision']}": check for check in data["checks"]}
    independent, precision = found["independent-gpu64"]["data"], found["precision-gpu64"]["data"]
    gpu64, gpu32 = found["gpu-gpu64"]["data"], found["gpu-gpu32"]["data"]
    ratio = precision["noise"] / precision["moved"] if precision["moved"] else float("inf")
    return [markdown("""
## 1. Is the physics right? (validation)

**Question.** Does the GPU compute the same star as the sequential CPU engine, both photon by photon and in the
statistics of the image?

**Method.**
- *GPU vs CPU, the same photons:* the same seed, so the same random numbers; the images compared bit for bit.
- *GPU vs CPU, independent photons:* the same seed, so the same star and spots, but different chunks (each chunk is
  its own random stream): two independent Monte Carlo images of the same star. The χ² of their difference (frames
  summed), per degree of freedom: the same physics gives χ²/dof ≈ 1 (|σ| < 3 passes). Not different seeds: the seed
  also places the spots, so another seed is another star.
- *FP32 vs FP64:* the same seed, so the same photons; the fraction of photons that land in another pixel in FP32,
  next to the Poisson noise per lit pixel.
"""), code("""
checks = load("validation")["checks"]
table(checks, [("check", lambda c: f"{c['name']} ({c['processor']}{c['precision']})", None),
               ("N", lambda c: c["data"].get("photons"), ".1e"),
               ("passed", "passed", lambda v: {True: "yes", False: "NO"}.get(v, "—")),
               ("result", "headline", None)])
"""), markdown(f"""
**What it means.**
- GPU vs the sequential CPU with independent photons: χ²/dof = {independent['chi2_per_dof']:.4f} over
  {independent['dof']} blocks of {independent.get('block_pixels', 1)}×{independent.get('block_pixels', 1)} pixels
  (summed so that each block holds enough photons for the test), {independent['sigma_from_1']:+.2f} σ from 1:
  {'the same physics within the noise' if abs(independent['sigma_from_1']) < 3 else 'the images DIFFER beyond the noise'}.
- FP32 moves {precision['moved']:.2e} of the photons to another pixel; the noise per lit pixel is
  {precision['noise']:.2e}, so the FP32 error is {ratio:.0f}× smaller than the noise. FP32 is
  {precision['speed_ratio']:.1f}× faster than FP64 on this GPU.
- GPU vs CPU, FP64: {'identical, bit for bit' if gpu64['identical'] else f"{gpu64['differing_pixels']} pixels differ"}.
  FP32: {'identical' if gpu32['identical'] else f"{gpu32['moved']:.2e} of the photons moved"} (the GPU's `sinf`,
  `cosf` and fused multiply-adds round differently from the CPU's).

**Caveats.** The χ² test is statistical: about 1 run in 370 fails it by chance. The bit-for-bit results hold for this
build and this seed; they don't depend on N.
""")]
