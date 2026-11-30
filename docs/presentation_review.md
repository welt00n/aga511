# Review for Tuesday 2026-12-01: the presentation, the analyses, the CLI, and the paths

**What this is.** A review, made on 2026-11-28 before changing anything, of what part 2 of the class should be now that it is also the basis of the TCD: what it says today, what it has to say, which analyses support it, how hard the CLI is to explain, and what Philox evidence exists. It ends with paths to choose from. Nothing in the deck, the code or the data was changed for it.

**Two facts that shape everything.**
1. **The professor's calendar** (the last page of `EP2/docs/02 - projeto.pdf`) says **"01/12 – Entrega do TCD"**: the TCD is due the same day as the presentation. If that still holds, the TCD and the talk have to be written together, from one structure.
2. **Friday's A30 run is not in the repository.** Nothing newer than 2026-11-23 is under `EP4/runs/`, and the deck still carries the `[sexta]` markers (slides 39 and 41, their notes, `cuda_class/perguntas.md`). Either it did not run, or its folders were not copied back yet.

---

## 1. The story the talk (and the TCD) has to tell

You asked for one line of concepts, "from the RNG to the SNR to the GPU to the SMs". Here it is, in the order each idea needs the one before it. Each link has the fact that supports it and where that fact already lives.

| # | the link | the fact that holds it | where it lives today |
|---|---|---|---|
| 1 | **Monte Carlo:** to sample x from p(x), solve ξ = P(x) | the professor's "princípio fundamental": P(x) of a variable is uniform on [0, 1] | professor's slides 3–5; not in the deck |
| 2 | **A photon is 5 uniforms** (6 in a penumbra) | the surface point (z = 2ξ₁ − 1, φ = 2πξ₂), the branch and μ of the limb law, φ′ = 2πξ; one more in a penumbra | `photon.cuh`; walkthrough piece 6; the deck shows only the picture "a vida de um fóton" |
| 3 | **The limb law becomes a mixture** | p(μ) ∝ I(μ)·μ (projected area); p(μ) = w·2μ + (1−w)·3μ², w = 3/(3+2a); μ = √ξ or ∛ξ | your EP2 report, p. 2–3; `scene.cu` (w), `photon.cuh` (`sample_emission_mu`); not in the deck |
| 4 | **The uniforms come from Philox** | a counter of 128 bits and a key (the seed) → 128 random bits; a uniform = one 32-bit draw × 2⁻³² + a half step | `rng.cuh`; walkthrough piece 3; deck slide 21 |
| 5 | **A chunk of 1 024 photons is one stream** | `curand_init(seed, chunk, 0)`: the chunk is the counter's upper 64 bits; any thread, SM, pass or GPU draws the same numbers for it; a chunk uses ≤ 5 138 of its 2⁶⁶ | deck slides 20–21; `research/chunk_streams.py` |
| 6 | **A photon becomes a pixel** | the observer box: `imu` from w, `iphi` from atan2(v, u) (the frame: the star does not rotate, the escape azimuth is the phase); the impact parameter (y″, z″) by two rotations → (ix, iy) | professor's slides 23–27; `photon.cuh` (`observer_bin`, `pixel_index`); not in the deck |
| 7 | **The image is a histogram** | `image(nx, ny, nmu, nphi) += 1`; integer counts sum the same in any order | professor's slide 27; deck slide 22 |
| 8 | **Counts are Poisson, so SNR = √counts** | counts per pixel = N/(n_μ·frames) · (4/size²) · (1 + aμ)/(π(1 + 2a/3)); N for an SNR at the limb follows; measured = predicted within 1% from 10⁹ to 10¹³ | `lab/snr.py`; deck slide 40 (the ladder) gives the result but not the formula |
| 9 | **Resolution costs photons, size costs memory** | N ∝ n_μ·frames·size²; the bins blur (11 px at the equator, 105 px in the polar bin at 1024², 300 frames); memory = size²·frames·observers·4 B → passes | deck slide 33; `lab/blur.py`, `budget.py` |
| 10 | **Precision is two builds** | `real` is `double` or `float`; FP64 GPU = CPU bit for bit, FP32 moves 3·10⁻⁴ of the photons | deck slides 25–27; `precision.md` |
| 11 | **On the GPU, the chunk loop becomes a kernel** | persistent threads take chunks from an atomic queue; the photon in registers, the star in constant memory, the image in global memory with atomics | deck slides 19, 22–23 |
| 12 | **The SM is the unit** | the SM mask (1 to 36); registers → warps (4 quarters) → occupancy; speed in cycles, not only seconds | deck slides 11, 28–32 |
| 13 | **Amdahl decides** | photons 36.3×; the whole run 19.3×: the serial part is the image (save 5 GB); p grows with N; weak scaling stays flat | deck slides 34–38, 41 |
| 14 | **Two GPUs, one image** | FP64 identical bit for bit on sm_120 and sm_80; FP64 units decide FP64 speed; the occupancy answer flips | deck slides 32, 42 |

