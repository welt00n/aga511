import os

import numpy as np

import common
from lab import build, key_values, paths

SEED = 42
PHOTONS_PER_CHUNK = 1024
EP3_LARGEST_CHUNK = 4096
EP3_NUMBERS_PER_NEEDLE = 2
NUMBERS_PER_CHUNK = EP3_LARGEST_CHUNK * EP3_NUMBERS_PER_NEEDLE
NEIGHBOUR_CHUNKS = 65536
REPEAT_CHUNKS = 8192
FAR_CHUNKS = 16384
BATCH_CHUNKS = 4096
PAIR_CELLS = 64
DISTANCES = (1, 2, 16, 256, 4096)
TWO_POW_32 = 2 ** 32
SPOTS_SUBSEQUENCE = 2 ** 64 - 1
CHUNK_RANGES = {
    "the first chunks": (0, 100_000),
    "across 2^32 (the carry into the counter's top word)": (TWO_POW_32 - 500, TWO_POW_32 + 500),
    "the last chunks of the 2048² run (N = 1.56·10¹³)": (15_234_375_000 - 1000, 15_234_375_000),
}

RANDOM123_KNOWN_ANSWERS = [
    ((0, 0, 0, 0), (0, 0), (0x6627E8D5, 0xE169C58D, 0xBC57AC4C, 0x9B00DBD8)),
    ((0xFFFFFFFF,) * 4, (0xFFFFFFFF,) * 2, (0x408F276D, 0x41C83B0E, 0xA20BC7C6, 0x6D5451FD)),
    ((0x243F6A88, 0x85A308D3, 0x13198A2E, 0x03707344), (0xA4093822, 0x299F31D0),
     (0xD16CFE09, 0x94FDCCEB, 0x5001E420, 0x24126EA1)),
]
ENGINE_FIRST_NUMBERS_SEED_42_CHUNK_0 = [0x9CEAF053, 0x77F5493B, 0x12BF50AD, 0x5742B3D7,
                                        0xFCDB2127, 0x53BA6CFD, 0x838F5A6E, 0x744E06FB]

ROUND_MULTIPLIERS = (np.uint64(0xD2511F53), np.uint64(0xCD9E8D57))
KEY_WEYL = (np.uint32(0x9E3779B9), np.uint32(0xBB67AE85))
LOW_32 = np.uint64(0xFFFFFFFF)
SHIFT_32 = np.uint64(32)

STREAM_PROBE = r"""
#include <stdio.h>
#include <stdlib.h>

#include "run/options.cuh"
#include "physics/scene.cuh"
#include "physics/observers.cuh"
#include "run/work.cuh"
#include "physics/photon.cuh"
#include "random/rng.cuh"

#define MOST_DRAWS_PER_PHOTON 64

static Scene scene;
static ObserverList observers;

static unsigned long long numbers_drawn(const PhiloxState *rng) {
    unsigned long long blocks = ((unsigned long long) rng->counter.y << 32) | rng->counter.x;
    return blocks * 4 + rng->next_in_block;
}

static unsigned long long subsequence_of(const PhiloxState *rng) {
    return ((unsigned long long) rng->counter.w << 32) | rng->counter.z;
}

int main(int argc, char *argv[]) {
    Options options = load_options(argc, argv);
    if (build_scene(&options.star, &scene) != 0 || locate_observers(&options.star, &observers) != 0) {
        return 1;
    }
    Pass pass = make_pass(0, observers.count, observers.count);
    assign_pass_observers(&scene, &observers, &pass);
    unsigned long long photons_by_draws[MOST_DRAWS_PER_PHOTON] = {0};
    for (long long chunk = options.first_chunk; chunk < options.last_chunk; chunk++) {
        PhiloxState rng;
        philox_init(options.star.seed, (unsigned long long) chunk, 0, &rng);
        unsigned long long recorded = 0, blocked = 0, missed = 0;
        for (long long photon = 0; photon < options.chunk_size; photon++) {
            unsigned long long before = numbers_drawn(&rng);
            long long pixel = trace_photon(&scene, &rng);
            unsigned long long draws = numbers_drawn(&rng) - before;
            photons_by_draws[draws < MOST_DRAWS_PER_PHOTON ? draws : MOST_DRAWS_PER_PHOTON - 1]++;
            if (pixel == PHOTON_BLOCKED_BY_SPOT) {
                blocked++;
            } else if (pixel == PHOTON_MISSES_OBSERVERS) {
                missed++;
            } else {
                recorded++;
            }
        }
        printf("CHUNK=%lld SUBSEQUENCE_AFTER=%llu NUMBERS=%llu RECORDED=%llu BLOCKED=%llu MISSED=%llu\n",
               chunk, subsequence_of(&rng), numbers_drawn(&rng), recorded, blocked, missed);
    }
    for (int draws = 0; draws < MOST_DRAWS_PER_PHOTON; draws++) {
        if (photons_by_draws[draws] > 0) {
            printf("PHOTONS_DRAWING=%d COUNT=%llu\n", draws, photons_by_draws[draws]);
        }
    }
    return 0;
}
"""


