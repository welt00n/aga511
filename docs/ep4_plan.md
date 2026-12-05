# EP4 only: one outline for the TCD and the talk

**Decided on 2026-11-28.** The TCD is due on 2026-12-08; it is delivered on Tuesday 2026-12-01, right after the talk. Only EP4, the star, matters now. EP3 leaves the talk (it stays in `cuda_class/deck_old` and in git). The TCD and the talk of Tuesday 2026-12-01 follow one outline: the TCD explains every bit of EP4 in full, and the talk walks the same sections, one or two slides each. No new analyses, except one on Philox's streams; everything else is reviewing and explaining what exists. The review behind this choice: [presentation_review.md](presentation_review.md).

## How each bit is reviewed

Every section of the outline goes through the same five steps, and is ticked here when done:

1. **The code**, read against the physics or the design: every function the section names, line by line. Any mismatch is fixed or written down.
2. **The derivation**, done again from the start, whenever there is one (the limb mixture, the direction cosines, the SNR formula, the chord test, the impact parameter, Amdahl's p).
3. **The numbers**, each checked against the file it comes from, as in the audit of 2026-11-25.
4. **The TCD section:** the idea, the equations, the code excerpt, the figure, the result, the caveats.
5. **The slides and their script:** one or two slides per section, with the notes saying the section aloud, in the same PC, phone and script setup as now.

## The outline

Chapter = act of the talk. The minutes are for the talk; the TCD has no limit.

### 0. Introdução (talk: 2 slides, ~3 min)
| § | the bit | what it explains | the evidence |
|---|---|---|---|
| 0.1 | the assignment | the professor's project: the image of a spotted star by Monte Carlo, photons from the surface to observers, a video of the rotation (`EP2/docs/02 - projeto.pdf`, slides 14–16) | — |
| 0.2 | from EP2 to EP4 | EP2: the sequential C program, 100×100 images and 10¹¹ photons in a day (EP2 report, p. 4). EP4: the same physics, checked against EP2, on the GPU, 1024² and 2048² images with 10¹³ photons. The four questions of the work: is it right, how fast, how does it scale, what does it cost | `runs/make/…-2048-…`, the ladder |

**Done 2026-11-28:** written ([00_introducao.md](https://github.com/welt00n/aga511/blob/main/tcd/00_introducao.md)); slides and script in `parts/10_introducao.html`, `notes/10_introducao.md`.

### 1. A estrela: o modelo e o Monte Carlo (talk: 10 slides, ~14 min)
| § | the bit | what it explains | the code to review | the evidence |
|---|---|---|---|---|
| 1.1 | Monte Carlo | the fundamental principle: P(x) is uniform on [0, 1], so a sample solves ξ = P(x) | — | professor's slides 3–5 |
| 1.2 | the point on the surface | z = 2ξ₁ − 1 and φ = 2πξ₂ give a uniform point on the sphere (equal areas in z: Archimedes); √(1 − z²) without cancellation | `photon.cuh` `sample_surface_point`; `real.cuh` `sine_from_cosine` | professor's slide 19; `precision.md` §8 |
| 1.3 | the limb darkening | I(μ) = I₀(1 + aμ); the emitted direction weighs I(μ)·μ (projected area); normalised p(μ) = 6(μ + aμ²)/(3 + 2a); the mixture w·2μ + (1 − w)·3μ², w = 3/(3 + 2a); μ = √ξ or ∛ξ by inversion | `scene.cu` `build_scene` (w); `photon.cuh` `sample_emission_mu` | the EP2 report, p. 2–3 (the derivation is yours) |
| 1.4 | the direction | φ′ = 2πξ; the direction cosines (u, v, w) from μ′, φ′ and the point, term by term | `photon.cuh` `sample_emission_direction` | professor's slides 20, 22 |
| 1.5 | the spots | umbra blocks, penumbra lets 60% through (`ξ ≤ 0.6`); the test by squared chord (no `acos` per photon); the spots placed at random without overlapping, from Philox subsequence 2⁶⁴ − 1 | `scene.cu` `place_spots`, `chord_squared`; `photon.cuh` `escapes_spots` | the EP2 report's sentence to correct (it says 0.6 discards) |
| 1.6 | the observers | the sphere cut into boxes Ω = 4π/(N_μ N_φ); `imu` from w, `iphi` from atan2(v, u); the frames are the φ boxes: the star never rotates, the azimuth of escape is the phase; EP4 keeps only the chosen μ boxes (the observers), n_μ odd so the equator is a box centre | `photon.cuh` `observer_bin`, `bin_index`; `observers.cu`; `options.cu` `nmu_from_frames`; `work.cu` `assign_pass_observers` | professor's slides 23–24; walkthrough piece 11 |
| 1.7 | the impact parameter | the two rotations (about z by φ, then about y′ by 90° − acos w) bring the observer onto x″; (y″, z″) is the point on the sky; then the pixel (ix, iy), which was left as an exercise | `photon.cuh` `pixel_index` | professor's slides 25–27 (the Fortran) |
| 1.8 | the image | `image[observer][frame][iy][ix]`, one count per photon, integers | `image.cu`; `gpu_image.cuh` | professor's slide 27 |
| 1.9 | how many photons | counts are Poisson, so SNR = √counts; the expected count per pixel N/(n_μ·frames) · (4/size²) · (1 + aμ)/(π(1 + 2a/3)), whose denominator is the disk's integrated brightness; N for an SNR at the limb; the blur of the boxes (11 px at the equator, 105 px in the polar box at 1024², 300 frames) | `lab/snr.py`, `lab/blur.py`, `lab/budget.py` | the ladder: measured = predicted within 1% from 10⁹ to 10¹³; the 2048² run's SNR |
| 1.10 | the physics checked | EP4's sequential engine against EP2's program, with independent photons | — | χ²/dof = 1.0033 over 10 350 pixels (+0.24σ), `runs/checks/2026-11-22_11-29-37-ep2-cpu64` (code `72b86b63cbf7`) |

**Done 2026-11-28:** the five steps for all ten sections. Reviewed (every equation matches the code; the findings are in the roadmap's log), written ([01_estrela.md](https://github.com/welt00n/aga511/blob/main/tcd/01_estrela.md)), slides and script in `parts/20_estrela.html` (diagrams by `make_star_diagrams.py`), `notes/20_estrela.md`. Two additions to the evidence: the spots' blocked share, 0.412228% against 0.412227% predicted (`research/spot_fractions.py`); and the EP2 check, retired from the code on 2026-11-22, is cited as the record of its last run.

### 2. A implementação sequencial (talk: 7 slides, ~8 min)
| § | the bit | what it explains | the code to review | the evidence |
|---|---|---|---|---|
| 2.1 | the program | the engine (C++/CUDA) computes, the lab (Python) runs and analyses; one file, one job | `main.cu`, `processor.cuh`, `run/pass.cu`; `code_guide.md` | — |
| 2.2 | the photon as a pure function | `trace_photon`: 5 steps, 5 or 6 uniforms, returns a pixel and writes nothing; the Scene prepared once; the same function on the CPU and the GPU | `photon.cuh` `trace_photon`; `scene.cu` | the share of time per step (`parts/kernel.json`, sections) |
| 2.3 | why Philox | a stateful generator (EP2's) cannot be split among threads reproducibly; a counter-based one can: counter + key → 128 bits; our CPU copy of cuRAND's | `random/rng.cuh` (`philox_round`, `philox4x32_10`, `philox_init`, `philox_skip_subsequences`, `philox_next_block`, `philox_next`) | Random123's test vectors (`--test-rng`) |
| 2.4 | the chunk | 1 024 photons = one subsequence; the chunk loop; any division of the chunks gives the same image | `work.cu` `chunk_count`; `cpu.cu` `simulate_chunk`, `trace_pass`; `options.cu` (`--chunk-size`, `--first-chunk`, `--last-chunk`) | halves = whole run, bit for bit (`test`) |
| 2.5 | the image and the memory | counts in host memory, touched before timing; observers per pass from the memory; passes trace all photons again; files written whole | `image.cu`, `work.cu`, `observer_files.cu`, `files.cuh`, `pass.cu` | 1 pass = 4 passes, bit for bit; `jobs_and_passes.md` |
| 2.6 | two precisions | `real` is `double` or `float`; two builds of one source | `real.cuh`; `lab/build.py` (`-DSTAR_FP32`) | FP32 vs FP64: 7.2·10⁻⁴ of the photons move (`parts/validation.json`) |
| 2.7 | the sequential time | one core: the time per photon, and the phases of a run | `run/pass.cu` (the phases) | `research/cpu_baseline.py`; `runs/speeds.json` |

**Done 2026-11-29:** reviewed (nothing to fix), written ([02_sequencial.md](https://github.com/welt00n/aga511/blob/main/tcd/02_sequencial.md)), slides and script in `parts/30_sequencial.html`, `notes/30_sequencial.md`. No CPU speed in FP32 was ever measured, so 2.7 gives FP64 only.

### 3. A implementação em CUDA (talk: 9 slides, ~12 min)
| § | the bit | what it explains | the code to review | the evidence |
|---|---|---|---|---|
| 3.1 | what runs in parallel | photons are independent; the only shared things are the image, the queue and the tallies | — | — |
| 3.2 | persistent threads and the queue | one grid fills the GPU once; each thread takes the next chunk with `atomicAdd`; who finishes first takes more | `gpu_kernel.cuh` `take_next_chunk`, `take_chunks_until_none_left` | the work per SM (`SmWork`) |
| 3.3 | the kernel | three layers: `trace_photons` (the mask, the queue, 4 atomics at the end), the queue, `trace_chunk` (`curand_init(seed, chunk, 0)`, `trace_photon`, `tally_photon`) | `gpu_kernel.cuh` | — |
| 3.4 | the same random numbers | cuRAND's Philox on the GPU = our copy on the CPU, bit for bit, for chunks 0, 1, 1 000 003 and 2³² + 5 | `random/gpu_rng.cuh`, `gpu_rng_test.cu` | `--test-rng` output |
| 3.5 | **the streams never meet** | the counter's layout: the chunk in the upper 64 bits, the draws in the lower; a fixed key makes Philox a bijection; a chunk would need 2⁶⁶ numbers to reach its neighbour and uses ≤ 5 138; measured: no correlation between chunks, counts per chunk Poissonian | `rng.cuh`; `research/chunk_streams.py` | **the new Philox analysis (below)** |
| 3.6 | the memory | the photon in registers; the star in `__constant__` (all threads read the same address); the image in global memory with one `atomicAdd` per photon (a histogram too big for shared memory); integer counts, so any order gives the same image; a pinned buffer, one observer copied back at a time | `gpu_kernel.cuh` (`gpu_scene`), `gpu_image.cu(h)`, `gpu.cu` | constant vs global: 0.996× / 1.007× cycles (`parts/kernel.json`) |
| 3.7 | the launch | the occupancy API picks the block from the registers; registers → warps (4 quarters of the register file) → occupancy; a cooperative launch | `gpu_launch.cuh`; `lab/occupancy.py` | 80 registers → 24 warps → 0.50 (laptop); 102 → 16 → 0.25 (A30) |
| 3.8 | the SM mask | every block reads `%smid`; blocks on SMs not chosen return at once: the same launch on 1 to 36 SMs | `gpu_sms.cu(h)` | 1 SM = 36 SMs, bit for bit |
| 3.9 | precision on the GPU | FMA and the math library change the last bit; FP64 still lands on the same pixel, FP32 sometimes not | `real.cuh`; the `no_fma` variant | GPU = CPU in FP64, bit for bit; FP32 3·10⁻⁴ moved |
| 3.10 | the validation, in six levels | the generator (1–3), the division (4), the physics (5), the statistics (6) | `lab/checks.py`, `lab/testing.py` | `main.py test`; `parts/validation.json`; laptop = A30 (`compare`) |

**Done 2026-11-29:** reviewed (nothing to fix in the code), written ([03_cuda.md](https://github.com/welt00n/aga511/blob/main/tcd/03_cuda.md)), slides and script in `parts/40_cuda.html`, `notes/40_cuda.md`. 3.6 corrected with the A30 (constant vs global is occupancy there); 3.8's evidence is now `research/sm_mask_same_image.py`. The Philox analysis is done too (2026-11-29): `research/philox_streams.py`, its figure in 3.5 and a slide after "Os pedaços nunca repetem números"; the Salmon et al. citation checked in the paper (the abstract: BigCrush, for all their counter-based generators).

### 4. As análises (talk: 14 slides, ~20 min)
Each analysis is reviewed for its **method** (what runs, the N, the repeats, the statistic), its **result**, and its **caveats**, then written.

| § | the analysis | the result | the source |
|---|---|---|---|
| 4.1 | **the lab: how a measurement is made** | the products (`test`, `make`, `measure`, `compare`), the six experiments of `measure` and what each answers, the minimum N, repeats and medians, cycles as well as seconds | `main.py`, `lab/part_plans.py`, `lab/minimum_n.py` |
| 4.2 | correctness | the table of bit-for-bit results and the χ² tests | `test`, `parts/validation.json`, `compare` |
| 4.3 | **Philox's streams** (new) | the figure and the numbers of 3.5 | `research/chunk_streams.py`, extended |
| 4.4 | speed | photons/s per precision and GPU; FP32/FP64 16.6× (laptop), 1.8× (A30); the `NOP`s that wait for 2 FP64 units | `parts/speed.json`, `parts/kernel.json`, `research/nop_runs.py`, `compare` |
| 4.5 | inside the kernel | the time of each step of a photon; constant vs global memory; FMA | `parts/kernel.json` |
| 4.6 | occupancy | register caps: no gain on the laptop, 14% on the A30, and why | `parts/occupancy.json` (both) |
| 4.7 | strong scaling | photons 36.3× and the whole run 19.3× (FP64, 36 SMs); the phases; seconds and cycles; the clock | `parts/scaling.json` (charts redrawn in Portuguese by `tcd/make_figures.py`: `amdahl_laptop`, `fases`); `research/clock_reasons.py` |
| 4.8 | p(N) and weak scaling | p of the whole run 0.921 → 0.980; weak efficiency ~1 (Gustafson) | `parts/scaling.json` (`tcd/make_figures.py`: `p_de_n`) |
| 4.9 | the A30 | 56 SMs: 48.7× on photons; the whole run held by a shared disk | the A30 measurement; `research/a30_save_noise.py`; Friday's run did not happen, and is parked ([roadmap §5](roadmap.md#5-left-over-parked)) |
| 4.10 | costs | resolution vs memory; passes; the whole run at large N | `parts/costs.json` (`tcd/make_figures.py`: `custos`) |
| 4.11 | the results | the 2048² image; the SNR ladder | `runs/make/…` |
| 4.12 | a fair comparison | the SM as the unit; one SM against one CPU core | `parts/speed.json`; `research/cpu_baseline.py` |

**Done 2026-11-29:** reviewed and written ([04_analises.md](https://github.com/welt00n/aga511/blob/main/tcd/04_analises.md)); part 5 reworked (`parts/50_analises.html`): the EP3 slide out, a slide on how a measurement is made, the A30's 2048² time kept as a prediction (the run was interrupted, and the user could not go back to IAG). Three of its slides moved to the Extras for time.

### 5. Conclusão (talk: 3 slides, ~3 min)
What worked, the three lessons, the limits (pixel-sharp images need another algorithm; the serial part is the image), and how to reproduce every number. The TCD adds an appendix: the commands, the code map (`code_guide.md`), the research scripts.

**The talk:** ~45 slides, ~60 min, with the extras after "Obrigado" for questions.

**Done 2026-11-29:** chapter 5 and the appendices written; part 6 rebuilt; the talk timed: 54 presented slides reading in 45 min (`PART_MINUTES` [1, 2, 14, 10, 11, 12, 4]), plus 7 extras after "Obrigado".

## The Philox analysis (the one new piece)

`research/chunk_streams.py` already measures the streams. Two additions:
1. **A figure:**
   - the correlation between chunk c and chunk c + d against d (1 to 4096, and 2³²), with its ±2σ band;
   - the photons recorded per chunk against a Poisson histogram;
   - the counter's layout drawn beside them.
2. **A battery on the order the GPU actually consumes,** chunk 0's i-th number, then chunk 1's, and so on: equidistribution, serial pairs and triples, gaps, runs, and birthday spacings.

Both run on the CPU and add nothing to the engine. The citation for Philox's own quality (Salmon et al., SC '11, which reports it passes TestU01's BigCrush) gets checked in the paper before it is quoted. An external battery (TestU01 or PractRand) stays for after Tuesday: it needs a download, which needs your OK, and hours to run.

## The schedule

| day | the work |
|---|---|
| **Sat 28** | the skeletons: the TCD's chapters with their headings; the deck re-cut to EP4 (EP3 and the part-1 recap out; the five acts' dividers and minutes). Chapter 1, the star: reviewed, written, slides. **Done** |
| **Sun 29** | chapters 2 and 3, reviewed, written, slides; the Philox analysis (script, figure). Then, ahead of plan, chapters 4 and 5, the appendices, the TCD built, the deck timed. **Done** |
| **Mon 30** | the layout review: the charts redrawn in Portuguese (`tcd/make_figures.py`), 17 figures in the TCD with an abstract, a list of figures and the references (41 pages); the deck's charts, Roteiro and small text. **Done** |
| **Tue 1** | read-through, a timed rehearsal, the delivery |

## Defaults (unless you say otherwise)
- **The TCD:** in Portuguese, like the EP2 report and the slides. Written in Markdown in `tcd/` at the root of the repository, one file per chapter, and built to PDF with pandoc and tectonic (already installed: the measurement reports use them). Equations in LaTeX; figures from `runs/`.
- **The deck:** `cuda_class/deck` rebuilt around the five chapters, with the same tools: `aula.html` on the PC, `tablet.html` on the phone, `roteiro.html` for the full script.
- **The CLI:** explained in §4.1 as it is. The two light changes of the review (experiments by name, `--photons`) wait until after Tuesday.