**The gap is links 1–3, 6, 8 and the formula of 9:** the star's physics and the sequential algorithm. The deck starts at link 4 with a video and one diagram (slides 17–18), then goes straight to GPU code (19). Everything after link 10 is already well covered.

## 2. The star, from the professor's equations to EP4's code

Every equation of the statement is implemented, and the code follows it closely:

| the professor's statement (`02 - projeto.pdf`) | EP4 | note |
|---|---|---|
| point on the surface: z_e = R(2ξ₁ − 1), x_e, y_e = R√(1 − z²)(cos φ, sin φ), φ = 2πξ₂ (slide 19) | `sample_surface_point` (photon.cuh 31) | R = 1; √(1 − z²) computed as `sine_from_cosine`, which avoids the FP32 cancellation near the poles (`precision.md`) |
| limb darkening I(μ)/I₀ = 1 + aμ, "sample μ by the fundamental principle, or by rejection" (slide 21) | `sample_emission_mu` (photon.cuh 45): the mixture of your EP2 report | the derivation is yours (EP2 report, p. 2–3), not the professor's: worth a slide, since it is the one piece of mathematics the project added |
| direction cosines u₀, v₀, w₀ from μ′, φ′ and the point (slide 22) | `sample_emission_direction` (photon.cuh 52) | the same formula, term by term |
| observers: boxes Ω = 4π/(N_μ N_φ); `imu = 0.5(w+1)·nmu + 1`, `iphi = atan2(v, u)·nphi/2π + 1` (slides 23–24) | `observer_bin` (photon.cuh 89), 0-based | EP4 records only the requested μ bins (the observers) and keeps all φ bins as the video's frames; n_μ is odd so the equator is a bin centre, not an edge |
| impact parameter: the Fortran for y″, z″ (slides 25–26) | `pixel_index` (photon.cuh 100) | the same code; (ix, iy) from y″, z″ was "left as an exercise": `bin_index((y″ + 1)/2, size)` |
| `image(nx, ny, nmu, nphi)`: one count per photon (slide 27) | `[observer][frame][iy][ix]` of `unsigned int` | integers on purpose: order-independent sums, hence bit for bit |
| spots: "discussion in class" (slide 28) | `escapes_spots` (photon.cuh 68), `place_spots` (scene.cu 48) | umbra blocks; **penumbra lets the photon escape with probability 0.6**; spots placed at random from Philox subsequence 2⁶⁴ − 1, without overlapping |

**A correction for the TCD.** Your EP2 report (p. 3) says a penumbra photon has "uma probabilidade de 0.6 de que ele seja descartado". The code of both EPs does the opposite: EP2 discards when ξ > 0.6 (`EP2/engine/star.c:97`), EP4 keeps when ξ ≤ 0.6 (`photon.cuh:75`, `PENUMBRA_ESCAPE_PROBABILITY 0.6`). The penumbra shines at 60%, not 40%. EP4 was validated against EP2's images (χ²/dof 1.0033 with the code behind every result, `runs/checks/2026-11-22_11-29-37-ep2-cpu64`), so the code is consistent; only the sentence is wrong.

