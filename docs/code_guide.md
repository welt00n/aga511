# Reading the code: a guide for presenting EP3 and EP4

**What this is.** A path through the code as it runs today, for presenting it on 2026-12-01 and answering questions. It follows one run from the command line to one pixel, with exact lines, and says which slide each stop supports. [walkthrough.md](walkthrough.md) is the long version, in the order the code was *built*; some of its later pieces name scripts that `main.py` has since replaced (`sweeps.py`, `showcase.py`, `kernel_experiments.py`).

**How to read it.** About an hour, with each file open beside it. Part 1 (EP3, ~15 min) teaches the skeleton in one file. Part 2 (EP4, ~30 min) is the same skeleton with a star inside. Part 3 (~10 min) is the Python that runs and measures it. Part 4 is the list of things to be able to say without looking.

Line numbers are for the code as of 2026-11-25 (engine code `72b86b63cbf7`).

---

## The map

```
 you type                Python (EP4/lab/)                    the engine (C++/CUDA)                      on the GPU
 ─────────              ──────────────────                   ──────────────────────                     ──────────
 main.py test      ──►  engine.py: build with nvcc     ──►   build/star_gpu64 (or gpu32, cpu64…)   ──►  trace_photons  (the kernel)
 main.py make           engine.py: the command line          main.cu: options → scene → passes            └─ trace_chunk
 main.py measure        points.py: run, time, keep JSON      processor.cuh: cpu.cu or gpu.cu                 └─ trace_photon (photon.cuh)
 main.py compare        parts.py: analyse → parts/*.json     report.cu: KEY=VALUE lines on stdout                └─ atomicAdd(pixel)
```

Four ideas hold everything together, in both EPs:

1. **A chunk is a random stream.** The work is cut into fixed chunks, and chunk *c* always draws its numbers from Philox subsequence *c*. Whoever traces a chunk, whenever, gets the same numbers.
2. **Persistent threads take chunks from a queue.** One grid fills the GPU once. Each thread loops: take the next chunk with `atomicAdd`, trace it, repeat until none are left.
3. **Count in registers, add once.** Each thread counts in its own variables and adds them to global memory with a few atomics at the end. Pixels are the exception: one `atomicAdd` per recorded photon, on 1.26·10⁹ different counters.
4. **The SM mask.** Every block reads its SM's number (`%smid`); blocks on SMs not chosen return at once. The same launch then measures 1, 2, … 36 SMs.

---

## Part 1. EP3: the skeleton in one file ([EP3/buffon.cu](../EP3/buffon.cu))

### Stop 1. One needle · lines 277–304 · slides 6, 12
```cpp
__device__ bool gpu_needle_crosses_fp64(Rng *rng) {
    double x = curand_uniform_double(rng) * (D/2.0);        // centre's distance to the nearest line
    double theta = curand_uniform_double(rng) * (PI/2.0);   // angle
    return x <= (L/2.0) * sin(theta);
}
```
Two draws, one comparison. The FP32 version (283–287) is the same with `float`, `curand_uniform` and `sinf`; FP16 (289–294) uses `__half`, `__hmul` and `hsin`. That comparison, done in 24 bits, is where FP32's bias of −1.98·10⁻⁷ comes from (`research/buffon_precision_floor.py` copies these three functions exactly).

### Stop 2. A chunk is a stream · lines 323–336 · slide 10
```cpp
curand_init(seed, chunk, 0, &rng);      // subsequence = chunk number
for (long long i = first; i < last; i++)
    if (gpu_needle_crosses(precision, &rng)) crossings++;
```
`curand_init(seed, subsequence, offset, &state)`: the chunk number is the subsequence. This is the line behind slide 21 (the chunks never share numbers). EP3's chunk size depends on N (`choose_chunk_size`, 417–426): N / (4 × all threads), kept between 64 and 4096 needles.

### Stop 3. The queue · lines 338–352 · slide 8
```cpp
long long chunk = atomicAdd(next_chunk, 1ULL);          // take_next_chunk
while (chunk < chunks) {
    crossings += count_crossings_in_chunk(chunk, ...);
    chunk = atomicAdd(next_chunk, 1ULL);
}
```
A single global counter is the whole queue. A thread that finishes early simply takes more chunks, so the work balances itself, even when only some SMs run.

### Stop 4. The kernel · lines 354–369 · slides 9, 11
```cpp
long long started_at = clock64();
unsigned int sm = sm_id();                              // %smid, line 309
if (!is_allowed(sm, counters.sm_allowed)) return;      // the SM mask
atomicAdd(counters.crossings, take_chunks_until_none_left(...));   // one atomic per thread
...
atomicMax(counters.cycles, clock64() - started_at);     // cycles: speed without the clock
```
Each thread's crossings live in a register until this one `atomicAdd`. The cycle count is how the speedups are measured without the clock changing under them.

