# Reading the code: one explanation per file

**What this is.** Every file of EP4, each with one job and one explanation, plus EP3 section by section. It is written for presenting the projects on 2026-12-01 and answering questions about them. [walkthrough.md](walkthrough.md) is the long version, in the order the code was *built*; its file names are those before the split of 2026-11-25 (see "The split", at the end).

**How to read it.** Start with the map and the four ideas. Then EP3 (~15 min): the whole skeleton in one file. Then EP4's engine (~40 min), folder by folder, in the order a run uses it. Then the Python that builds, runs and measures it (~30 min), which you can skim: it is tooling, not the CUDA. Part 4 is what to be able to say without looking.

Line numbers are for the code as of 2026-11-25. The engine's machine code is the same as the code behind every result (`72b86b63cbf7`); only the files around it were divided.

---

## The map

```
 you type               Python (EP4/lab/)                       the engine (C++/CUDA, EP4/engine/)            on the GPU
 ─────────             ──────────────────                      ──────────────────────────────────            ──────────
 main.py test     ──►  build.py: nvcc, one binary per      ──►  main.cu: options → scene → passes →      ──►  trace_photons
 main.py make          precision and processor                  summary                                       └ trace_chunk
 main.py measure       engine.py: the command line              run/pass.cu: one pass, timed                    └ trace_photon
 main.py compare       points.py: run, time, keep JSON          processor.cuh: cpu/ or gpu/                        └ atomicAdd
                       analysis_*.py: parts/*.json              run/report.cu: KEY=VALUE lines on stdout             on the pixel
```

Four ideas hold both EPs together:

1. **A chunk is a random stream.** The work is cut into fixed chunks, and chunk *c* always draws its numbers from Philox subsequence *c*. Whoever traces a chunk, whenever, gets the same numbers.
2. **Persistent threads take chunks from a queue.** One grid fills the GPU once; each thread loops: take the next chunk with `atomicAdd`, trace it, repeat until none are left.
3. **Count in registers, add once.** Each thread counts in its own variables and adds them with a few atomics at the end. The pixels are the exception: one `atomicAdd` per recorded photon, on 1.26·10⁹ different counters.
4. **The SM mask.** Every block reads its SM's number (`%smid`); blocks on SMs not chosen return at once. The same launch measures 1, 2, … 36 SMs.

---

## Part 1. EP3, as delivered ([EP3/buffon.cu](https://github.com/welt00n/aga511/blob/main/EP3/buffon.cu), [EP3/buffon.py](https://github.com/welt00n/aga511/blob/main/EP3/buffon.py))

EP3 stays as it was handed in on 2026-11-08: two files, each in sections. Here, one explanation per section.

### `buffon.cu`, the engine (678 lines)
| section | lines | what it does |
|---|---|---|
| command line | 72–175 | `-n`, `-s`, `-p 64/32/16`, `-m sms`, `-c` (the CPU), `-i` (describe the GPU) |
| helpers | 176–207 | the clock, `check()` for CUDA errors, an empty result |
| one needle on the CPU · the experiment on the CPU (EP1) | 208–272 | EP1's needle with `drand48`, in the three precisions, on one core |
| **one needle on the GPU** | 275–304 | two draws, one comparison: `x <= (L/2)·sin(θ)`, in FP64 (`curand_uniform_double`, `sin`), FP32 (`curand_uniform`, `sinf`) and FP16 (`__half`, `__hmul`, `hsin`). The comparison in 24 bits is where FP32's bias of −1.98·10⁻⁷ comes from |
| **the kernels** | 307–376 | `count_crossings_in_chunk` (323): `curand_init(seed, chunk, 0)`, the chunk is the stream. `take_next_chunk` (338): one `atomicAdd` on a counter is the whole queue. `take_chunks_until_none_left` (342): the persistent loop. `throw_needles` (354): `clock64`, `%smid`, the SM mask, one `atomicAdd` per thread for its crossings, `atomicMax` for the cycles. `mark_sm_ids` (371): which SM ids answer |
| the GPU and the launch | 379–437 | `choose_launch` (401): the occupancy API sizes the blocks, the grid fills the GPU once. `choose_chunk_size` (417): N / (4 × all threads), kept between 64 and 4096. `run_kernel` (428): a cooperative launch when the GPU allows it |
| GPU memory | 440–499 | allocate, zero, copy, the counters |
| choosing the SMs | 501–539 | `allow_first_sms` (529): the first *m* SM ids that answered are allowed |
| **the experiment on the GPU** | 542–574 | `run_on_gpu` (551): launch, read the counters back, time it |
| the result · GPU info · main | 577–678 | π = 2N / crossings and its σ; the `KEY=VALUE` line; `-i` |