## 3. The deck as it is: what to keep, change, cut

The deck has 50 slides plus 5 extras, and ~50 min of script (`PART_MINUTES` [1, 2, 13, 29, 5]).

| part | slides | today | verdict |
|---|---|---|---|
| Abertura | 1–4 | title, map, recap of part 1 | **keep**, shorter: the recap of part 1 matters less if the talk is now about EP4 |
| EP3 | 5–15 (11 slides, ~13 min) | Buffon on the GPU: the queue, cuRAND, the SM mask, the precisions, Amdahl | **shrink** to 2–3 slides as the skeleton EP4 inherits (the queue, the stream per chunk, the mask); the rest to the extras. The TCD is about EP4, and the time is needed for the star |
| EP4: the problem | 17–19 (3 slides) | a video, the photon's life, the kernel code | **rewrite**: this is where links 1–3, 6 and 8 must go (~9 slides) |
| EP4: random numbers and validation | 20–27 | the same Philox, chunks never overlap, the histogram, constant vs global, six levels, real output, level 6, the pyramid | **keep**, reorder: the generator belongs in the sequential part (it was a sequential decision), the validation after the GPU |
| EP4: occupancy, FP64 | 28–32 | guide vs measured, registers, NOPs, the A30 flip | **keep**: strong, measured, well told |
| EP4: costs, time, Amdahl | 33–38 | two cost axes, phases, Amdahl, p(N), serial part | **keep**; add the weak-scaling figure (Gustafson is only one sentence today) |
| EP4: showcase and A30 | 39–43 | 2048², SNR ladder, A30 Amdahl, laptop vs A30, the fair comparison | **keep**; the `[sexta]` items depend on Friday |
| Conclusão | 44–49 | side by side, the thread, three lessons, left out, commands, thanks | **rewrite lightly**: "EP3 e EP4 lado a lado" and "o fio" lean on part 1 and EP3 |

**The tooling stays as it is:** `parts/` + `notes/` → `build_deck.py` → `aula.html` (the PC), `tablet.html` (the phone, with the cues), `roteiro.html` (the full script), the phone remote. Nothing there needs to change.

## 4. Every analysis, and where it stands