### Stop 5. The launch and the host · lines 401–437, 503–574 · slide 11
- `choose_launch` (401–411): the **occupancy API** picks the block size (`cudaOccupancyMaxPotentialBlockSize`) and how many blocks fit on an SM. Blocks = blocks per SM × SMs: the grid fills the GPU exactly once.
- `run_kernel` (428–437): a **cooperative launch** when the GPU supports it: all blocks are resident at once, or the launch fails.
- `allow_first_sms` (529–539): a tiny kernel, `mark_sm_ids` (371–376), records which SM ids answer; the first *m* are allowed.
- `run_on_gpu` (551–574): the whole run on the host side: launch, read the counters back, time it.

**That is the skeleton.** EP4 keeps every piece and changes what happens inside a chunk.

---

## Part 2. EP4: the same skeleton, with a star ([EP4/engine/](../EP4/engine))

### Stop 6. One run, on the host · [main.cu](../EP4/engine/main.cu) 96–139 and 59–80 · slides 34, 35
`main` reads the options, builds the **Scene** (the star prepared once), finds the observers, decides how many observers fit per pass in the GPU's memory (`fit_observers_per_pass`), opens the processor, and runs the passes. `run_pass` (59–80) is where the phases of slides 34–35 are timed:

| phase | the code | on 36 SMs (FP64, 4·10⁹ photons) |
|---|---|---|
| zero the image | `zero_pass_image` (64) | ~0 s |
| photons | `trace_pass` (69): the kernel | 6.0 s |
| copy back | `observer_on_host` (49), one observer at a time | 0.4 s |
| save | `save_observer_files` (52) | 4.3 s |

The save does not shrink with SMs: that is the serial part, and Amdahl's ceiling.

### Stop 7. One interface, two processors · [processor.cuh](../EP4/engine/processor.cuh) · slide 19
`main.cu` never knows whether it runs on the CPU or the GPU: it calls `open_processor`, `load_pass`, `trace_pass`, `observer_on_host`, `close_processor`. Two files implement them: [cpu/cpu.cu](../EP4/engine/cpu/cpu.cu) (the sequential reference) and [gpu/gpu.cu](../EP4/engine/gpu/gpu.cu). The build picks one (`lab/engine.py`, `PROCESSOR_SOURCES`, line 29).

Compare the two chunk loops. The CPU, `cpu.cu` 94–128:
```cpp
philox_init(seed, chunk, 0, &rng);                  // our Philox
for (photon = first; photon < end; photon++) {
    long long pixel = trace_photon(scene, &rng);
    ... count_photon(image, pixel);
}
// trace_pass: for chunk = first_chunk … last_chunk, in order
```
The GPU, `gpu.cu` 84–96:
```cpp
curand_init(work.seed, chunk, 0, &rng);              // cuRAND's Philox: the same numbers
for (photon = first_photon; photon < end_photon; photon++) {
    long long pixel = trace_photon(&gpu_scene, &rng, &done->laps);
    tally_photon(pixel, image, &done->tallies);      // atomicAdd on the pixel
}
```
Same `trace_photon`, same numbers, chunks taken in a different order. That is why the GPU image equals the CPU image bit for bit in FP64.

### Stop 8. The kernel · [gpu.cu](../EP4/engine/gpu/gpu.cu) 63–129 · slide 19
Read it bottom-up, it is EP3's kernel line for line:
- `trace_photons` (117–129): `clock64`, `sm_id`, `is_allowed`, then the queue; at the end, the tallies (4 atomics per thread) and the work per SM (`add_sm_work`).
- `take_chunks_until_none_left` (98–108): EP3's stop 3. The queue starts at `first_chunk`, so a run can be cut into ranges (`--first-chunk`, `--last-chunk`): the "two halves = the whole run" test.
- `trace_chunk` (84–96): one chunk = one stream.
- `tally_photon` (71–82): a photon is blocked by a spot, misses this pass's observers, or lands on a pixel.