### `buffon.py`, the experiment (1 474 lines)
| section | what it does |
|---|---|
| command line, the engine (`buffon.cu`), run folders | builds `buffon` with `nvcc -O2 -arch=native` on every run, runs it with `-n -s -p -m`, reads its `KEY=VALUE` line, keeps each run in `runs/<stamp>-<device>-<precision>/` |
| the experiment | the sweep: N from 10⁴ up, each N with 3 seeds on 1, 2, 4, 8, 16 and all 36 SMs |
| uncertainties, formatting | the spread between runs, the numbers as text with their ± |
| fits | error = k/√N (and the free slope), T = a + bN, Amdahl's p per N; the time to each number of decimals |
| EP1 graphs, EP3: Amdahl's law | the figures of `runs/…/`: error, prediction, Amdahl |
| summary, comparing runs | `summary.txt` per run, and `--report` for several runs side by side (the table of decimals) |
| GPU info, main | `--info`; the entry point |

---

## Part 2. EP4's engine, one file at a time ([EP4/engine/](../EP4/engine))

`main.cu` and the files under `run/` are the same for both processors. `processor.cuh` is the line between them: `cpu/` implements it on one core, `gpu/` on the GPU. The build picks one (`lab/build.py`, `PROCESSOR_SOURCES`).

### The run

**[main.cu](../EP4/engine/main.cu): one run, from the options to the summary.** `main` (39) reads the options, builds the Scene and the observers, asks the processor what it is, decides how many observers fit in a pass, opens the processor, runs the passes, adds them up (`add_pass`) and prints the summary. Slides 34–35: the phases are timed one pass at a time, in `run/pass.cu`.

**[processor.cuh](../EP4/engine/processor.cuh): what a processor must do.** Seven functions, and `main.cu` never knows which processor implements them: `describe_processor`, `open_processor`, `load_pass` (give it this pass's Scene), `zero_pass_image`, `trace_pass` (trace every chunk), `observer_on_host` (one observer's counts, in host memory), `close_processor`. Slide 19: this is the split that lets the CPU and the GPU run the same `main`.

**[run/pass.cu](../EP4/engine/run/pass.cu): one pass, phase by phase.** `run_pass` (20) assigns this pass's observers to the Scene, loads it, then times the four phases of slides 34–35: zero the image, trace the photons, copy each observer back, save it. `save_pass_observers` (6) copies and saves one observer at a time, so the host never holds more than one observer's image.

