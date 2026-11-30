import numpy as np

import common
from philox_numpy import (PHOTONS_PER_CHUNK, SHIFT_32, Correlation, check_against_references, dispersion,
                          neighbour_correlation, probe_binary, probe_chunks, stream_numbers, uniform_double)

SEED = 42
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
        far = stream_numbers(SEED, np.arange(start, start + owned) + TWO_POW_32, NUMBERS_PER_CHUNK)
        correlation.add(uniform_double(near).ravel(), uniform_double(far).ravel())
    print(f"   chunk c vs chunk c + 2^32: correlation {correlation.value():+.6f} ± {correlation.uncertainty():.6f}")
    spots = uniform_double(stream_numbers(SEED, [SPOTS_SUBSEQUENCE], NUMBERS_PER_CHUNK)).ravel()
    first = uniform_double(stream_numbers(SEED, [0], NUMBERS_PER_CHUNK)).ravel()
    print(f"   the spots' stream (subsequence 2^64 − 1) vs chunk 0: correlation "
          f"{np.corrcoef(spots, first)[0, 1]:+.4f} ± {1 / np.sqrt(spots.size):.4f}")


with common.recorded(__file__):
    print("Do the chunks' random streams ever overlap or depend on each other? Both EPs give chunk c the call")
    print("curand_init(seed, c, 0): seed = the key, c = the subsequence (the counter's top 64 bits).\n")
    check_against_references(SEED)
    report_ep4_streams(probe_binary(common.scratch_folder("chunk_streams")))
    report_neighbours()
    report_repeats(stream_numbers(SEED, np.arange(REPEAT_CHUNKS), NUMBERS_PER_CHUNK))
    report_far_streams()