### Stop 9. One photon · [physics/photon.cuh](../EP4/engine/physics/photon.cuh) 120–140 · slide 18
```cpp
SurfacePoint point = sample_surface_point(rng);              // where on the star   (draws at lines 32, 33)
Vec3 direction = sample_emission_direction(scene, point, rng); // which way, limb darkening (46, 47, 54)
bool escaped = escapes_spots(scene, point.position, rng);    // umbra: never; penumbra: with a probability (75)
ObserverBin bin = observer_bin(scene, direction);            // which observer (μ bin) and which frame (φ bin)
int slot = scene->slot_of_imu[bin.imu];                      // is that observer in this pass?
return pixel_index(scene, point.position, direction, bin, slot);  // projected onto the observer's image
```
Five draws per photon, six when it lands in a penumbra: 0.56% of them. A chunk of 1024 photons uses at most 5 138 numbers (measured), of the 2⁶⁶ its subsequence holds.

The function is **pure**: it reads the scene and the generator and returns a pixel number (or −1, −2). It writes nothing. That is what lets the CPU and the GPU share it, and what makes the GPU version a loop around it.

It is a template on `Rng` (and `Laps`, the optional section timers): the same source compiles with our Philox on the CPU and cuRAND's on the GPU. `HD` (from `real.cuh`) is `__host__ __device__`.

### Stop 10. The random numbers · [random/rng.cuh](../EP4/engine/random/rng.cuh), [random/gpu_rng.cuh](../EP4/engine/random/gpu_rng.cuh) · slides 20, 21, 24
- `gpu_rng.cuh` (18 lines): on the GPU, cuRAND's `curandStatePhilox4_32_10_t`, and `uniform()` is `curand_uniform` (FP32) or `curand_uniform_double` (FP64).
- `rng.cuh`: our Philox-4×32-10 for the CPU, written from the algorithm. `philox_round` and `philox4x32_10` (lines 30–45) are the whole generator: 10 rounds of multiply and XOR that turn a 128-bit counter (x, y, z, w) and a 64-bit key into 128 random bits. **The code behind slide 21** is three short functions:
  ```cpp
  philox_init(seed, subsequence, offset)    // 92–102: key = the seed; counter = 0; then…
  philox_skip_subsequences(state, chunk)    // 71–79: the chunk goes into z, w: the counter's upper 64 bits
  philox_next_block(state)                  // 64–69: each block of 4 numbers adds 1 to x (carrying into y, then z)
  ```
  A chunk's draws only move x and y. To carry into z, into the next chunk's counters, a chunk would need 2⁶⁴ blocks (2⁶⁶ numbers); it uses about 1 300. `philox_next` (104–) hands out the block's 4 numbers one at a time.
