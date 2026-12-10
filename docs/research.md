# EP4 research log

**What this is.** The questions we asked of the engine and the hardware while building EP4, each answered by a measurement that can be repeated. Not a product: one standalone script per question in [`EP4/research/`](../EP4/research/), each printing what it measured and saving that output in `EP4/research/results/<script>.txt` (with the date, the machine, the engine's code hash and the nvcc build on top). The products (`main.py`) don't depend on any of it.

**How to run one** (from `EP4/`, in the `aga511` environment):

```bash
python research/register_liveness.py
```

Each script ends with what we found the first time ("Found on 2026-11-22: …"), so a re-run on another day or another machine can be compared with it at a glance. `research/common.py` holds what they share: compiling the kernel alone (cubin or PTX), reading its SASS and its register report, the SM's limits, the occupancy arithmetic, and the recorded output.

## The scripts

| Script | Question | Runs | Time |
|---|---|---|---|
| [`sm_limits.py`](../EP4/research/sm_limits.py) | what the SM can hold (registers, warps, blocks) | the GPU | seconds |
| [`fp64_in_fp32_kernel.py`](../EP4/research/fp64_in_fp32_kernel.py) | Q1: why the FP32 kernel has FP64 instructions | compile only | ~30 s |
| [`nop_runs.py`](../EP4/research/nop_runs.py) | Q2: what the FP64 kernel's 1063 `NOP`s are | compile only | ~1 min |
| [`pass_order.py`](../EP4/research/pass_order.py) | Q3: is the second pass slower? | GPU FP64 | ~1 min |
| [`cpu_baseline.py`](../EP4/research/cpu_baseline.py) | Q4: how much the one-core CPU baseline moves, and why | CPU (and the GPU once) | ~4 min |
| [`clock_reasons.py`](../EP4/research/clock_reasons.py) | why the GPU's clock falls | GPU | ~1 min |
| [`register_sweep.py`](../EP4/research/register_sweep.py) | registers → occupancy → speed, with `-maxrregcount` caps | GPU, 13 builds | ~10 min |
| [`a30_registers.py`](../EP4/research/a30_registers.py) | how many registers the kernel will use on the A30 | compile only | ~1 min |
| [`front_end_registers.py`](../EP4/research/front_end_registers.py) | why sm_80 needs more registers than sm_120 | compile only | ~3 min |
| [`register_liveness.py`](../EP4/research/register_liveness.py) | where in the code the registers go | compile only | ~1 min |
| [`a30_prediction.py`](../EP4/research/a30_prediction.py) | how fast the A30 should be, before measuring it | compile only | ~1 min |
| [`register_cap_instructions.py`](../EP4/research/register_cap_instructions.py) | why capping registers for occupancy is slower: the code it makes | compile only | ~2 min |
| [`binning_costs.py`](../EP4/research/binning_costs.py) | how much the bins (frames, nμ) blur the image, and what sharpness costs | nothing (a calculation) | seconds |
| [`bit_for_bit_reference.py`](../EP4/research/bit_for_bit_reference.py) | a tool, not a question: `save` before a refactor, `compare` after | all 4 binaries | ~1 min |
| [`chunk_streams.py`](../EP4/research/chunk_streams.py) | do the chunks' Philox streams ever overlap or depend on each other? | CPU (engine headers) + numpy | ~3 min |
| [`buffon_precision_floor.py`](../EP4/research/buffon_precision_floor.py) | the best π EP3 can give in FP64, FP32, FP16 (all 2⁶⁴ pairs counted) | GPU | ~10 s |
| [`buffon_six_decimals.py`](../EP4/research/buffon_six_decimals.py) | EP3's "6 decimals in 14 min / 51 s", run directly instead of predicted | GPU | ~17 min |
| [`a30_save_noise.py`](../EP4/research/a30_save_noise.py) | why the A30's whole run scaled only 2.9×: every save time, in order | nothing (reads both measurements) | seconds |
| [`occupancy_rule_applied.py`](../EP4/research/occupancy_rule_applied.py) | a fix, not a question: today's occupancy rule applied to both measurements' `occupancy.json` (`--write`) | nothing | seconds |
| [`spot_fractions.py`](../EP4/research/spot_fractions.py) | do the spots block exactly their area? | nothing (reads the 2048² run) | seconds |
| [`sm_mask_same_image.py`](../EP4/research/sm_mask_same_image.py) | does every SM count give the same image? | the GPU engine, 8 runs of 10⁸ photons at 256² | ~1 min |
| [`philox_streams.py`](../EP4/research/philox_streams.py) | the TCD's Philox figure: are chunks independent at every distance, and are the numbers random in a warp's order? | numpy Philox (3.4·10⁸ numbers) and the CPU probe (10⁵ chunks) | minutes |
| [`philox_numpy.py`](../EP4/research/philox_numpy.py) | (a module, not a question) Philox in numpy and the engine probe, shared by `chunk_streams.py` and `philox_streams.py` | — | — |
| [`ep2_comparison.py`](../EP4/research/ep2_comparison.py) | does today's EP4 still reproduce EP2's physics? (the TCD's §1.10, which left the lab on 2026-11-22) | the CPU engine and EP2's C engine, 10⁷ photons each at 200² | seconds |
| [`independent_comparison.py`](../EP4/research/independent_comparison.py) | level 6 again, for a figure in Portuguese: the GPU against the sequential CPU with independent photons | the lab's own check, 10⁸ photons per side at 1024² | ~1 min |
| [`strong_large_n.py`](../EP4/research/strong_large_n.py) | strong scaling at N = 10¹¹ in FP32: does the whole run get nearer the ideal when the photons dominate? | GPU, 1 to 36 SMs, 2 repeats | ~32 min |
| [`refactor_same_kernel.sh`](../EP4/research/refactor_same_kernel.sh) | a tool: is the GPU kernel's machine code the same as git HEAD's? | compile only | ~1 min |
| [`refactor_same_make.sh`](../EP4/research/refactor_same_make.sh) | a tool: are `make`'s pictures and videos the same as git HEAD's? | GPU | ~2 min |
| [`refactor_golden.sh`](../EP4/research/refactor_golden.sh), [`refactor_golden_diff.py`](../EP4/research/refactor_golden_diff.py) | a tool: `before` and `after` a refactor, every analysis, comparison, plan and help text, then the diff | GPU (the binaries) | ~4 min |

## The entries

### 2026-11-22 · Q1: FP64 instructions in the FP32 kernel · [`fp64_in_fp32_kernel.py`](../EP4/research/fp64_in_fp32_kernel.py)
- **Question.** The instruction mix found FP64 instructions in the FP32 kernel. Is a `double` leaking in somewhere?
- **How.** `ptxas --warn-on-double-precision-use`, the FP64 instructions in the SASS, and the `.f64` operations in the PTX mapped to source lines through `-lineinfo` (`.loc` with `inlined_at`).
- **Result.** 12 SASS instructions, 3 per call (`I2F.F64.S64` → `DMUL` by a constant → `F2F.F32.F64`), in each of the 4 `sinf`/`cosf` calls: real.cuh:26/28, used at photon.cuh:36–37 (the surface point) and 56–57 (the local azimuth).
- **Meaning.** This is CUDA's own Payne–Hanek argument reduction: it multiplies by 2/π in high precision, and only runs for |x| > ~10⁵ rad. Our angles are below 2π, so it never runs. No leak, and nothing to fix.

### 2026-11-22 · Q2: the `NOP`s · [`nop_runs.py`](../EP4/research/nop_runs.py)
- **Question.** The FP64 kernel has 1063 `NOP`s (39% of its 2744 instructions). Are they alignment padding that never runs?
- **How.** The runs of consecutive `NOP`s in the SASS: their lengths, and the instructions before and after them.
- **Result.** 304 runs, 233 of them exactly 4 long, mostly right before a `DFMA`, `DMUL` or `DADD` that needs the previous FP64 result. Only 9 are padding, at the end. FP32 has 87 `NOP`s, mostly single ones before a branch's reconvergence point.
- **Meaning.** The guess was wrong. They are waits: this GPU has few FP64 units, the compiler knows their latency, and it makes the warp wait. They are executed. This is also why the instruction mix is *static*: it counts instructions in the code, not instructions executed.

### 2026-11-22 · Q3: the slow second pass · [`pass_order.py`](../EP4/research/pass_order.py)
- **Question.** Once, pass 2 ran 5× slower after a 12 s save. Did the clock drop while the GPU idled?
- **How.** Two passes of 4 observers, both orders (equator side first, pole side first), N = 10⁷ and 10⁸, 3 repeats. For each pass: the kernel time and the cycles of the slowest SM. The same cycles at a different time would mean the clock moved.
- **Result.** Not reproduced. A pass right after the clock drop was the fastest. At 10⁷ (kernels of 25–44 ms) pass 2 / pass 1 ranged from 0.63 to 1.60, in either order; at 10⁸ (~157 ms) from 0.99 to 1.00. In the re-run, the slow kernels also took more **cycles** on the slowest SM, in proportion: the clock was the same, the work wasn't.
- **Meaning.** At 10⁷ there are 9 766 chunks of 1024 photons for 27 648 resident threads (36 SMs × 768, the launch the occupancy API picks), so a thread gets one chunk or none, and the slowest SM decides the time. That is the reason for the minimum N in the products: at least 32 chunks per resident thread (and 1 s of work), so every SM has its fair share.

### 2026-11-22 · Q4: the CPU baseline · [`cpu_baseline.py`](../EP4/research/cpu_baseline.py)
- **Question.** The CPU's one-core FP64 speed was 7.0–8.0·10⁶ photons/s during the sweeps and 8.8–9.1·10⁶ in every re-run. Does the GPU take the laptop's power?
- **How.** Pinned to each logical CPU (`taskset`); not pinned, 8 runs; alone vs with `nvidia-smi` sampling; before vs right after a long GPU run.
- **Result (first run, morning).** 8.8–9.1·10⁶ in every case: not the core, the run length, the GPU's heat or the monitor.
- **Result (the script's re-run, afternoon).** Wider: pinned, 7.6·10⁶ (CPU 0) to 9.4·10⁶ (CPUs 17–18), rising roughly with the CPU's number; not pinned, 8.0–8.9·10⁶; the monitor changes nothing (ratio 1.01); right after 36 s of GPU FP32, 0.98×. The spread between cores and between runs (~20%) is as large as the sweep's gap, so the sweep's 7.0–8.0·10⁶ is within the CPU's normal variation, not a GPU effect.
- **Meaning.** The shared-power guess isn't supported. The baseline varies ~25% between sessions, so the speedups against the CPU are given with the CPU's rate measured on the same day ("82×, ~65× on other days"). The CPU is a reference only; the GPU's own scaling doesn't depend on it.

### 2026-11-22 · Why the clock falls · [`clock_reasons.py`](../EP4/research/clock_reasons.py)
- **Question.** The clock drops from ~2.88 GHz on 1 SM to ~1.95 GHz on 36. Is it the register spills (they appeared at the same time), or power?
- **How.** `nvidia-smi`'s `clocks_event_reasons.*` (the driver's own reasons for holding the clock down), sampled every 250 ms during three runs: FP32 on 36 SMs, FP64 on 36 SMs, FP32 on 1 SM.
- **Result.** FP64, and FP32 on 1 SM, run at 2880–2895 MHz, held by `reliability` (the voltage ceiling). FP32 on 36 SMs is held by `sw_power_cap`: the enforced limit moves between 85 and 115 W (the default is 80 W and the maximum 115 W, likely Dynamic Boost), and the clock follows it. In the re-run: 2020 MHz in the first sample (133 W drawn), then 2620–2690 MHz at the 115 W limit. FP64 on 36 SMs draws only ~57 W.
- **Meaning.** It's power, not spills: FP64 keeps the clock because its few FP64 units draw less. We don't lock clocks or change power limits (system settings); instead, the speed is also measured in cycles, which don't depend on the clock.

### 2026-11-22 · The SM's limits · [`sm_limits.py`](../EP4/research/sm_limits.py)
- **Result (RTX 5070 Laptop, cc 12.0).** 36 SMs; per SM: 65 536 registers, 1536 threads (48 warps), 24 blocks, 102 400 B of shared memory; warps of 32. Registers are allocated 8 per thread at a time (256 per warp).
- **The A30 (cc 8.0)** can't be queried from here. From NVIDIA's Ampere tuning guide: 56 SMs; 65 536 registers, 2048 threads (64 warps), 32 blocks per SM.

### 2026-11-22 · Register sweep · [`register_sweep.py`](../EP4/research/register_sweep.py)
- **Question.** The registers limit occupancy (80 registers → 0.50 in FP64). Would more warps per SM be faster?
- **How.** Cap the registers with `-maxrregcount` (FP64: none, 72, 64… 32; FP32: none, 64… 32) and measure the launch's occupancy, the spills, the kernel time, the cycles, the clock and whether the image is the same. The first run (scratch, kept in `runs/kernel/2026-11-22_12-02-39-registers-sweep`) ran the caps in order; the script now interleaves them (forward, then backward) and gives the speed in cycles too.
- **Result (first run).** FP64: occupancy follows the register limit exactly; 80 → 0.50 and 72 → 0.58 run at the same speed; 40 → 1.00 is 9% slower, with 344 B spilled. Images identical at every cap. FP32 was inconclusive: the clock fell from 2748 to 2017 MHz during the sweep.
- **Result (interleaved run, N = 10⁹ FP64 / 10¹⁰ FP32, 3 repeats).** The clock stayed steady this time (FP64 2881–2886 MHz, FP32 2700–2730, except 2605 at cap 32), and cycles and time agree:

  | FP64 registers | 80 | 72 | 64 | 56 | 48 | 40 | 32 |
  |---|---|---|---|---|---|---|---|
  | occupancy | 0.50 | 0.58 | 0.67 | 0.75 | 0.83 | 1.00 | 1.00 |
  | spilled (B) | 0 | 0 | 24 | 84 | 164 | 344 | 444 |
  | cycles vs uncapped | 1.000 | 0.995 | 0.998 | 1.049 | 1.068 | 1.094 | 1.096 |

  | FP32 registers | 67 | 55 | 52 | 48 | 40 | 32 |
  |---|---|---|---|---|---|---|
  | occupancy | 0.58 | 0.75 | 0.75 | 0.83 | 1.00 | 1.00 |
  | spilled (B) | 0 | 0 | 0 | 24 | 80 | 156 |
  | cycles vs uncapped | 1.000 | 1.012 | 1.031 | 1.037 | 1.038 | 1.049 |

  Images identical at every cap. (FP32's caps of 64 and 56 give 55 and 52 registers: the compiler goes below the cap.)
- **Meaning.** On the laptop, more occupancy never pays. FP64 is bound by its few FP64 units, not by latency: up to 0.67 it's free (0.5% faster at 72), beyond that the spills cost up to 10%. FP32 is fastest uncapped: even without spills (55 registers, 0.75), it's 1% slower, because the compiler has to recompute values or schedule worse to fit. The register limit isn't hiding speed here. On the A30 (fast FP64, 96 registers, occupancy 0.33) the answer may differ: run this script there on Monday.

### 2026-11-22 · Registers on the A30 · [`a30_registers.py`](../EP4/research/a30_registers.py)
- **How.** Compile only, for sm_80, and read `ptxas -v`; then the occupancy arithmetic with the A30's limits.
- **Result.** FP64 96 registers, FP32 76, no spills (against 80 / 67 on sm_120): 21 / 25 warps of 64, so occupancy at most 0.33 / 0.39 (672 / 800 threads per SM).

### 2026-11-22 · Why sm_80 needs more registers · [`front_end_registers.py`](../EP4/research/front_end_registers.py)
- **Question.** Same code, same compiler: why 96 registers on sm_80 and 80 on sm_120?
- **How.** Separate the two halves of the compiler. The front end (NVVM) turns C++ into PTX for a `compute_XX`; the back end (`ptxas`) turns PTX into SASS for an `sm_XX`. Make the PTX for each compute_XX and assemble it both for sm_120 and for its own SM.
- **Result.** The jump is in the front end, exactly at compute_100:

  | PTX made for | FP64 on sm_120 | FP64 on its own SM | FP32 on sm_120 | FP32 on its own SM | FP64 PTX branches |
  |---|---|---|---|---|---|
  | compute_75 … 90 | 98 | 96 | 71 | 72–76 | 107 |
  | compute_100 … 110 | 80 | 84 | 67 | 70 | 90 |
  | compute_120 | 80 | 80 | 67 | 67 | 90 |

  Assembled for the same SM, the older PTX needs 18 more registers in FP64. `ptxas` adds only 2–5 between SMs.
- **Meaning.** CUDA 13 compiles for Blackwell and later (compute_100+) with a newer NVVM (based on LLVM 18); older targets keep the older one. Its PTX has fewer branches. The newer front end can't be asked for from `nvcc`: `-nvvm-latest` is a libNVVM/nvJitLink option, and nvcc rejects it.

### 2026-11-22 · Where the registers go (liveness) · [`register_liveness.py`](../EP4/research/register_liveness.py)
- **Question.** To lower the registers, would we have to change the physics? Is it the number of variables?
- **How.** `nvdisasm -plr -lrm count` prints, for every instruction, how many registers are live at that moment. `nvdisasm -g -gi` gives each instruction's source line and the lines it was inlined at. Joined by address.
- **Result.** FP64 peaks at 74 live (80 allocated), FP32 at 63 (67). Both peaks are inside `sin`/`cos` (real.cuh:27/29 in FP64, 26/28 in FP32) called for the local azimuth in `sample_emission_direction` (photon.cuh:56–57, from photon.cuh:124). Elsewhere: the photon's physics has a median of 59 live in FP64 (54 in FP32); Philox 31–65.
- **Meaning.** A register is held only while its value is live, and values that never overlap share one. The count is the **peak** of simultaneously live values (doubles and 64-bit integers take 2), not the number of variables. At the peak, all of these are live together: the surface point (kept for the spot test and the pixel), the direction's ingredients, Philox's state, the loop's indices, the five 64-bit tallies, and sin/cos's own temporaries. Ways down without changing the results: `sincos` instead of separate `sin` and `cos`, 32-bit counters inside a chunk, and one tally fewer (missed = simulated − blocked − recorded). None of it was done: the laptop wouldn't gain (see the register sweep), and the A30 sweep decides first.

### 2026-11-22 · The bins blur the image · [`binning_costs.py`](../EP4/research/binning_costs.py)
- **Question.** Are the images as sharp as their pixels? How do the observers and the bins (`nphi` = frames, `nμ`) interact?
- **How.** The engine ([photon.cuh](../EP4/engine/physics/photon.cuh), `observer_bin` and `pixel_index`): a photon's direction picks its frame (azimuth, 2π/frames per bin) and its μ bin (2/nμ per bin), and its pixel is its surface point **projected along its own direction**. So a frame blends every view inside its cell. The blur is about R·2π/frames along the rotation and R·Δi across it, with Δi the bin's width in inclination (R = size/2 pixels).
- **Result (1024², 300 frames, nμ 95).** About 11 px along the rotation and at the equator (the rule nμ = frames/π balances the two there); 21 px at 30°, 12.5 px at 60°; **the polar bin spans 0–11.8°: up to 105 px**. Equal-μ bins hold equal photons but not equal angles: Δi ≈ (2/nμ)/sin i, and the polar bin is ≈ 2/√nμ wide.
- **Meaning.** Two axes with two costs. *Resolution* (frames, nμ) sets the blur and the photons: N = SNR²·nμ·frames·(π/4)·size²·(1 + 2a/3), so halving the blur costs 4× the photons, and keeping the blur in pixels while doubling the size costs 16×. *Image size* (pixels × frames × observers × 4 bytes) sets the memory, and past the GPU's memory the passes, each of which traces all N again. The **observers** cost no photons (each keeps its own bin's photons), only memory. A 1k image at 300 frames has about 100 independent elements across the disk; pixel-sharp images (frames ≈ π·size, nμ ≈ size) are out of reach with EP2's algorithm. "Peel-off" (every photon added to every observer and frame with its exact geometry) would remove the blur and the 1/(nμ·frames) dilution, but it is another algorithm (for the TCD). In the products: `measure`'s **costs** section (report section 6).

### 2026-11-22 · Why more occupancy is slower here · [`register_cap_instructions.py`](../EP4/research/register_cap_instructions.py)
- **Question.** The register sweep says that capping the registers to raise the occupancy never paid on the laptop. But a spill just goes to local memory: why would that be slower? Does synchronization get messy?
- **How.** For each `-maxrregcount` cap, the kernel's machine instructions (static), the spill stores and loads (`STL`, `LDL`), and the compiler's registers and spilled bytes; next to the register sweep's cycles.
- **Result.**

  | FP64 cap | registers | spilled | instructions | STL / LDL | cycles (sweep) | occupancy |
  |---|---|---|---|---|---|---|
  | none | 80 | 0 B | 1681 (1.000×) | 2 / 3 | 1.000 | 0.50 |
  | 72 | 72 | 0 B | 1.021× | 2 / 3 | 0.992–0.995 | 0.58 |
  | 64 | 64 | 24 B | 1.055× | 5 / 5 | 0.998 | 0.67 |
  | 40 | 40 | 344 B | 1.153× | 68 / 48 | 1.09 | 1.00 |

  In FP32, 55 registers with **0 B spilled** already has 4.9% more instructions and costs 1.2% more cycles; 32 registers: +11% instructions, 156 B spilled. (The few `STL`/`LDL` in the uncapped builds are the thread's small local arrays, not spills.)
- **Meaning.** Occupancy itself costs nothing; **taking registers away does**, in two steps. (1) Before any spill, the compiler keeps fewer values alive: it recomputes some instead of keeping them, and it can overlap fewer independent instructions. (2) Then it spills: each spilled value is a store and a later load. "Local" memory is private to the thread but lives in device memory, cached by L1 and L2: an L1 hit costs ~30 cycles, an L2 hit hundreds. And L1 is shared by every warp on the SM, so more warps × more spilled bytes means more traffic in the same cache: at 40 registers, 344 B × 1536 threads ≈ 530 KB of spills per SM, more than its L1. More warps would only pay back if the SM had idle units waiting on latency, and it doesn't here: in FP64 every warp queues for the few FP64 units (1:64), and in FP32 28 warps already keep the units busy. No synchronization is involved: the kernel has no `__syncthreads`, and spills are per thread. On the A30 (fast FP64, 96 registers, occupancy 0.33) the balance may differ: the register sweep there will say.

### 2026-11-23 · The A30, predicted · [`a30_prediction.py`](../EP4/research/a30_prediction.py)
- **Question.** How fast should the A30 be, in FP32 and FP64, before we measure it at IAG? (For the class: predict, then measure.)
- **How.** The laptop's 1k measurement gives the photons per clock cycle per SM (FP32 0.109, FP64 0.0064). The A30's SM (datasheet) has half the FP32 lanes but a separate INT32 pipe, and 16× the FP64 units; ~1.41 GHz, 56 SMs. FP32 per cycle per SM: between 0.5× (everything was lane-bound) and 1× (the separate integer pipe compensates). FP64: no longer bound by its FP64 units, so 0.6–0.85× the A30's FP32. The registers and occupancy come from compiling for sm_80.
- **Result (predicted).** FP32 4.3–8.6·10⁹ photons/s on 56 SMs (0.4–0.8× the laptop); FP64 2.6–7.3·10⁹ (4–11× the laptop). 96 / 76 registers, occupancy ≤ 0.33 / 0.39; minimum N ≈ 2.6·10⁹ (FP64), 4.3·10⁹ (FP32). The 2k showcase at SNR 10 (4 observers, one pass in 24 GB): 31–61 min.
- **Meaning.** On the A30 the precision trade-off flips: FP64 costs about as much as FP32, where on the laptop it is 17× slower. The range is wide because this kernel is mostly integer and FP32 work, not one unit's peak; the measurement at IAG narrows it to a number.

### 2026-11-25 · The chunks' random streams never overlap · [`chunk_streams.py`](../EP4/research/chunk_streams.py)
- **Question.** Both EPs give chunk c its own stream with `curand_init(seed, c, 0)`. Can two chunks ever draw the same numbers, or depend on each other? We had tested the generator bit for bit, but never measured the streams themselves.
- **How.** Philox's counter is 128 bits: `curand_init` puts the chunk in the top 64 (the subsequence), and the draws inside a chunk count up in the low 64. (1) A probe built from the engine's own headers traces real photons on the CPU (the same Philox as cuRAND, bit for bit) and reads the counter after every chunk: 102 000 chunks, at the start, across 2³², and at the end of the 2048² run (chunk 1.5·10¹⁰). (2) A numpy copy of Philox, checked against Random123's known answers and the engine's `--test-rng` line, regenerates 65 536 neighbouring chunks of 8192 numbers (EP3's largest chunk, 4096 needles): correlations between chunks, a pair χ², EP3's crossings per chunk, repeats.
- **Result.**
  - Every chunk ends inside its own subsequence. The most any chunk drew: **5 138 numbers** (a photon draws 5, or 6 when it lands in a penumbra: 0.56%); a subsequence holds 2⁶⁶ ≈ 7.4·10¹⁹. EP3: at most 4096 needles × 2 = 8192.
  - Neighbouring chunks, 5.4·10⁸ numbers: number i of chunk c vs number i of chunk c+d, for d = 1, 2, 16, 256, 4096: correlation within ±5·10⁻⁵ (σ = 4.3·10⁻⁵); the pairs on a 64×64 grid: χ²/dof 0.987 ± 0.022. Far apart: chunk c vs c + 2³², +1.6·10⁻⁴ ± 0.9·10⁻⁴; the spots' stream vs chunk 0, +0.004 ± 0.011.
  - The output: EP4's photons recorded per chunk, dispersion 1.004 ± 0.005 and neighbouring-chunk correlation −0.0008 ± 0.0032; blocked by spots, 0.997 and −0.0001. EP3's crossings per chunk of 4096: mean 2607.76 (2·4096/π = 2607.59, +1.4σ), dispersion 0.992 ± 0.006, correlation −0.004 ± 0.004.
  - Repeats in 6.7·10⁷ numbers: no 128-bit block repeats; 521 517 32-bit values repeat an earlier one, where a perfect 32-bit source gives 521 568 ± 722 (there are only 2³² values).
- **Meaning.** Overlap is impossible by construction, and now it is measured too. For a fixed seed, Philox maps each 128-bit counter to a different output (a bijection), and a chunk would need 2⁶⁴ blocks to reach its neighbour's subsequence: it uses ~1300. Independence is measured as well: nothing links neighbouring or far chunks above the noise, and the counts per chunk spread exactly as independent photons and needles do. The 32-bit repeats are the birthday effect: a single number can repeat, as it would from any source, but the streams never do. (EP4's level-6 validation, χ² between chunks [0, C) on the CPU and [C, 2C) on the GPU, was already an independence test on the image.)

### 2026-11-25 · The best π each precision can give (EP3) · [`buffon_precision_floor.py`](../EP4/research/buffon_precision_floor.py)
- **Question.** EP3's slides say FP32 "never gets the 7th decimal" (a bias of ~10⁻⁷) and FP64 gets 14 decimals in 2.7·10¹¹ years. Neither the bias nor the FP64 limit was measured. And cuRAND's `curand_uniform_double` for Philox uses **one** 32-bit draw (checked in `curand_uniform.h` and on the GPU), so even FP64 uniforms take only 2³² values: does that grid cap FP64 too?
- **How.** A needle is one of 2⁶⁴ (centre, angle) pairs of draws. With an ideal generator, the estimate converges to 2/P, where P is the fraction of those pairs that cross. On the GPU, for each of the 2³² angles, a binary search counts the centres that cross (crossing is a prefix in the centre's draw: checked for every angle), with EP3's own arithmetic in each precision (`sin`, `sinf`, `hsin`, cuRAND's transforms). Exact, no sampling: 5 s in FP64.
- **Result.**

  | | pairs that cross (of 2⁶⁴) | π with infinitely many needles | bias | decimals at most | EP3 measured |
  |---|---|---|---|---|---|
  | FP64 | 11 743 562 013 127 994 270 | 3.141592653589796 | +2.8·10⁻¹⁵ | 14 | 3.1415942 ± 0.0000024 (+0.6σ) |
  | FP32 | 11 743 562 753 682 184 622 | 3.141592455479593 | −1.98·10⁻⁷ | 6 | 3.1415926 ± 0.0000014 (+0.1σ) |
  | FP16 | 11 744 976 819 544 092 145 | 3.141214215597848 | −3.78·10⁻⁴ | 3 | 3.1412144 ± 0.0000014 (+0.1σ) |

- **Meaning.** The FP16 line is the check: counting all 2⁶⁴ pairs gives 3.1412142, and EP3's 3.07·10¹² needles measured 3.1412144 ± 0.0000014. FP32's bias is now a number, −1.98·10⁻⁷: it shows at 2σ after ~6·10¹⁴ needles (~90 min of FP32 on this GPU), so EP3's 3·10¹² could not see it. **My guess was wrong:** I expected the 32-bit grid to cap FP64 near 10⁻¹⁰; the offset of half a step makes it a midpoint rule, and the bias is 2.8·10⁻¹⁵, so FP64 can deliver EP1's 14 decimals (in 2.7·10¹¹ years). The bias in FP32 and FP16 comes from their arithmetic (`sinf` and the products rounded to 24 or 11 bits), not from the generator.

### 2026-11-25 · The A30's slow saves are the disk's moment, not the SMs · [`a30_save_noise.py`](../EP4/research/a30_save_noise.py)
- **Question.** On the A30 the whole run scaled only 2.9× (FP64, 56 SMs against 1, p = 0.77), because saving the 5 GB image took ~13 s at 1 and at 56 SMs but ~7 s in between. Does the save depend on the SM count?
- **How.** Every one of the 202 runs of the A30 measurement, in the order it ran, with its save time (`SAVE_TIME`, from the engine); the same for the laptop's 240 runs; the free space on pituna's `/dados` before the measurement and before the 2k image.
- **Result.**
  - On pituna the save time follows the clock, not the SMs. The median of each 40 runs: 12.1 s (16:18–16:52), 8.0, 8.3, 7.3, 7.1 s (to 18:39). Range 6.3–34.8 s. Per SM count, the medians are 7.0–8.6 s, except 56 SMs (10.1 s), where most runs were made early.
  - The strong sweeps' runs on 1 and 56 SMs were the plan's first ones, 16:19–16:41, the slowest half hour of the disk: saves 7.7–19.1 s. The runs on 2–48 SMs came after 17:01.
  - `/dados` is shared: its free space fell from 1918 GB to 1587 GB between 16:18 and 18:59, while our runs kept at most 5 GB at a time. Someone else wrote ~330 GB during the measurement.
  - The laptop's disk is steady: median 4.2 s, every window of 40 runs between 3.95 and 4.37 s, the same on every SM count.
  - The FP64 strong sweep, 1 SM against 56: photons 30.35 → 0.62 s (48.7×), save 13.14 → 12.92 s (1.0×), whole run 46.17 → 16.00 s (2.9×).
- **Meaning.** The A30's whole-run 2.9× is a measurement of pituna's shared disk during that half hour, not of the GPU. The photons' 48.7× is the GPU's number. The lesson of the slide holds either way: saving does not shrink with SMs (1.0×), so it bounds the whole run; but "13 s to save" was the slow moment, and over the measurement the save took 6–35 s (median 7.9 s), against the laptop's steady 4.2 s. **Correction to the roadmap of earlier today:** I had written that the slow saves were "at 1 and 56 SMs"; they were at 16:19–16:41.

### 2026-11-25 · The occupancy rule applied to both measurements · [`occupancy_rule_applied.py`](../EP4/research/occupancy_rule_applied.py)
- **Question.** Both measurements were analysed before the occupancy rule was corrected on 2026-11-23 (a warp's registers come from one of the 4 quarters of the register file). Their `parts/occupancy.json` keep the old rule's warps (25 for 80 registers on the laptop; 19 for 102 on the A30), where the CUDA API, the figures and the slides say 24 and 16. Can the files be fixed without new runs, and does the rest of each measurement still come out the same?
- **How.** (1) The laptop's measurement copied to `/tmp` and re-analysed with `main.py measure --continue` (0 runs missing; today's code); every value of `parts/*.json` compared with the original. (2) The script applies today's rule to the registers each measurement recorded, with that GPU's recorded limits, and refuses to write if any value other than `warps_allowed_by_registers`, `threads_per_sm`, `occupancy_at_most` would change.
- **Result.** The re-analysis reproduced all 1 727 values exactly, except these 14 fields of `occupancy.json` (and 4 new `clock_during_photons_mhz` values that today's `speed` part adds). The script's laptop file is identical to the re-analysed one. Written: 14 values on the laptop (FP64 25 → 24 warps, 800 → 768 threads, 0.52 → 0.50), 18 on the A30 (FP64 19 → 16 warps, 0.30 → 0.25; FP32 25 → 24, 0.39 → 0.375). All now agree with the API's launch lines.
- **Meaning.** The measurements are reproducible from their saved runs by one command, and their occupancy fields now say what the slides say. `measure --continue` is not the way to fix them in place: it rewrites `machine.json` and `plan.json` with today's environment, and on another machine it plans for that machine's GPU (on the laptop, the A30's folder would get 36-SM points). Each measurement's `report.pdf` still prints the old occupancy table.

### 2026-11-25 · EP3's 6 decimals, measured instead of predicted · [`buffon_six_decimals.py`](../EP4/research/buffon_six_decimals.py)
- **Question.** EP3's slide says 6 decimals of π take 14 min in FP64 and 51 s in FP32. Those times come from EP3's fitted model (error = k/√N, T = a + bN), whose largest runs were 3.2·10¹⁰ (FP64) and 10¹¹ needles (FP32): a 50–180× extrapolation. EP3's own check of the model at 10¹¹ FP32 needles had found the time 9% below the prediction.
- **How.** EP3's engine, built from `EP3/buffon.cu` as committed (the same flags as `buffon.py`), on all 36 SMs after a warm-up, at N = (k/10⁻⁶)² with each run's own k: 5.43·10¹² needles in FP32 (3 seeds), 5.66·10¹² in FP64 (1 seed).
- **Result.**
  - FP32: 52.0, 53.1, 58.1 s (median **53.1 s**, predicted 50.7 s: ×1.05); π = 3.141592824, 3.141590830, 3.141592263, each ± 1.02·10⁻⁶ (+0.2σ, −1.8σ, −0.4σ from π).
  - FP64: **830 s = 13.8 min** (predicted 856 s: ×0.97); π = 3.141593319 ± 0.997·10⁻⁶ (+0.7σ).
- **Meaning.** The model's extrapolation holds within 5% in both precisions, and the runs give σ = 1.0·10⁻⁶ as predicted. The slide can now say measured: 6 decimals (an error of 10⁻⁶) in 13.8 min in FP64, 53 s in FP32. At this N, FP32's bias (−1.98·10⁻⁷) is 0.2σ, invisible, as the precision-floor entry above says. One run in three missing π by 1.8σ is what σ means: 6 decimals is the typical error, not a guarantee for every run.

### 2026-11-25 · The split changed nothing · [`refactor_same_kernel.sh`](../EP4/research/refactor_same_kernel.sh), [`refactor_same_make.sh`](../EP4/research/refactor_same_make.sh), [`refactor_golden.sh`](../EP4/research/refactor_golden.sh)
- **Question.** The files were split so that each has one job (31 → 44 engine files, 25 → 67 Python modules). Every result on the slides cites engine code `72b86b63cbf7`, and Friday's A30 runs must be comparable with them. Did anything change but the files?
- **How.** Before touching anything: every output of the Python saved (`refactor_golden.sh before`: the laptop's measurement re-analysed from its runs, the laptop–A30 comparison, every product's `--plan` and `--help`), and the four binaries' images (`bit_for_bit_reference.py save`). The diff tool checked first on two runs of unchanged code: identical. After: the kernel's SASS compiled from git HEAD and from the tree (`refactor_same_kernel.sh`), the four binaries, every saved output again, `make` and the SNR ladder made by git HEAD and by the tree (`refactor_same_make.sh`), the 12 tests, the deterministic research scripts.
- **Result.** The kernel `trace_photons` is the same machine code, instruction for instruction and with its scheduling bits, in FP64 and FP32. The four binaries give the same images, counts and registers (80 / 67), and all 21 builds (every variant) report the same registers, spills and stack frame; their reports only gain the compiler's notes on the 3 new host-only files. Every analysis value, figure, notebook cell, comparison, plan and help text is identical; the only differences are the environment's lines (free memory, the GPU's power, the new code hash). `make` and the ladder: 30 files, every video and picture byte for byte, every record identical but for its code hash, times and timestamp. The 12 tests pass. `chunk_streams.py`, `a30_save_noise.py`, `binning_costs.py`, `buffon_precision_floor.py` reproduce their results.
- **Meaning.** The split is a change of files, not of code: the engine's results, and Friday's, come from the same machine code as `72b86b63cbf7`. Two mistakes the checks caught on the way: two functions called `build` hid the new `build` module (3 tests failed; renamed), and a loop that registers the register-cap build variants had stayed behind in `parts.py` when `REGISTER_CAPS` moved (moved with it). Re-running `a30_prediction.py` today gives the corrected occupancy rule's numbers (0.38 / 0.31, not the 0.39 / 0.33 recorded on 2026-11-23); its results file was kept as recorded.

### 2026-11-28 · The spots block exactly their area · [`spot_fractions.py`](../EP4/research/spot_fractions.py)
- **Question.** The check against EP2 ran without spots (each program places its own), so what checks the spots? Photons leave from points drawn uniformly on the surface, so the share blocked must be the umbras' area plus 40% of the penumbras' (a penumbra lets 60% through).
- **How.** The cap of angular radius α covers (1 − cos α)/2 of the sphere. Three spots of umbra 0.05 rad and penumbra 0.10 rad, against the count of blocked photons in the run of the 2048² image: 1.56·10¹³ distinct photons, every chunk once. (Summing the measurement's runs would not do: they all start at chunk 0, so they count the same photons again.)
- **Result.** The umbras cover 0.187461% of the surface and the penumbras 0.561914%. Predicted blocked: 0.412227%. Counted: 64 503 134 475 of 15 647 443 627 071 photons = 0.412228%, +0.80σ.
- **Meaning.** The spot test (the squared chord, the umbra, the penumbra's 60%) and the uniform surface point are right to one part in 10⁴ of the blocked fraction. The penumbra's share also matches `chunk_streams.py`'s count of photons that draw a sixth number (0.56%).

### 2026-11-29 · The same image on every SM count · [`sm_mask_same_image.py`](../EP4/research/sm_mask_same_image.py)
- **Question.** The SM mask lets one launch run on 1 to 36 SMs, and the scaling measurements rest on it. "The same image on 1, 2, 9, 36 SMs" had been checked once, by hand, while building the mask (2026-11-21), with no record in `runs/`; `main.py test` checks halves, passes and GPU = CPU, not SM counts.
- **How.** The GPU engine at N = 10⁸, 256², 300 frames, 4 observers, seed 42, on 1, 2, 9 and all SMs, in FP64 and FP32; the hash of the image files of each run, and the chunks each SM traced (its `SM` lines).
- **Result.** FP64: image `aae732b3887debe2` on 1, 2, 9 and 36 SMs; FP32: `b9adbcadf9e031b1` on all four. The chunks per SM, at 36 SMs: 2 688 to 2 784 (FP64, 3.6% apart) and 2 688 to 2 777 (FP32); at 2 SMs, 0.12% and 0.01%.
- **Meaning.** Who traces a chunk never changes its photons: the same image, bit for bit, on every SM count, in both precisions. The queue balances the SMs to a few percent at this small N (about 3.5 chunks per thread); the build note's "within 0.1%" was at a larger N.

### 2026-11-29 · The Philox streams, for the TCD · [`philox_streams.py`](../EP4/research/philox_streams.py)
- **Question.** The talk and the TCD claim the chunks' streams are independent. `chunk_streams.py` measured it at five distances; the plan asked for a figure, and for a test of the numbers in the order the GPU really consumes them.
- **How.** Philox in numpy (now a module, [`philox_numpy.py`](../EP4/research/philox_numpy.py), shared with `chunk_streams.py`, whose results came out the same line for line after the move), checked first against Random123 and the engine. (1) Number i of chunk c against number i of chunk c + d, 65 536 chunks × 5 120 numbers (1024 photons × 5), 24 distances from 1 to 4096. (2) A warp's order: 32 consecutive chunks interleaved (number 0 of each, then number 1 of each, …), 3.4·10⁸ numbers, through equidistribution (1024 cells), pairs (64²), triples (16³), the maximum of 8, and correlations at lags 1, 2, 31, 32, 33, 1024. (3) Photons recorded per chunk, from the engine's own photons (the probe, 10⁵ chunks), against the binomial of independent photons.
- **Result.** (1) All 24 correlations inside ±2σ (|z| ≤ 1.66); Σz²/24 = 0.79 (1 ± 0.29). (2) χ²/dof 0.995 (p 0.54), 0.996 (p 0.57), 0.948 (2.3σ low: in eleven tests, one battery in five shows such a deviation), 1.09 (p 0.25); every lag within 1.6σ. (3) χ²/dof = 0.94 ± 0.21 (p 0.60), dispersion 1.0039 ± 0.0045. Figure: `results/philox_streams/philox_streams.png` (Portuguese labels), also in `tcd/figures/` and the deck.
- **Meaning.** No dependence between chunks at any distance tried, and nothing non-random in the order the GPU draws the numbers. The quality of Philox itself is its authors' result: Salmon, Moraes, Dror and Shaw, "Parallel Random Numbers: As Easy as 1, 2, 3" (SC11, 2011), whose abstract says all their counter-based generators pass rigorous tests "including TestU01's BigCrush" (checked in the paper on 2026-11-29). An external battery (TestU01, PractRand) on our own streams would need a download: not done.

### 2026-11-30 · EP4 against EP2, with today's engine · [`ep2_comparison.py`](../EP4/research/ep2_comparison.py)
- **Question.** TCD §1.10 and the talk rest on one run of 2026-11-22 (`runs/checks/2026-11-22_11-29-37-ep2-cpu64`), made by a lab check that left the code that day, and kept only as an English figure. Does today's engine give the same result, and can the figure be drawn in Portuguese?
- **How.** The old check's method, ported: the same star without spots (each program would place its own), EP2's grid of observers (the box centres for 4 observers, nmu = 47), 10⁷ photons, 200², 150 frames, seed 42; EP2's C engine compiled from `EP2/engine` with gcc, the EP4 CPU engine in FP64; frames summed; χ² over the pixels with a + b ≥ 20. The figure through `lab/independent_images.py`, whose labels are now Portuguese.
- **Result.** χ²/dof = 1.0033 over 10 350 pixels (+0.24σ), photons per observer within 0.9σ: the same numbers as on 2026-11-22, to the last digit. Figure: `results/ep2_comparison/comparison.png`, now `tcd/figures/ep2_comparison.png` and the deck's.
- **Meaning.** The 2026-11-26 refactor and everything since left the physics unchanged; the EP2 check is reproducible again, with today's code.

### 2026-11-30 · Level 6 again, in Portuguese · [`independent_comparison.py`](../EP4/research/independent_comparison.py)
- **Question.** The deck's extra "O nível 6" showed the measurement's English figure (`runs/measure/2026-11-22_20-25-24-Welton-all/validation/independent-gpu64/comparison.png`). Redraw it with the Portuguese labels, from the same check.
- **How.** The lab's `checks.compare_independent` on the measured star (1024², 300 frames, 4 observers, seed 42), 10⁸ photons per side: chunks [0, 97 656) on the CPU, [97 656, 195 313) on the GPU, FP64; χ² in blocks of 8 × 8 pixels.
- **Result.** See `results/independent_comparison.txt`; the script compares it with the measurement's χ²/dof = 0.9904 over 51 899 blocks.

### 2026-12-01 · Strong scaling at N = 10¹¹, FP32 · [`strong_large_n.py`](../EP4/research/strong_large_n.py)
- **Question.** The measured strong sweeps use small N on purpose (FP64 4·10⁹, FP32 5·10¹⁰), so a run on one SM ends in minutes; there saving the 5 GB image is a large part of a run on all SMs. Swept at N = 10¹¹ in FP32, does the whole run get nearer the ideal? And the talk said FP32's speedup falls at 36 SMs without showing its Amdahl figure.
- **How.** The measured star (1024², 300 frames, 4 observers, seed 42), N = 10¹¹, FP32, on 1, 2, 3, 4, 6, 9, 12, 18, 24 and 36 SMs, two repeats, medians; the busiest SM's cycles give the cycle speedup, and cycles over the photon time the clock during the photons. Run at 01:43 on a quiet laptop (GPU idle, Docker idle, on AC). The first start, on 2026-11-30, was stopped: Docker builds shared the power budget.
- **Result.** At 36 SMs: the photons 36.24× in cycles, 28.81× in seconds; the clock during the photons 2.771 GHz on 1 SM, 2.77–2.81 up to 24 SMs, 2.203 at 36 (2.14 and 2.27 in the two repeats); 36.24 × 2.203/2.771 = 28.81. The whole run 17.96× (332.9 s → 18.5 s); Amdahl fitted on all points p = 0.9806 (serial 6.45 s), from the two ends 0.9713. Against 2026-11-22's problem-size sweep at the same N (1 SM vs 36): photons 308.8 → 9.11 s then, 322.0 → 11.18 s now; the whole run 21.4× then, 18.0× now. Figure: `tcd/figures/amdahl_n_grande.png` and the deck's.
- **Meaning.** The work scales (cycles on the ideal); the seconds lose to the clock, which falls only when all 36 SMs run FP32, and fell further tonight, in 11 s runs, than on 11-22 (2.73 GHz in 4.5 s runs). The cause was measured on 11-22 (`clock_reasons.py`): FP32 on 36 SMs hits the software power cap, whose limit moves between 85 and 115 W (Dynamic Boost); it was not recorded tonight. At 36 SMs the two limits add up: saving and setting up take 7.4 s, 40% of the run, and the lower clock stretches the photons from 8.9 s (what the speedup in cycles would give) to 11.2 s; a larger N dilutes the first, not the second. (Corrected 2026-12-05: this line first said the power, not saving, held the whole run back, but the run's own numbers give saving the larger share.) In the talk: the slide "Amdahl em FP32, com N = 10¹¹", after "O teste de Amdahl".

### 2026-12-09 · The pictures' scale: the exposure, not each image's brightest pixels · [`exposure_scale.py`](../EP4/research/exposure_scale.py)
- **Question.** The user, after the hand-in: the images are photon counts, so N works like a camera's exposure time; to compare two images of different N they must be normalized. The pictures were scaled each by its own 99.9th percentile (`lab/frames.py`). Was that a fair comparison across N? And is the "measured SNR" measured?
- **How.** A small star (128², 30 frames, the observer at 60°, seed 42, FP32 on the GPU), N = 10⁶ to 10⁹; frame 0 with the old white (the 99.9th percentile of 30 frames) and with white at 1.25 times the count expected at the disk's centre for this N (`snr.center_count`: the TCD §1.9 formula at μ = 1).
- **Result.** The old white over the expected centre: 8.69, 2.61, 1.45 and 1.11 for N = 10⁶ … 10⁹; the measured centre within 1% of the expected one. A short exposure was scaled to its own noise peaks, so it looked dimmer, not only noisier. Figure: `results/exposure_scale/exposure_scale.png` (Portuguese labels). And the "measured SNR" is √(the measured mean count) (`snr.py`): the count is measured, the Poisson noise assumed; what measures the noise is the χ² between independent images (χ²/dof 0.990 in the measurement, 1.0033 against EP2).
- **Meaning.** The pictures are now scaled by the exposure: a count over the count expected at the centre, white at 1.25 times it (`frames.WHITE`), so every N shows the star equally bright and only the noise changes; dividing by it does not change the SNR. "SNR measured" became "SNR from the measured count" in the lab (`snr_from_count`), the READMEs and the TCD (§1.9 gets "O que é medido" and "As imagens como fotografias").

### 2026-12-09 · Shrink the counts, then color them · [`shrink_order.py`](../EP4/research/shrink_order.py)
- **Question.** The first ladder rerun with the exposure scale (`runs/make/2026-12-09_22-36-42-ladder-…`) showed its 10¹⁰ panel gray and its 10⁹ panel nearly black. The ladder's panels are 384 pixels from 1024² frames: the lab colored each frame, then shrank it. Does the order matter?
- **How.** Synthetic Poisson frames of a limb-darkened disk (a = 1) at 1024², at the ladder's expected counts at the centre (0.053 to 527 per pixel), through the lab's own `frames.picture` and `videos.ladder_frame`; in the centre of each 384-pixel panel, the share of pixels farther than 25 RGB units from every color of the map, and the brightness read back from the nearest color (the expected centre is 1/1.25 = 0.80). No GPU.
- **Result.** Colored, then shrunk: at 10¹⁰, 100% of the pixels off the map (gray: a photon's white averaged with black) and brightness 0.32; at 10¹¹, 98% off the map. Shrunk, then colored: 0% off the map at every N, brightness 0.71 at 10¹⁰ and 0.79–0.80 from 10¹¹ up. At 10⁹ it stays 0.30: with 0.05 photons expected per pixel, one photon is far above white, so a panel can show only white points on black. A full-size picture is identical either way; at SNR 10 (the grid's 341-pixel panels) the orders differ by 7.2 of 255 on average, 55 at most. The ladder's labels overflowed their panels (since 2026-11-30): now the font shrinks to fit (19 pixels, the widest label 348 of 384).
- **Meaning.** `frames.picture` shrinks the counts (a box average) before coloring, and `videos.fitted_font` fits the ladder's labels. Tested before the long runs: this script, a small ladder and a small `make` end to end on the GPU with the runs folder redirected to a scratch folder, and `main.py test` (12 of 12). The raw counts are deleted after the videos, so the pictures were remade by rerunning with the same seed: the ladder (TCD figure 9) and the 1024² star (the videos). The 2048² star (figure 1, 1 h 43 min) did not fit before the hand-in on 2026-12-10, so figure 1 keeps the old scale, measured below.

### 2026-12-10 · Where white sits in figure 1 · [`old_white_2048.py`](../EP4/research/old_white_2048.py)
- **Question.** The TCD's figure 1, the 2048² star of 2026-11-23, was made with the old scale, and rerunning it did not fit before the hand-in. Where is its white, against the exposure scale's 1.25 n(1)?
- **How.** Its stills are lossless PNGs of the `hot` map, whose 256 colors read back exactly. In the centre of the disk (r < 0.2) of frame 0 of each observer, the color gives count/white and the expected profile (1 + aμ)/(1 + a) gives count/n(1); white/n(1) is the ratio of their medians (a spot in the region moves a mean, not a median). No GPU.
- **Result.** Every pixel read back (100%). White at 1.160, 1.160, 1.160 and 1.233 times n(1) (the observers at 90°, 60°, 30° and the polar box).
- **Meaning.** Figure 1 is 8% brighter than the exposure scale would show it (1.25/1.16), the polar box 1%; its caption says so. Remaking it needs the 2048² run again (same seed, 1 h 43 min on the laptop).