def philox4x32_10(counter, key):
    x, y, z, w = (np.asarray(word, dtype=np.uint32) for word in counter)
    key_x, key_y = (np.asarray(word, dtype=np.uint32) for word in key)
    for _ in range(10):
        product_0 = ROUND_MULTIPLIERS[0] * x.astype(np.uint64)
        product_1 = ROUND_MULTIPLIERS[1] * z.astype(np.uint64)
        x, y, z, w = (((product_1 >> SHIFT_32).astype(np.uint32) ^ y ^ key_x),
                      (product_1 & LOW_32).astype(np.uint32),
                      ((product_0 >> SHIFT_32).astype(np.uint32) ^ w ^ key_y),
                      (product_0 & LOW_32).astype(np.uint32))
        key_x = key_x + KEY_WEYL[0]
        key_y = key_y + KEY_WEYL[1]
    return x, y, z, w


def stream_blocks(seed, chunks, blocks_per_chunk):
    chunks = np.asarray(chunks, dtype=np.uint64)
    block = np.tile(np.arange(blocks_per_chunk, dtype=np.uint64), len(chunks))
    chunk = np.repeat(chunks, blocks_per_chunk)
    counter = ((block & LOW_32).astype(np.uint32), (block >> SHIFT_32).astype(np.uint32),
               (chunk & LOW_32).astype(np.uint32), (chunk >> SHIFT_32).astype(np.uint32))
    key = (np.full(len(block), seed & 0xFFFFFFFF, np.uint32), np.full(len(block), seed >> 32, np.uint32))
    return np.stack(philox4x32_10(counter, key), axis=1).reshape(len(chunks), blocks_per_chunk, 4)