| analysis | the question | the result | source | in the deck? |
|---|---|---|---|---|
| **correctness** | | | | |
| Philox = Random123, cuRAND = ours | is the generator right? | 3 test vectors; chunks 0, 1, 1 000 003, 2³² + 5 bit for bit | `main.py test` | yes (24–25) |
| chunk streams | do chunks ever share numbers or correlate? | ≤ 5 138 numbers of 2⁶⁶; correlation < 5·10⁻⁵ at distances 1–4096 and 2³²; counts per chunk Poissonian; no block repeats | `research/chunk_streams.py` | yes (21), text only |
| split, passes | does the division change the image? | halves = whole, 1 pass = 4 passes, 1 = 36 SMs, bit for bit | `test`, `measure` validation | yes (20, 24) |
| GPU = CPU | the same physics? | FP64 identical (10⁸ photons); FP32 3·10⁻⁴ moved | `test`, `measure` validation | yes (27) |
| independent photons | the same star, statistically? | χ²/dof 0.990 in 51 899 blocks | `measure` validation | yes (26) |
| FP32 vs FP64 | how much does precision move? | 7.2·10⁻⁴ of the photons; the pole-on hotspot | `measure` validation, `precision.md` | yes (27), the hotspot not |
| laptop = A30 | the same image on two GPUs? | FP64 identical bit for bit | `compare` | yes (42) |
| EP4 vs EP2 | did the port keep the physics? | χ²/dof 1.0033 over 10 350 pixels (+0.24σ); 1.0047 with the code of 2026-11-20 | `runs/checks/2026-11-22_11-29-37-ep2-cpu64` (code `72b86b63cbf7`) | **no** |
| **speed** | | | | |
| photons/s | how fast, per precision? | laptop FP64 6.7·10⁸, FP32 1.1·10¹⁰; A30 4.8·10⁹, 8.6·10⁹ | `measure` speed, `compare` | yes (31, 42) |
| FP32/FP64 | why 16.6×, not 64×? | the integer work; 1 063 `NOP`s waiting for 2 FP64 units | `measure` kernel; `research/nop_runs.py` | yes (31) |
| one SM vs one core | the fair comparison | 2.0× (FP64), 23.6× (FP32) per unit | `research/cpu_baseline.py` | **no** (only `perguntas.md`) |
| the clock | why does it fall with SMs? | power cap in FP32; FP64 keeps 2.88 GHz | `research/clock_reasons.py` | partly (36, a sentence) |
| **the kernel** | | | | |
| time per step | where does a photon's time go? | surface 21%, direction 35%, spots 9%, bin 22%, pixel 1%, record 13% | `measure` kernel (`sections`) | yes (18) |
| constant vs global | does the guide's advice matter? | 0.996× / 1.007× cycles | `measure` kernel | yes (23) |
| no FMA | what does FMA change? | (the variant exists) | `measure` kernel | **no** |
| **occupancy** | | | | |
| register caps, laptop | does more occupancy help? | no: equal to 0.67, then up to 10% slower | `measure` occupancy | yes (28–30) |
| register caps, A30 | and on the A30? | yes: 72 registers, 14% fewer cycles | `measure` occupancy (A30) | yes (32) |
| why 102 registers on sm_80 | | the compiler's front end | `research/front_end_registers.py` | notes only |
| **scaling** | | | | |
| strong (Amdahl) | photons vs whole run | 36.3× vs 19.3× (FP64, 36 SMs) | `measure` scaling | yes (34–36) |
| p(N) | does p grow with N? | whole run 0.921 → 0.980 | `measure` scaling | yes (37) |
| weak (Gustafson) | does work per SM stay flat? | efficiency ~1.0 | `measure` scaling (`weak_fp*.png`, `strong_vs_weak_fp*.png`) | **one sentence**, no figure |
| A30 strong | 56 SMs | 48.7×; whole run 2.9× (the shared disk) | `measure` (A30), `research/a30_save_noise.py` | yes (41) |
| **costs** | | | | |
| resolution and memory | what does an image cost? | N ∝ n_μ·frames·size²; memory → passes | `measure` costs | yes (33) |
| the whole run at large N | | the model of T(N) on both | `measure` costs (`costs_large_n.png`) | **no** (the figure is copied, unused) |
| **the showcase** | | | | |
| 2048² | how big can it go? | 1 h 43 min, 4 passes (laptop); A30 open | `make` | yes (39) |
| SNR ladder | does SNR grow as √N? | 10⁹ → 10¹³, measured = predicted within 1% | `make --ladder` | yes (40) |
| **EP3** | everything in its 13 slides | | `EP3/buffon.py`, `research/buffon_*.py` | yes (5–15) |

**For the talk:** the analyses are almost all there; the one worth adding is the weak-scaling figure (it exists). **For the TCD:** everything in this table belongs, including what the deck leaves out (EP4 vs EP2, one SM vs one core, the clock, FMA, the large-N model, the FP32 hotspot), and nothing new has to be measured.

## 5. The CLI, and why `measure` feels complex

The lab today has 4 products (`test`, `make`, `measure`, `compare`), plus `runs` and `build`. `test`, `make` and `compare` are easy to say in one sentence. `measure` is not, for six reasons:

