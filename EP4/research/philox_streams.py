"""The Philox analysis of the TCD (§3.5): a figure of the chunks' independence, and a battery on the numbers in the
order a warp consumes them. The figure's labels are in Portuguese, for the TCD and the slides."""
import math
import os

import numpy as np

import common
import philox_numpy as philox
from lab import figure_style

plt = figure_style.plt
SEED = 42
NUMBERS_PER_CHUNK = 5 * philox.PHOTONS_PER_CHUNK
CHUNKS = 65_536
BATCH_CHUNKS = 2048
DISTANCES = sorted({round(2 ** (k / 2)) for k in range(25)})
WARP = 32
PROBED_CHUNKS = 100_000
EQUIDISTRIBUTION_CELLS = 1024
PAIR_CELLS = 64
TRIPLE_CELLS = 16
MAXIMUM_OF = 8
MAXIMUM_CELLS = 100
LAGS = (1, 2, 31, 32, 33, 1024)
FOLDER = os.path.join(common.RESULTS_FOLDER, "philox_streams")


def chi_square_p(statistic, dof):
    z = ((statistic / dof) ** (1 / 3) - (1 - 2 / (9 * dof))) / math.sqrt(2 / (9 * dof))
    return 0.5 * math.erfc(z / math.sqrt(2))


def two_sided_p(z):
    return math.erfc(abs(z) / math.sqrt(2))


def cells_of(uniforms, cells):
    return np.minimum((uniforms * cells).astype(np.int64), cells - 1)