def stream_numbers(seed, chunks, numbers_per_chunk):
    blocks = stream_blocks(seed, chunks, numbers_per_chunk // 4)
    return blocks.reshape(len(chunks), numbers_per_chunk)


def uniform_double(numbers):
    return numbers.astype(np.float64) * 2.0 ** -32 + 2.0 ** -32


def check_against_references():
    print("1. Our numpy Philox, before using it")
    for counter, key, expected in RANDOM123_KNOWN_ANSWERS:
        got = tuple(int(word) for word in philox4x32_10(counter, key))
        print(f"   Random123 known answer {counter[0]:08x}…: {'same' if got == expected else 'DIFFERENT'}")
    first = [int(number) for number in stream_numbers(SEED, [0], 8)[0]]
    same = first == ENGINE_FIRST_NUMBERS_SEED_42_CHUNK_0
    print(f"   seed 42, chunk 0, the first 8 numbers = the engine's --test-rng line (= cuRAND's): "
          f"{'same' if same else 'DIFFERENT'}")
    if not same:
        raise SystemExit("the numpy Philox does not match the engine; nothing below would mean anything")


def probe_binary(folder):
    source = os.path.join(paths.ENGINE_FOLDER, "stream_probe_research.cu")
    binary = os.path.join(folder, "stream_probe")
    with open(source, "w") as file:
        file.write(STREAM_PROBE)
    try:
        common.run([build.NVCC, *build.FLAGS, "stream_probe_research.cu", "run/options.cu", "run/work.cu",
                    "run/image.cu",
                    "physics/scene.cu", "physics/observers.cu", "-o", binary], cwd=paths.ENGINE_FOLDER)
    finally:
        os.remove(source)
    return binary


def probe_chunks(binary, first, last):
    output = common.run([binary, "--photons", str(last * PHOTONS_PER_CHUNK), "--size", "1024", "--frames", "300",
                         "--first-chunk", str(first), "--last-chunk", str(last)])
    chunks, draws = [], {}
    for line in output.splitlines():
        values = key_values.parse_key_values(line)
        if "CHUNK" in values:
            chunks.append(values)
        elif "PHOTONS_DRAWING" in values:
            draws[values["PHOTONS_DRAWING"]] = values["COUNT"]
    return chunks, draws


def dispersion(counts, trials):
    mean = counts.mean()
    expected_variance = mean * (1 - mean / trials)
    return counts.var(ddof=1) / expected_variance, np.sqrt(2 / (len(counts) - 1))


def neighbour_correlation(series):
    return np.corrcoef(series[:-1], series[1:])[0, 1], 1 / np.sqrt(len(series) - 1)


def report_ep4_streams(binary):
    print("\n2. EP4: each chunk stays inside its own stream (the real engine's photons, measured)")
    print("   The counter is 128 bits: the chunk is the top 64, the numbers inside the chunk count up in the low 64.")
    every_draw = {}
    for label, (first, last) in CHUNK_RANGES.items():
        chunks, draws = probe_chunks(binary, first, last)
        for count, photons in draws.items():
            every_draw[count] = every_draw.get(count, 0) + photons
        stayed = all(chunk["SUBSEQUENCE_AFTER"] == chunk["CHUNK"] for chunk in chunks)
        most = max(chunk["NUMBERS"] for chunk in chunks)
        print(f"   {label}: chunks {first:,}…{last - 1:,} ({len(chunks):,} chunks)")
        print(f"      after its 1024 photons, every chunk's counter still points at its own subsequence: "
              f"{'yes' if stayed else 'NO'}")
        print(f"      the most numbers any chunk drew: {most:,} (its subsequence holds 2^66 ≈ 7.4·10¹⁹)")
        if label == "the first chunks":
            recorded = np.array([chunk["RECORDED"] for chunk in chunks], dtype=float)
            blocked = np.array([chunk["BLOCKED"] for chunk in chunks], dtype=float)
            for name, series in (("recorded", recorded), ("blocked by spots", blocked)):
                index, index_error = dispersion(series, PHOTONS_PER_CHUNK)
                correlation, correlation_error = neighbour_correlation(series)
                print(f"      photons {name} per chunk: mean {series.mean():.2f}, dispersion "
                      f"{index:.4f} ± {index_error:.4f} (independent photons: 1), correlation of neighbouring "
                      f"chunks {correlation:+.4f} ± {correlation_error:.4f} (independent: 0)")
    total = sum(every_draw.values())
    shares = ", ".join(f"{count} numbers: {photons / total:.4f}" for count, photons in sorted(every_draw.items()))
    print(f"   numbers per photon, over {total:,} photons: {shares}")


class Correlation:
    def __init__(self):
        self.sums = np.zeros(6)

    def add(self, first, second):
        self.sums += [first.size, first.sum(), second.sum(), (first * second).sum(),
                      (first * first).sum(), (second * second).sum()]

    def value(self):
        count, a, b, ab, aa, bb = self.sums
        covariance = ab / count - (a / count) * (b / count)
        return covariance / np.sqrt((aa / count - (a / count) ** 2) * (bb / count - (b / count) ** 2))

    def uncertainty(self):
        return 1 / np.sqrt(self.sums[0])


def chunk_batches(first_chunk, chunks, overlap):
    for start in range(first_chunk, first_chunk + chunks, BATCH_CHUNKS):
        stop = min(start + BATCH_CHUNKS, first_chunk + chunks)
        numbers = stream_numbers(SEED, np.arange(start, min(stop + overlap, first_chunk + chunks)),
                                 NUMBERS_PER_CHUNK)
        yield start, stop - start, numbers


def needle_crossings(numbers):
    uniforms = uniform_double(numbers).reshape(len(numbers), -1, EP3_NUMBERS_PER_NEEDLE)
    centre, angle = uniforms[..., 0] * 0.5, uniforms[..., 1] * (np.pi / 2)
    return (centre <= 0.5 * np.sin(angle)).sum(axis=1).astype(float)


def report_neighbours():
    print(f"\n3. Neighbouring chunks: {NEIGHBOUR_CHUNKS:,} chunks × {NUMBERS_PER_CHUNK:,} numbers "
          f"({NEIGHBOUR_CHUNKS * NUMBERS_PER_CHUNK:.2e} numbers), the size of EP3's largest chunk (4096 needles)")
    correlations = {distance: Correlation() for distance in DISTANCES}
    pair_counts = np.zeros(PAIR_CELLS ** 2)
    crossings = []
    for _, owned, numbers in chunk_batches(0, NEIGHBOUR_CHUNKS, max(DISTANCES)):
        uniforms = uniform_double(numbers)
        crossings.append(needle_crossings(numbers[:owned]))
        for distance, correlation in correlations.items():
            pairs = min(owned, len(uniforms) - distance)
            correlation.add(uniforms[:pairs].ravel(), uniforms[distance:distance + pairs].ravel())
        pairs = min(owned, len(uniforms) - 1)
        cells = (np.minimum((uniforms[:pairs] * PAIR_CELLS).astype(int), PAIR_CELLS - 1) * PAIR_CELLS
                 + np.minimum((uniforms[1:pairs + 1] * PAIR_CELLS).astype(int), PAIR_CELLS - 1)).ravel()
        pair_counts += np.bincount(cells, minlength=PAIR_CELLS ** 2)
    for distance, correlation in correlations.items():
        print(f"   number i of chunk c vs number i of chunk c+{distance}: correlation {correlation.value():+.6f} "
              f"± {correlation.uncertainty():.6f}")
    expected = pair_counts.sum() / PAIR_CELLS ** 2
    chi2_per_dof = ((pair_counts - expected) ** 2 / expected).sum() / (PAIR_CELLS ** 2 - 1)
    print(f"   the pairs (number i of chunk c, number i of chunk c+1) on a {PAIR_CELLS}×{PAIR_CELLS} grid: "
          f"χ²/dof = {chi2_per_dof:.4f} ± {np.sqrt(2 / (PAIR_CELLS ** 2 - 1)):.4f} (uniform: 1)")
    crossings = np.concatenate(crossings)
    expected_mean = EP3_LARGEST_CHUNK * 2 / np.pi
    index, index_error = dispersion(crossings, EP3_LARGEST_CHUNK)
    correlation, correlation_error = neighbour_correlation(crossings)
    print(f"   EP3's needles, crossings per chunk of 4096: mean {crossings.mean():.2f} (2·4096/π = "
          f"{expected_mean:.2f}, {(crossings.mean() - expected_mean) / np.sqrt(crossings.var(ddof=1) / len(crossings)):+.1f}σ), "
          f"dispersion {index:.4f} ± {index_error:.4f} (independent needles: 1), correlation of neighbouring chunks "
          f"{correlation:+.4f} ± {correlation_error:.4f} (independent: 0)")


def report_repeats(numbers):
    print(f"\n4. Repeats, in the first {numbers.shape[0]:,} chunks ({numbers.size:,} numbers)")
    blocks = numbers.reshape(-1, 4).astype(np.uint64)
    pairs = np.stack([(blocks[:, 0] << SHIFT_32) | blocks[:, 1], (blocks[:, 2] << SHIFT_32) | blocks[:, 3]], axis=1)
    distinct_blocks = len(np.unique(pairs, axis=0))
    print(f"   128-bit blocks: {len(pairs):,}, distinct {distinct_blocks:,} "
          f"({'none repeats' if distinct_blocks == len(pairs) else 'SOME REPEAT'})")
    flat = numbers.ravel()
    repeated = flat.size - len(np.unique(flat))
    ideal = flat.size - TWO_POW_32 * -np.expm1(-flat.size / TWO_POW_32)
    print(f"   32-bit numbers: {flat.size:,}, of which {repeated:,} repeat an earlier value; a perfect source "
          f"of 32-bit numbers repeats {ideal:,.0f} ± {np.sqrt(ideal):,.0f} (there are only 2^32 values)")


def report_far_streams():
    print(f"\n5. Far-apart streams: chunk c against chunk c + 2^32 ({FAR_CHUNKS:,} pairs of chunks), "
          f"and the spots' stream against chunk 0")
    correlation = Correlation()
    for start, owned, near in chunk_batches(0, FAR_CHUNKS, 0):
        far =stream_numbers(SEED, np.arange(start, start + owned) + TWO_POW_32, NUMBERS_PER_CHUNK)
        correlation.add(uniform_double(near).ravel(), uniform_double(far).ravel())
    print(f"   chunk c vs chunk c + 2^32: correlation {correlation.value():+.6f} ± {correlation.uncertainty():.6f}")
    spots = uniform_double(stream_numbers(SEED, [SPOTS_SUBSEQUENCE], NUMBERS_PER_CHUNK)).ravel()
    first = uniform_double(stream_numbers(SEED, [0], NUMBERS_PER_CHUNK)).ravel()
    print(f"   the spots' stream (subsequence 2^64 − 1) vs chunk 0: correlation "
          f"{np.corrcoef(spots, first)[0, 1]:+.4f} ± {1 / np.sqrt(spots.size):.4f}")


with common.recorded(__file__):
    print("Do the chunks' random streams ever overlap or depend on each other? Both EPs give chunk c the call")
    print("curand_init(seed, c, 0): seed = the key, c = the subsequence (the counter's top 64 bits).\n")
    check_against_references()
    report_ep4_streams(probe_binary(common.scratch_folder("chunk_streams")))
    report_neighbours()
    report_repeats(stream_numbers(SEED, np.arange(REPEAT_CHUNKS), NUMBERS_PER_CHUNK))
    report_far_streams()