1. **It is six experiments under one name.** `validation`, `speed`, `kernel`, `occupancy`, `scaling` and `costs` are the parts. They share runs, so a full measurement is 178 engine runs, ~1.6 h on the laptop. The slides cite a part's file (`parts/scaling.json (strong-fp64: phases…)`), not an experiment you could run by name.
2. **You give seconds, not N.** `--seconds 5` becomes each binary's N, through the speeds measured on that machine. That is deliberate (the same command is valid on any GPU), but it is one more idea to explain.
3. **The minimum-N rule and validity:** another idea (N ≥ the larger of 1 s of photons and 32 chunks per resident thread), useful, but not part of the physics.
4. **Validation lives in two places:** `test` (small N, ~1 min) and `measure`'s `validation` part (valid N).
5. **The measurement writes its own report** (a notebook and a PDF, ~760 lines of `explainer.py`, `explain_*.py` and `report.py`). It is a third telling of the same results, next to the deck and `research.md`, and the TCD would be a fourth.
6. **Not every number on the slides comes from `measure`.** Some come from research scripts (the streams, the save noise, the `NOP`s, EP3's floors).

**What is necessary for Tuesday is not a new CLI, but one table:** each experiment, the question it answers, the command, the file, the slide. Two smaller changes would make the concept simple to show, and both can be verified with the refactor tools of 2026-11-25:

- **(a) Experiments by name.** `main.py measure speed scaling` (positional) or one command per experiment. `measure` alone stays "all of them". Same runs, same files. ~3 h with the checks.
- **(b) `--photons`** next to `--seconds`, for measuring at a stated N. ~1 h.

**What should wait until after Tuesday:**
- dropping the notebook/PDF report in favour of the TCD;
- merging `test` with `validation`;
- any change to what gets measured.

Each of these changes the tooling the TCD has to describe, two days before it is due.

## 6. Philox: what we can already show, and what more is possible

**What we have.**
- **The theory:** for a fixed key, Philox is a bijection of the 128-bit counter.
  - `curand_init(seed, c, 0)` puts the chunk in the upper 64 bits.
  - A chunk's draws only move the lower part; `rng.cuh`'s `philox_skip_subsequences` and `philox_next_block` show it in a few lines.
  - So two chunks could share numbers only if a chunk drew 2⁶⁶ numbers.
- **The measurements** (`research/chunk_streams.py`):
  - 10⁸ real photons stay inside their subsequences, up to chunk 1.5·10¹⁰.
  - No correlation above 5·10⁻⁵ between chunks 1 to 4096 apart, or 2³² apart.
  - The pair χ² is 0.987.
  - The photons per chunk spread as independent photons (dispersion 1.004).
  - No 128-bit block repeats, and the 32-bit repeats are the birthday effect.
- **The consequences, all bit for bit or χ²:** halves = whole, passes, GPU = CPU, laptop = A30, and the independent-photon χ² of 0.990.

**What a TCD-grade argument still lacks.**
- **A figure.** Today it is a list of numbers.
- **A citation for Philox's own statistical quality.** Salmon, Moraes, Dror and Shaw, "Parallel random numbers: as easy as 1, 2, 3" (SC '11), introduced Philox and report that it passes TestU01's BigCrush. Check in the paper exactly how they tested related counters and keys before quoting it.

**Options, from cheapest to strongest:**
- **P1. Present what exists:** the counter diagram, the bijection argument, the measured numbers. ~1 h.
- **P2. P1 and a figure** from `chunk_streams.py`: correlation against chunk distance with its ±2σ band, plus the counts-per-chunk histogram against Poisson. A small change to the script, then one ~15 min run on the CPU. ~2 h.
- **P3. P2 and a battery of our own** on the numbers in the order the GPU consumes them (chunk 0's i-th number, then chunk 1's, …), with classic tests: equidistribution, serial pairs and triples, gaps, runs, birthday spacings. A new research script. ~3 h.
- **P4. An external battery:** PractRand, or TestU01's SmallCrush, Crush and BigCrush, on that interleaved stream. This is the standard evidence, but it means downloading and building third-party code, which needs your OK, and BigCrush runs for hours on one core. Better after Tuesday, for the TCD, if the professor asks.