**[run/work.cu](../EP4/engine/run/work.cu): the work, divided into chunks and passes.** `chunk_count`: N photons in chunks of 1024. `choose_observers_per_pass` and `fit_observers_per_pass`: how many observers fit in the memory (a budget, or what the GPU has free), balanced so the passes are even. `make_pass` and `assign_pass_observers`: which observers a pass records (the Scene's `slot_of_imu`). The 2048² image on the laptop: 20 GB in 8 GB, so 4 passes, each tracing every photon again.

**[run/options.cu](../EP4/engine/run/options.cu): the command line.** The options with their defaults, checked as they are read (`-n`, `-s`, `--observers`, `--size`, `--frames`, `--chunk-size 1024`, `--first-chunk`/`--last-chunk`, `--sms`, `--memory-budget`, …), and `--help`. It derives nμ from the frames (the odd number nearest frames/π, so the equator never falls on a bin edge).

**[run/run.cuh](../EP4/engine/run/run.cuh): what a run knows.** The types that travel through a run: the photon counts, a pass's result and times, an observer's result, the processor's description (hardware and kernel resources), the run itself, the progress.

**[run/clock.cuh](../EP4/engine/run/clock.cuh)**: `now_in_seconds`, the monotonic clock every phase is timed with. **[run/host.cuh](../EP4/engine/run/host.cuh)**: the host's name, and spaces to underscores (for `KEY=VALUE` lines).

**[run/report.cu](../EP4/engine/run/report.cu): what the engine says on stdout.** One line per kind, `KEY=VALUE` pairs, read by Python's `key_values.py`: `PROGRESS` (CPU runs, every 10 s), `PASS`, `CONFIG` and `OBSERVER` (`--describe`), `SUMMARY` (the configuration, the counts, every phase's time, photons per second).

### The image and its files

**[run/image.cu](../EP4/engine/run/image.cu): the image in host memory.** One `unsigned int` per pixel per frame per observer (`PixelCount`); `pixels_per_observer` = size² × frames. `allocate_image` writes one value per page, so the memory really exists before timing starts (a `malloc` and `memset(0)` did not touch the pages). `count_photon` is the CPU's `counts[pixel]++`.

**[run/observer_files.cu](../EP4/engine/run/observer_files.cu): an observer's two files.** The image (`.bin`, the raw counts) and its record (`.record`: everything about the run, as `KEY=VALUE` lines, with the code hash, the times, when it finished). `save_observer_files` times the save: the "save" of slides 34–35.

**[run/files.cuh](../EP4/engine/run/files.cuh): writing a file safely.** Write to `name.partial`, `fsync`, rename into place, sync the folder: a file either exists whole or not at all.

### The physics

**[physics/real.cuh](../EP4/engine/physics/real.cuh): the precision switch.** One `typedef`: `real` is `double`, or `float` when built with `-DSTAR_FP32`, and every math function has a `real_` version (`real_sin` picks `sinf` or `sin`). FP32 and FP64 are two builds of one source (`star_gpu32`, `star_gpu64`), never a run-time `if`. `HD` is `__host__ __device__`: the same function compiles for both. Slides 12, 31.

**[physics/geometry.cuh](../EP4/engine/physics/geometry.cuh)**: `Vec3` and the squared distance between two points.

**[physics/scene.cu](../EP4/engine/physics/scene.cu): the star, prepared once.** `build_scene` turns the star's options into what every photon reads: the limb darkening as a probability, the spots placed at random without overlapping (with Philox subsequence 2⁶⁴ − 1, line 50, so they never share a stream with a chunk), the umbra and penumbra as squared chords, and an empty table of which μ bin belongs to which observer slot (each pass fills it: `run/work.cu`). 18 KB, read by every thread: on the GPU it lives in constant memory (slide 23).

