"""Philox-4x32-10 in numpy, checked against Random123 and the engine, and the probe that reads the engine's own
counter after each chunk: shared by chunk_streams.py and philox_streams.py."""
import os

import numpy as np

import common
from lab import build, key_values, paths

PHOTONS_PER_CHUNK = 1024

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


def check_against_references(seed):
    print("1. Our numpy Philox, before using it")
    for counter, key, expected in RANDOM123_KNOWN_ANSWERS:
        got = tuple(int(word) for word in philox4x32_10(counter, key))
        print(f"   Random123 known answer {counter[0]:08x}…: {'same' if got == expected else 'DIFFERENT'}")
    first = [int(number) for number in stream_numbers(seed, [0], 8)[0]]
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