## 7. What is necessary, and what does not need to change

**Necessary for Tuesday:**
- links 1–3, 6 and 8 of the chain (the star, the sampling, the observers, the SNR formula) in the deck, with the professor's equations;
- the sequential implementation before the GPU;
- the analyses re-ordered behind the story, with the weak-scaling figure;
- the CLI explained as one table;
- the Philox slide with a figure (P2);
- Friday's `[sexta]` items settled one way or the other.

**Does not need to change:**
- the engine (its machine code is the one behind every result, verified on 2026-11-25);
- the measurements (traced number by number on 2026-11-25);
- the Python modules (just split and verified);
- the research scripts;
- the deck's tooling (PC, phone, script);
- the visual style of the slides.

## 8. Paths

| path | what it is | effort | what you have on Tuesday | risk |
|---|---|---|---|---|
| **A. Re-tell the deck** | the deck re-ordered as the chain: the star (~9 new slides), the sequential engine (~5, mostly existing), the GPU (existing), the analyses (existing plus 2), EP3 shrunk to the skeleton; Philox P2; the CLI as one table; no code changes. The TCD written afterwards from the deck and the docs | ~1.5 days | the talk; the TCD in progress | low |
| **B. One source for both** | the TCD's chapters written first (Portuguese), one per act. Each slide is a figure and 3 lines from a section; the notes are that section said aloud. Same content as A | ~2.5 days (the TCD is most of it) | the talk and the TCD, consistent with each other | medium: tight if the TCD is due Tuesday |
| **C. A or B, plus the light CLI changes** | add experiments by name and `--photons` (§5 a, b), verified with `refactor_golden.sh` | +0.5 day | as A or B, with a CLI that shows each experiment by name | low (the outputs are checked to be identical) |
| **D. The minimum** | only the star act (~9 slides) replacing EP3's detail, the `[sexta]` items, Philox P1. No reordering, no CLI | ~0.5 day | a talk that explains the problem, the rest as it is | lowest; the TCD then starts from scratch |

**My recommendation:**
- **If the TCD really is due on 12/01: path B.** The TCD is the larger piece of work, and writing it first makes the slides a summary of it rather than a second text.
- **If it isn't, or can come later: path A,** and the TCD after Tuesday.
- **Either way:** do Philox P2; leave the CLI as it is for Tuesday and do §5 (a, b) right after; P3/P4 only if there's time or the professor asks.

**A 60-minute budget for A or B:**
- Abertura: 2 min.
- The star (Monte Carlo, the surface, the limb law and its mixture, the direction, the spots, the observers, the impact parameter, the SNR and its N): 14 min.
- The sequential engine (the pure photon, Philox and chunks, the loop and the histogram, two precisions, EP2 vs EP4): 8 min.
- The GPU (the skeleton EP3 inherits, the kernel, cuRAND = ours, the image in global memory, the launch, the SM mask, the validation pyramid): 10 min.
- The analyses (correctness and Philox, speed, the kernel, occupancy on both GPUs, scaling and p(N) and weak, costs and passes, the showcase): 20 min.
- Conclusão: 3 min.
- That is ~57 min, about 52 slides, with EP3's other slides kept as extras.

## 9. What I need from you to start

1. **The path:** A, B, C (with A or B) or D.
2. **The TCD:** is it due on 12/01, as the calendar says? In which format (PDF from Markdown with the tools already installed, Google Docs, Word) and language (Portuguese, like the EP2 report)? Is there a length or a template from the professor?
3. **EP3:** shrink it to the skeleton (my suggestion), keep it as it is, or drop it to the extras?
4. **Friday:** did the A30 runs happen? If so, the folders to copy back are in `EP4/A30_friday.md`. If not, the `[sexta]` items stay as predictions, labelled.
5. **Philox:** P2 (my suggestion), P3, or P4 (which needs your OK to download a test battery).