**[physics/photon.cuh](../EP4/engine/physics/photon.cuh): one photon, from the surface to a pixel.** `trace_photon` (121) is a pure function: it reads the Scene and the generator and returns a pixel number, or −1 (blocked by a spot) or −2 (no observer of this pass sees it). Its steps: `sample_surface_point` (31, 2 draws), `sample_emission_direction` (3 draws, the limb darkening), `escapes_spots` (68, one more draw in a penumbra: 0.56% of the photons), `observer_bin`, `pixel_index` (100, the projection onto the observer's image). It is a template on the generator, so the CPU and the GPU compile the same source with different Philox implementations. Slide 18.

**[physics/observers.cu](../EP4/engine/physics/observers.cu): the observers.** Each requested inclination goes to its μ bin; two in the same bin are an error. Each observer gets its file name (`observer_mu0047_i1.5708`), from the bin's centre.

### The random numbers

**[random/rng.cuh](../EP4/engine/random/rng.cuh): our Philox-4×32-10, for the CPU.** Written from the algorithm, so the CPU draws exactly what cuRAND draws on the GPU. `philox_round` (30) and `philox4x32_10` (38): 10 rounds of multiply and XOR turn a 128-bit counter and a 64-bit key into 128 random bits. **The code behind slide 21:** `philox_init` (92) sets the key to the seed and the counter to zero, `philox_skip_subsequences` (71) puts the chunk in the counter's upper 64 bits (z, w), `philox_next_block` (64) adds 1 to the lower part for every 4 numbers. A chunk's draws only move x and y; reaching the next chunk's counters would take 2⁶⁴ blocks, and a chunk uses about 1 300. `uniform_float`/`uniform_double` (121, 125) are cuRAND's transforms: one 32-bit draw × 2⁻³² plus a half step.

**[random/gpu_rng.cuh](../EP4/engine/random/gpu_rng.cuh): the generator on the GPU.** cuRAND's `curandStatePhilox4_32_10_t`, and `uniform()` = `curand_uniform` or `curand_uniform_double`.

**[random/rng_test.cu](../EP4/engine/random/rng_test.cu)**: `--test-rng`: our Philox against the three answers Random123 publishes. **[random/gpu_rng_test.cu](../EP4/engine/random/gpu_rng_test.cu)**: cuRAND on the GPU against our copy, bit for bit, for chunks 0, 1, 1 000 003 and 2³² + 5 (the carry into the counter's upper word). Slide 24, levels 1–3.

### The CPU

**[cpu/cpu.cu](../EP4/engine/cpu/cpu.cu): the sequential reference.** The processor on one core: `simulate_chunk` (55) is the loop of slide 19 (`philox_init(seed, chunk, 0)`, `trace_photon`, `count_photon`), and `trace_pass` (77) takes the chunks in order. It is the reference every GPU image is compared with. **[cpu/cpu_device.cu](../EP4/engine/cpu/cpu_device.cu)**: what the CPU is (its name, its memory).

### The GPU

**[gpu/gpu.cu](../EP4/engine/gpu/gpu.cu): the processor on the GPU.** It holds the image in device memory, a pinned host buffer for one observer (`cudaMallocHost`, 47), the counters and the SM mask. `load_pass` (59) copies the Scene into constant memory; `trace_pass` (69) resets the counters, launches the kernel and reads the tallies back. It is the only translation unit with device code: it includes the two files below, so the kernel, the constant-memory star and the launch compile together (without relocatable device code, constant memory belongs to one file).

**[gpu/gpu_kernel.cuh](../EP4/engine/gpu/gpu_kernel.cuh): the kernel.** EP3's kernel, with a star inside. `trace_photons` (95): `clock64`, `sm_id`, `is_allowed` (the mask), the queue, then the tallies (4 atomics per thread) and the work per SM. `take_chunks_until_none_left` (76): the persistent loop; the queue starts at `--first-chunk`, so a run can be cut into ranges (the "two halves = the whole run" test). `trace_chunk` (62): `curand_init(seed, chunk, 0)`, then `trace_photon` per photon. `tally_photon` (49): blocked, missed, or `atomicAdd` on its pixel. `gpu_scene` (37): the star in `__constant__` memory (global with `-DSTAR_SCENE_IN_GLOBAL`). Slide 19.

**[gpu/gpu_launch.cuh](../EP4/engine/gpu/gpu_launch.cuh): the launch.** `choose_launch` (15): the occupancy API picks the block size from the kernel's registers, and the grid is blocks per SM × SMs, so it fills the GPU once. `run_kernel` (27): a cooperative launch (all blocks resident, or none), timed with CUDA events. `describe_kernel` (49): registers, local memory and constant bytes, from `cudaFuncGetAttributes`: "80 registers, occupancy 0.50" comes from here. Slides 28–32.

**[gpu/gpu_sms.cu](../EP4/engine/gpu/gpu_sms.cu): the SM mask, and the work per SM.** `mark_sm_ids` (9) lists the SM ids that answer; the first `--sms` are allowed (`allow_first_sms`, 43); `is_allowed` and `sm_id` (`%smid`) are in the header. `SmWork` also counts each SM's chunks, photons and cycles: how the queue spread the work. Slides 11, 36.

**[gpu/gpu_image.cu](../EP4/engine/gpu/gpu_image.cu): the image in device memory.** Allocate, zero, copy one observer back. `count_photon_atomic` (in the header) is the one line of slide 22: `atomicAdd(&counts[pixel], 1u)`. The counts are integers, so any order of atomics gives the same image.

**[gpu/gpu_device.cu](../EP4/engine/gpu/gpu_device.cu): what the GPU is.** Its name, compute capability, SMs, memory (and how much is free for the image, less a margin), L2, peak bandwidth, the FP32/FP64 ratio, CUDA's versions. **[gpu/gpu_check.cuh](../EP4/engine/gpu/gpu_check.cuh)**: `check()`, every CUDA call's error turned into a message and an exit.

**[gpu/gpu_sections.cuh](../EP4/engine/gpu/gpu_sections.cuh): the section timers.** Built only with `-DSTAR_SECTION_TIMERS` (the `sections` variant): `clock64` laps around each step of the photon, added up per section. Otherwise `lap()` is empty and costs nothing.

---

## Part 3. The Python that builds, runs and measures ([EP4/main.py](../EP4/main.py), [EP4/lab/](../EP4/lab))

### The products
**[main.py](../EP4/main.py): the command line.** The option types, the options of each product, the commands (`test`, `make`, `measure`, `compare`, `runs`, `build`) and the parser. Without a command, the menu asks. **[lab/menu.py](../EP4/lab/menu.py)**: the menu, which asks for each option and prints the command it chose.

**[lab/testing.py](../EP4/lab/testing.py): `test`, does it work here.** Twelve checks in a minute: every engine builds, Philox on the CPU and the GPU, each binary runs, two halves = the whole run, 1 pass = 4 passes, GPU = CPU bit for bit (FP64), GPU and CPU agree with independent photons (χ²).

**[lab/make.py](../EP4/lab/make.py): `make`, the pictures.** N from the SNR wanted at the limb, the prediction (time, passes, memory, disk), the run, then one video per observer, all of them side by side, and around the star. **[lab/ladder.py](../EP4/lab/ladder.py)**: `make --ladder`, the same star at N, 10N, 100N…, as one video (slide 40).

**[lab/measurement.py](../EP4/lab/measurement.py): `measure`, the numbers of the class.** Checks the environment, shows the plan with its prediction, runs the missing points (`--continue` resumes), analyses every part, writes the report (a notebook and a PDF).

**[lab/comparison.py](../EP4/lab/comparison.py): `compare`, two GPUs side by side.** The report of the comparison. **[lab/comparison_data.py](../EP4/lab/comparison_data.py)**: reads each measurement into rows (machines, speeds, scaling, occupancy, the images' digests). **[lab/comparison_figures.py](../EP4/lab/comparison_figures.py)**: its three figures.

### Building and running the engine
**[lab/paths.py](../EP4/lab/paths.py)**: where things are (EP4, the engine, its builds, `runs/`).

**[lab/build.py](../EP4/lab/build.py): building the engine.** One `nvcc` command per binary (`star_cpu64`, `star_gpu32`, …): `-O2 -std=c++17`, the GPU's architecture (`-arch=native`, or the compute capability for an older `nvcc`), `-DSTAR_FP32`, the variant's flags (`-maxrregcount`, `--fmad=false`, …), `-Xptxas -v` (the compiler reports registers). The **code hash** (12 hex digits over every engine file) names the code behind every result; a binary is rebuilt only when its command, code or compiler changed.

**[lab/engine.py](../EP4/lab/engine.py): running the engine.** A star configuration becomes the engine's command line; the engine's output is returned, and every summary updates the measured speeds. **[lab/key_values.py](../EP4/lab/key_values.py)**: reads the engine's `KEY=VALUE` lines. **[lab/observer_files.py](../EP4/lab/observer_files.py)**: reads an engine run's `.record` and `.bin` files into numpy arrays.

**[lab/files.py](../EP4/lab/files.py)**: text and JSON files, written whole or not at all.

### Planning: what to run, how long it will take, whether it is valid
**[lab/plan.py](../EP4/lab/plan.py): a plan.** A point is one engine run (processor, precision, N, SMs, variant, repeat); a `Plan` holds every point once, even when several parts share it, with its prediction and validity. **[lab/plan_display.py](../EP4/lab/plan_display.py)**: the plan as a table, the minimum N and why, and the question "run it?".

**[lab/minimum_n.py](../EP4/lab/minimum_n.py): the rule "no small N".** A timed run needs N ≥ the larger of 1 s of photons and 32 chunks per resident thread; below it, a run measures the launch, not the GPU. The resident threads come from the engine's own `--describe`. **[lab/prediction.py](../EP4/lab/prediction.py)**: a point's time, memory, passes and disk, from the measured speeds. **[lab/speeds.py](../EP4/lab/speeds.py)**: the speeds measured on this machine (`runs/speeds.json`), per binary, kept from every run.

**[lab/part_plans.py](../EP4/lab/part_plans.py): what each part of a measurement asks for.** The points of `speed`, `kernel`, `occupancy` (the register caps), `scaling` (strong, weak, p(N)), `validation`, `costs`. **[lab/parts.py](../EP4/lab/parts.py)**: the six parts and the analysis of each.

**[lab/budget.py](../EP4/lab/budget.py): what an image costs.** Photons for an SNR, bytes, passes for a memory. **[lab/blur.py](../EP4/lab/blur.py)**: how much the bins blur it (rotation, inclination). **[lab/snr.py](../EP4/lab/snr.py)**: the SNR, predicted from N and taken from the count measured in the centre and the limb ring (the square root of the count: the noise is assumed Poisson here, and checked by the χ² of independent images); a picture's exposure, the count expected at the centre.

### Running, storing, the machine
**[lab/points.py](../EP4/lab/points.py): running the points.** One engine run, timed from outside too, with the GPU's clock and power sampled, saved as `points/<key>.json`; a warm-up first; the missing points of a plan, with a progress log.

**[lab/runs.py](../EP4/lab/runs.py): a run's folder and record.** `runs/<kind>/<stamp>-<label>/run.json`: what was asked, the code hash, the host, the status (running, done, interrupted, failed). **[lab/run_page.py](../EP4/lab/run_page.py)**: the run's `summary.md`. **[lab/run_index.py](../EP4/lab/run_index.py)**: `runs/index.md`, every run newest first.

**[lab/environment.py](../EP4/lab/environment.py): is this machine ready?** `nvcc`, the GPU, other work on the GPU, its power, the disk, the packages, the PDF tools, `ffmpeg`, whether the engine code is committed, whether speeds are measured. **[lab/launch_lines.py](../EP4/lab/launch_lines.py)**: the GPU and the launch, as every product prints them (registers → warps → threads per block → occupancy).

**[lab/gpu_monitor.py](../EP4/lab/gpu_monitor.py)**: `nvidia-smi` sampled during a run (clocks, power, temperature), read only. **[lab/prompts.py](../EP4/lab/prompts.py)**: the questions a product asks. **[lab/star.py](../EP4/lab/star.py)**: a run's star and phases, as text.

### The checks (slides 24–27)
**[lab/checks.py](../EP4/lab/checks.py): the five checks.** Independent photons (GPU vs CPU with different chunks, χ²), any split gives the same image, any number of passes gives the same image, FP32 vs FP64 with the same photons, GPU = CPU with the same photons. **[lab/check_images.py](../EP4/lab/check_images.py)**: running a check's engines and comparing their images a few frames at a time, so two 5 GB images are never in memory at once. **[lab/independent_images.py](../EP4/lab/independent_images.py)**: χ² between two independent images, in blocks, and its figure.

### The analyses (every number on the EP4 slides is a field of one of their files)
**[lab/part_results.py](../EP4/lab/part_results.py)**: the points read back, grouped by repeat, with medians and spreads.

**[lab/analysis_speed.py](../EP4/lab/analysis_speed.py)**: `parts/speed.json`, photons per second on one SM and all, FP32/FP64. **[lab/analysis_kernel.py](../EP4/lab/analysis_kernel.py)**: `parts/kernel.json`, the variants (constant vs global, no FMA, section timers) and the instruction mix. **[lab/analysis_occupancy.py](../EP4/lab/analysis_occupancy.py)**: `parts/occupancy.json`, the register caps against occupancy and cycles. **[lab/analysis_scaling.py](../EP4/lab/analysis_scaling.py)**: `parts/scaling.json`, the strong, weak and p(N) sweeps. **[lab/analysis_validation.py](../EP4/lab/analysis_validation.py)**: `parts/validation.json`, the checks at valid N. **[lab/analysis_costs.py](../EP4/lab/analysis_costs.py)**: `parts/costs.json`, compute and memory per resolution, and the whole run at large N.

**[lab/scaling.py](../EP4/lab/scaling.py): Amdahl, Gustafson, p(N).** The three scaling analyses. **[lab/scaling_points.py](../EP4/lab/scaling_points.py)**: what each point measured (photon time, whole run, cycles, clock, phases). **[lab/scaling_laws.py](../EP4/lab/scaling_laws.py)**: the fits of Amdahl's and Gustafson's laws, and p from a speedup. **[lab/scaling_figures.py](../EP4/lab/scaling_figures.py)**: their figures (slides 36–38, 41). **[lab/figure_style.py](../EP4/lab/figure_style.py)**: the colours and axes every figure shares.

**[lab/device.py](../EP4/lab/device.py)**: this GPU's limits (SMs, registers, threads), from a small CUDA program. **[lab/occupancy.py](../EP4/lab/occupancy.py)**: registers → warps → occupancy, with the rule corrected on 2026-11-23 (a warp's registers come from one quarter of the register file). **[lab/compiled_kernel.py](../EP4/lab/compiled_kernel.py)**: what the compiler reports (registers, spills), for this GPU or another (the A30, compile only). **[lab/instruction_mix.py](../EP4/lab/instruction_mix.py)**: the kernel's SASS read with `cuobjdump`, counted by the unit that runs each instruction (FP64 units, FP32 cores, the special function unit, conversions, integer units, atomics, memory, …).

### The report
**[lab/report.py](../EP4/lab/report.py)**: a notebook built from cells, executed, turned into a PDF. **[lab/explainer.py](../EP4/lab/explainer.py)**: the measurement's report, its sections in order and the appendix (what each file holds). One file per section: **[explain_opening.py](../EP4/lab/explain_opening.py)** (the machine and the minimum N), **[explain_validation.py](../EP4/lab/explain_validation.py)**, **[explain_speed.py](../EP4/lab/explain_speed.py)**, **[explain_kernel.py](../EP4/lab/explain_kernel.py)**, **[explain_occupancy.py](../EP4/lab/explain_occupancy.py)**, **[explain_scaling.py](../EP4/lab/explain_scaling.py)**, **[explain_costs.py](../EP4/lab/explain_costs.py)**; **[explain_basics.py](../EP4/lab/explain_basics.py)**: the numbers as words, shared by them.

### Pictures and videos
**[lab/frames.py](../EP4/lab/frames.py)**: an observer's frames, read from disk as needed, as pictures scaled by the exposure: a count over the count expected at the disk's centre for this N, white at 1.25 times it, so every N is equally bright and only the noise changes (the `hot` colour map). **[lab/mp4.py](../EP4/lab/mp4.py)**: pictures to an mp4 with `ffmpeg`, then repeated. **[lab/videos.py](../EP4/lab/videos.py)**: the video of one observer, of all of them side by side, and of the ladder. **[lab/video_around.py](../EP4/lab/video_around.py)**: the views placed around the star, where each observer looks from.

### `research/`
Every question answered by measuring is one script, with an entry in [research.md](research.md) and its output in `research/results/`. `common.py` holds what they share. Two of them prove a refactor changed nothing: `refactor_same_kernel.sh` (the kernel's SASS against git HEAD) and `refactor_same_make.sh` (pictures and videos against git HEAD), with `refactor_golden.sh` and `refactor_golden_diff.py` for everything else.

---

## Part 4. What to be able to say without looking

1. **"A chunk is a random stream."** `curand_init(seed, chunk, 0)`: the chunk number is Philox's subsequence, the upper 64 bits of its 128-bit counter. A chunk uses at most 5 138 numbers of its 2⁶⁶, so streams never meet; with a fixed key Philox is a bijection, so different counters give different numbers. Measured, too.
2. **"Any split of the work gives the same image."** Because of 1, and because the counts are integers. Proved by the tests: halves, passes, GPU = CPU, laptop = A30.
3. **"Persistent threads and a queue."** One grid fills the GPU once; threads take chunks with `atomicAdd` until none are left. Load balance for free, and the SM mask works because idle blocks simply leave.
4. **"The photon is a pure function."** `trace_photon` returns a pixel and writes nothing: the CPU and the GPU run the same source, with two generators that give the same numbers.
5. **"FP32 and FP64 are two builds."** `real` is a `typedef`; `-DSTAR_FP32` switches it.
6. **"The serial part is the image."** Zeroing, copying and saving 5 GB do not shrink with SMs (`run/pass.cu` times each phase), so the whole run scales 19.3× while the photons scale 36.3×.

## Try it yourself (in WSL, `~/aga511/EP4`, with the conda environment's Python)
```
python main.py test                               # the 12 checks, ~1 min
python main.py measure --plan                     # what a measurement would run, and how long
engine/build/star_gpu64 --help                    # the engine's own options
../EP3/buffon -n 1e9 -p 32 -m 4                   # EP3 on 4 SMs: PI=…, SMS_USED=4, CYCLES=…
```

## The split (2026-11-25)
Every file now has one job. The engine went from 31 files to 44: `run/options.cu` became the command line and `run/work.cu`; `main.cu` gave `run/pass.cu` one pass; `run/report.cu` gave `run/observer_files.cu` an observer's files; `run/run.cuh` gave `clock.cuh` and `host.cuh`; `gpu/gpu.cu` kept the processor and gave the kernel and the launch their own headers (still one translation unit); `cpu/cpu_device.cu` and `gpu/gpu_check.cuh` were cut out. The kernel's machine code is identical (`research/refactor_same_kernel.sh`), so are the four binaries' images (`research/bit_for_bit_reference.py`). The Python went from 25 modules to 67, moved verbatim by a script (`main.py`'s menu became `lab/menu.py`); every analysis value, figure, plan, video and picture is identical (`research/refactor_golden.sh`, `refactor_same_make.sh`), and the 12 tests pass. Old name → new name, for reading the walkthrough: `engine.py` → `build.py`, `engine.py`, `key_values.py`, `observer_files.py`, `files.py`, `paths.py`; `analysis.py` → `independent_images.py`, `frames.py`, `observer_files.py`; `runs.py` → `runs.py`, `run_page.py`, `run_index.py`; `parts.py` → `parts.py`, `part_plans.py`, `part_results.py`, `analysis_*.py`; `scaling.py` → `scaling*.py`, `figure_style.py`; `plan.py` → `plan.py`, `minimum_n.py`, `prediction.py`, `plan_display.py`; `explainer.py` → `explainer.py`, `explain_*.py`; `videos.py` → `videos.py`, `frames.py`, `mp4.py`, `video_around.py`; `device.py` → `device.py`, `occupancy.py`, `compiled_kernel.py`; `checks.py` → `checks.py`, `check_images.py`; `comparison.py` → `comparison*.py`; `environment.py` → `environment.py`, `launch_lines.py`; `make.py` → `make.py`, `ladder.py`; `budget.py` → `budget.py`, `blur.py`; `main.py` → `main.py`, `menu.py`.