- The spots are placed with the subsequence 2⁶⁴ − 1 ([scene.cu:50](../EP4/engine/physics/scene.cu#L50)), so they never share a stream with a chunk.
- Tested: three answers published by Random123, bit for bit; cuRAND = ours on chunks 0, 1, 1 000 003 and 2³² + 5 (`main.py test`). Measured: no chunk leaves its subsequence (`research/chunk_streams.py`).

### Stop 11. The precision switch · [physics/real.cuh](../EP4/engine/physics/real.cuh) · slides 12, 31
One `typedef`: `real` is `double`, or `float` when compiled with `-DSTAR_FP32`. Every function has a `real_` version (`real_sin`, `real_sqrt`, …) that picks `sinf` or `sin`. So FP32 and FP64 are two builds of the same source (`star_gpu32`, `star_gpu64`), never a run-time `if`.

### Stop 12. Where things live in memory · slides 22, 23
| what | where | the code |
|---|---|---|
| the star (spots, limb, bins: 18 KB) | **constant** memory, read by every thread | `__constant__ Scene gpu_scene`, gpu.cu 52–58; copied with `cudaMemcpyToSymbol` (226) |
| one photon | registers (80 in FP64 on the laptop) | photon.cuh |
| the image (5 GB at 1024²) | **global** memory, `atomicAdd` per photon | gpu_image.cuh (`count_photon_atomic`), gpu_image.cu |
| the queue and the tallies | global, a few counters | `GpuCounters`, gpu.cu 20–26 |
| one observer on its way to disk | pinned host memory | `cudaMallocHost`, gpu.cu 213 |

`-DSTAR_SCENE_IN_GLOBAL` (the `scene_in_global` variant) moves the star to global memory: 0.996× the cycles, the same image. The counts are integers, so the atomics give the same total in any order: one more reason the image is bit for bit.

### Stop 13. The launch, and the registers · gpu.cu 134–145, 185–197 · slides 28–32
`choose_launch` is EP3's: the occupancy API sizes the blocks from the kernel's registers. `describe_kernel` reads `cudaFuncGetAttributes` (registers, local memory, constant bytes) and prints them, which is where "80 registers, occupancy 0.50" comes from. The register-cap variants are the same source built with `-maxrregcount` (`GPU_VARIANTS`, lab/engine.py 35–).

### Stop 14. The SM mask · [gpu/gpu_sms.cu](../EP4/engine/gpu/gpu_sms.cu) 9–60, [gpu/gpu_sms.cuh](../EP4/engine/gpu/gpu_sms.cuh) · slides 11, 36
EP3's, unchanged: `mark_sm_ids` lists the SM ids that answer, the first `--sms` of them are allowed, `is_allowed` sends the other blocks home. `SmWork` also records each SM's chunks, photons and cycles, so a run says how the queue spread the work.

---

## Part 3. The Python that builds, runs and measures ([EP4/main.py](../EP4/main.py), [EP4/lab/](../EP4/lab))

### Stop 15. Four products · main.py 145–153
`test` (does it work: 12 checks), `make` (pictures and videos), `measure` (the numbers of the class), `compare` (two GPUs side by side). Each one checks the environment, predicts time, memory and disk, and asks before running (`--plan` only predicts; `--yes` doesn't ask).

### Stop 16. From Python to the engine · lab/engine.py
- `nvcc_command` (87–93): one `nvcc` line per binary: `-O2 -std=c++17`, the GPU's architecture, `-DSTAR_FP32` for FP32, the variant's flags, `-Xptxas -v` (the compiler reports registers).
- `engine_command` (190–206): the engine's command line from a star configuration (`-n`, `-s`, `--observers`, `--size`, `--sms`, `--first-chunk`…).
- The engine answers in `KEY=VALUE` lines (`SUMMARY`, `KERNEL`, `SMS`), read by `parse_key_values` (171).

### Stop 17. A measurement · lab/points.py, lab/parts.py
- `points.run_point` (points.py 22–36): one engine run, timed from outside too, with the GPU's clock and power sampled (`GpuMonitor`), saved as `points/<key>.json`. A measurement is a list of such points; `--continue` runs only the missing ones.
- `parts.py`: `PARTS` (line 12) are `validation, speed, kernel, occupancy, scaling, costs`. `measurement_plan` (144) lists the points each part needs (shared points run once); `analyse_*` turn them into `parts/<part>.json` and figures. Every number on the slides is a field of one of those files.

### Stop 18. The validation levels · lab/checks.py, lab/testing.py · slides 24–27
`check_split` (110): two halves of the chunks = the whole run, bit for bit. `check_passes` (131): one pass = four. `compare_gpu` (171): GPU = CPU in FP64. `compare_independent` (70): different photons, the same star (χ² between blocks). `compare_precision` (149): FP32 against FP64.

---

## Part 4. What to be able to say without looking

1. **"A chunk is a random stream."** `curand_init(seed, chunk, 0)`: the chunk number is Philox's subsequence, the upper 64 bits of its 128-bit counter. A chunk uses at most 5 138 numbers of its 2⁶⁶, so streams never meet; with a fixed key Philox is a bijection, so different counters give different numbers. Measured, too.
2. **"Any split of the work gives the same image."** Because of 1, and because the counts are integers. Proved by the tests: halves, passes, GPU = CPU, laptop = A30.
3. **"Persistent threads and a queue."** One grid fills the GPU once; threads take chunks with `atomicAdd` until none are left. Load balance for free, and the SM mask works because idle blocks simply leave.
4. **"The photon is a pure function."** `trace_photon` returns a pixel and writes nothing: the CPU and the GPU run the same source, with two generators that give the same numbers.
5. **"FP32 and FP64 are two builds."** `real` is a `typedef`; `-DSTAR_FP32` switches it.
6. **"The serial part is the image."** Zeroing, copying and saving 5 GB do not shrink with SMs (`run_pass` times each phase), so the whole run scales 19.3× while the photons scale 36.3×.

## Try it yourself (in WSL, `~/aga511`)
```
cd EP4 && python main.py test                    # the 12 checks, ~1 min
python main.py measure --plan                     # what a measurement would run, and how long
engine/build/star_gpu64 --help                    # the engine's own options (after a test or make builds it)
cd ../EP3 && ./buffon -n 1e9 -p 32 -m 4           # EP3 on 4 SMs: PI=…, SMS_USED=4, CYCLES=…
```
Use the conda environment's Python (`~/miniconda3/envs/aga511/bin/python`), as the night and A30 scripts do.

## Going deeper
- [walkthrough.md](walkthrough.md): pieces 3 (Philox), 4 (chunks), 6 (the photon), 16–20 (the GPU engine) are the ones worth reading in full.
- [cpp_for_python.md](cpp_for_python.md): structs, pointers, `typedef`, templates, the preprocessor, for a Python programmer.
- [precision.md](precision.md): where FP32 moves photons, and why.
- [research.md](research.md): every question we answered by measuring.