class Battery:
    def __init__(self):
        self.equidistribution = np.zeros(EQUIDISTRIBUTION_CELLS)
        self.pairs = np.zeros(PAIR_CELLS ** 2)
        self.triples = np.zeros(TRIPLE_CELLS ** 3)
        self.maxima = np.zeros(MAXIMUM_CELLS)
        self.lags = {lag: philox.Correlation() for lag in LAGS}
        self.numbers = 0

    def add(self, sequence):
        self.numbers += sequence.size
        self.equidistribution += np.bincount(cells_of(sequence, EQUIDISTRIBUTION_CELLS),
                                             minlength=EQUIDISTRIBUTION_CELLS)
        pairs = cells_of(sequence[: sequence.size // 2 * 2].reshape(-1, 2), PAIR_CELLS)
        self.pairs += np.bincount(pairs[:, 0] * PAIR_CELLS + pairs[:, 1], minlength=PAIR_CELLS ** 2)
        triples = cells_of(sequence[: sequence.size // 3 * 3].reshape(-1, 3), TRIPLE_CELLS)
        self.triples += np.bincount((triples[:, 0] * TRIPLE_CELLS + triples[:, 1]) * TRIPLE_CELLS + triples[:, 2],
                                    minlength=TRIPLE_CELLS ** 3)
        maxima = sequence[: sequence.size // MAXIMUM_OF * MAXIMUM_OF].reshape(-1, MAXIMUM_OF).max(axis=1)
        self.maxima += np.bincount(cells_of(maxima ** MAXIMUM_OF, MAXIMUM_CELLS), minlength=MAXIMUM_CELLS)
        for lag, correlation in self.lags.items():
            correlation.add(sequence[:-lag], sequence[lag:])

    def report(self):
        print(f"\n3. A battery on the numbers in a warp's order: 32 consecutive chunks interleaved (number 0 of chunks")
        print(f"   c…c+31, then number 1 of each, …), as a warp's threads draw them side by side; {self.numbers:.3e} "
              f"numbers")
        for name, counts in (("equidistribution, 1024 cells", self.equidistribution),
                             ("non-overlapping pairs, 64×64 cells", self.pairs),
                             ("non-overlapping triples, 16×16×16 cells", self.triples),
                             (f"maximum of {MAXIMUM_OF} (its {MAXIMUM_OF}th power is uniform), 100 cells", self.maxima)):
            expected = counts.sum() / counts.size
            statistic = ((counts - expected) ** 2 / expected).sum()
            dof = counts.size - 1
            print(f"   {name}: χ²/dof = {statistic / dof:.4f} ± {math.sqrt(2 / dof):.4f}, "
                  f"p = {chi_square_p(statistic, dof):.3f}")
        for lag, correlation in self.lags.items():
            z = correlation.value() / correlation.uncertainty()
            print(f"   correlation at lag {lag}: {correlation.value():+.2e} ± {correlation.uncertainty():.2e} "
                  f"({z:+.2f}σ, p = {two_sided_p(z):.3f})")


def warp_order(uniforms):
    groups = uniforms.reshape(-1, WARP, uniforms.shape[1])
    return groups.transpose(0, 2, 1).ravel()


def measure_streams():
    correlations = {distance: philox.Correlation() for distance in DISTANCES}
    battery = Battery()
    overlap = max(DISTANCES)
    for start in range(0, CHUNKS, BATCH_CHUNKS):
        stop = min(start + BATCH_CHUNKS + overlap, CHUNKS)
        uniforms = philox.uniform_double(philox.stream_numbers(SEED, np.arange(start, stop), NUMBERS_PER_CHUNK))
        owned = min(BATCH_CHUNKS, CHUNKS - start)
        for distance, correlation in correlations.items():
            pairs = min(owned, len(uniforms) - distance)
            if pairs > 0:
                correlation.add(uniforms[:pairs].ravel(), uniforms[distance:distance + pairs].ravel())
        battery.add(warp_order(uniforms[:owned]))
    return correlations, battery


def report_correlations(correlations):
    print(f"2. Chunk c against chunk c + d, number i against number i: {CHUNKS:,} chunks × {NUMBERS_PER_CHUNK:,} "
          f"numbers (1024 photons × 5), {len(DISTANCES)} distances from 1 to {max(DISTANCES)}")
    zs = []
    for distance, correlation in correlations.items():
        z = correlation.value() / correlation.uncertainty()
        zs.append(z)
        print(f"   d = {distance:4}: correlation {correlation.value():+.2e} ± {correlation.uncertainty():.2e} ({z:+.2f}σ)")
    zs = np.array(zs)
    inside = int((abs(zs) <= 2).sum())
    print(f"   inside ±2σ: {inside} of {len(zs)} (independent streams: about 95%); "
          f"Σz²/{len(zs)} = {(zs ** 2).mean():.2f} (independent: 1 ± {math.sqrt(2 / len(zs)):.2f})")
    return [{"distance": d, "correlation": c.value(), "sigma": c.uncertainty()} for d, c in correlations.items()]


def binomial_probabilities(trials, probability, values):
    log_choose = (math.lgamma(trials + 1) - np.array([math.lgamma(v + 1) + math.lgamma(trials - v + 1)
                                                      for v in values]))
    return np.exp(log_choose + values * math.log(probability) + (trials - values) * math.log(1 - probability))


def measure_photons_per_chunk():
    binary = philox.probe_binary(common.scratch_folder("philox_streams"))
    chunks, _ = philox.probe_chunks(binary, 0, PROBED_CHUNKS)
    recorded = np.array([chunk["RECORDED"] for chunk in chunks])
    values = np.arange(recorded.min(), recorded.max() + 1)
    observed = np.array([(recorded == value).sum() for value in values], dtype=float)
    expected = len(recorded) * binomial_probabilities(philox.PHOTONS_PER_CHUNK, recorded.mean() / philox.PHOTONS_PER_CHUNK,
                                                      values)
    enough = expected >= 5
    statistic = ((observed[enough] - expected[enough]) ** 2 / expected[enough]).sum()
    dof = int(enough.sum()) - 2
    index, index_error = philox.dispersion(recorded.astype(float), philox.PHOTONS_PER_CHUNK)
    print(f"\n4. Photons recorded per chunk, the engine's own photons ({PROBED_CHUNKS:,} chunks of 1024): "
          f"mean {recorded.mean():.2f}")
    print(f"   against the binomial of independent photons (cells with ≥ 5 expected): χ²/dof = {statistic / dof:.3f} "
          f"± {math.sqrt(2 / dof):.3f}, p = {chi_square_p(statistic, dof):.3f}; dispersion {index:.4f} ± {index_error:.4f}")
    return {"values": values.tolist(), "observed": observed.tolist(), "expected": expected.tolist()}


def draw_figure(correlations, photons):
    fig, (left, right) = plt.subplots(1, 2, figsize=(11, 4))
    distances = np.array([row["distance"] for row in correlations])
    values = np.array([row["correlation"] for row in correlations]) * 1e5
    sigmas = np.array([row["sigma"] for row in correlations]) * 1e5
    left.fill_between(distances, -2 * sigmas, 2 * sigmas, color=figure_style.GRID, label="±2σ do acaso")
    left.axhline(0, color=figure_style.IDEAL, linewidth=1)
    left.plot(distances, values, "o", color=figure_style.PHOTON_PHASE, markersize=5, label="medido")
    left.set_xscale("log", base=2)
    figure_style.styled_axes(left, "Pedaço c contra pedaço c + d, número a número", "distância entre os pedaços, d",
                             "correlação (×10⁻⁵)")
    left.legend(frameon=False, fontsize=8, labelcolor=figure_style.TEXT, loc="upper left")
    right.bar(photons["values"], photons["observed"], width=0.85, color=figure_style.PHOTON_PHASE,
              label="medido (100 000 pedaços)")
    right.plot(photons["values"], photons["expected"], color=figure_style.WHOLE_RUN, linewidth=2,
               label="binomial: fótons independentes")
    figure_style.styled_axes(right, "Fótons registrados por pedaço de 1024", "fótons registrados no pedaço",
                             "pedaços")
    right.legend(frameon=False, fontsize=8, labelcolor=figure_style.TEXT, loc="upper right")
    os.makedirs(FOLDER, exist_ok=True)
    figure_style.save_figure(fig, FOLDER, "philox_streams", {"correlations": correlations, "photons": photons})
    print(f"\nfigure: research/results/philox_streams/philox_streams.png")


with common.recorded(__file__):
    print("Are the chunks' streams independent, and do the numbers look random in the order the GPU uses them?")
    print("Philox in numpy (checked first), chunk c = curand_init(42, c, 0); the engine's probe for the photons.\n")
    philox.check_against_references(SEED)
    correlations, battery = measure_streams()
    correlation_rows = report_correlations(correlations)
    battery.report()
    draw_figure(correlation_rows, measure_photons_per_chunk())
