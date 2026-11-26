from lab.report import code, markdown


def speed(data):
    every, ratio = data["all_sms"], data["all_sms_over_one_sm"]
    rows = {(row["precision"], row["sms"] == 1): row for row in data["rows"]}
    efficiency = {p: ratio[f"fp{p}"] / every for p in (64, 32)}
    return [markdown(f"""
## 2. How fast is the GPU, one SM and all of them? (speed)

**Question.** Photons per second on one SM and on all {every}, in FP64 and FP32. The unit of comparison is the SM:
the GPU against itself, not against another processor.

**Method.** The measured star (its image is in the opening, under *The machine*), the same N on one SM and on all of
them, repeated. The speed is N over the photon phase alone (the kernel): setup and save are left out. The one-SM run
is also the first point of the strong sweep (section 5).
"""), code("""
speed = load("speed")
table(speed["rows"], [("precision", lambda r: f"FP{r['precision']}", None), ("SMs", "sms", None), ("N", "photons", ".1e"),
                      ("photons/s (median)", lambda r: r["photons_per_second"]["median"], ".3g"),
                      ("min – max", lambda r: f"{r['photons_per_second']['min']:.3g} – {r['photons_per_second']['max']:.3g}", None),
                      ("SM clock during the photons (MHz)", "clock_during_photons_mhz", ".0f"),
                      ("power (W)", "power_w", ".0f"),
                      ("power cap", "power_cap_share", ".0%"), ("repeats", lambda r: r["photons_per_second"]["repeats"], None)])
figure("figures/speed.png")
"""), markdown(f"""
**What it means.**
- One SM: {rows[(64, True)]['photons_per_second']['median']:.3g} photons/s in FP64,
  {rows[(32, True)]['photons_per_second']['median']:.3g} in FP32.
- All {every} SMs: {rows[(64, False)]['photons_per_second']['median']:.3g} in FP64 ({ratio['fp64']:.1f}× one SM, so each
  SM keeps {efficiency[64]:.0%} of its one-SM speed), {rows[(32, False)]['photons_per_second']['median']:.3g} in FP32
  ({ratio['fp32']:.1f}×, {efficiency[32]:.0%}).
- FP32 over FP64: {data['fp32_over_fp64']['one_sm']:.1f}× on one SM, {data['fp32_over_fp64']['all_sms']:.1f}× on all
  of them. This GPU has few FP64 units per SM, so an FP64 photon costs far more than an FP32 one.

**Caveats.** With every SM busy in FP32 the GPU reaches its power limit and lowers its clock, so the speed per SM falls
(the SM clock column); section 5 shows the same scaling in cycles, without the clock.
""")]
