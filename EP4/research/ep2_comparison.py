"""EP4 against EP2, redone with today's engine: the check of TCD §1.10, which left the lab on 2026-11-22.

The two programs draw different random numbers (EP2: rand(); EP4: Philox), so they can only agree statistically. Both
simulate the same star without spots (each would place its spots with its own numbers), with the observers in the boxes
of EP2's grid, and the frames are summed. For two independent Poisson counts a and b of the same mean, (a - b)²/(a + b)
averages 1: summed over the pixels with a + b ≥ 20, χ²/dof near 1 means the same physics. EP2's C engine is compiled
here from EP2/engine, as the old check did. Writes results/ep2_comparison.txt and results/ep2_comparison/comparison.png.
"""
import math
import os
import shutil

import numpy as np

import common
from lab import check_images, engine, independent_images

ROOT = os.path.dirname(common.EP4_FOLDER)
EP2_ENGINE = os.path.join(ROOT, "EP2", "engine")
FIGURE_FOLDER = os.path.join(common.RESULTS_FOLDER, "ep2_comparison")
CONFIG = {"photons": 10_000_000, "seed": 42, "limb": 1.0, "spots": 0, "size": 200, "frames": 150, "chunk_size": 1024,
          "nmu": None, "observers_per_pass": None, "observers": [1.5708, 1.0472, 0.5236, 0.0]}


def ep2_observer_inclinations(count, nmu):
    """The centres of EP2's grid boxes for `count` observers, spread from one pole to the other (the old check's rule)."""
    boxes = [nmu // 2] if count == 1 else [observer * (nmu - 1) // (count - 1) for observer in range(count)]
    return [math.acos(-1 + (box + 0.5) * 2 / nmu) for box in boxes]


def run_ep2(config, folder):
    binary = os.path.join(folder, "ep2_star")
    sources = [os.path.join(EP2_ENGINE, name) for name in ("main.c", "star.c", "base.c")]
    common.run(["gcc", *sources, "-o", binary, "-O2", "-lm"])
    arguments = [config["photons"], config["seed"], config["limb"], config["spots"], len(config["observers"]),
                 config["size"], config["size"], config["frames"], config["nmu"]]
    common.run([binary, *arguments], cwd=folder)
    name = next(name for name in os.listdir(folder) if name.startswith("star-N-") and name.endswith(".bin"))
    counts = np.fromfile(os.path.join(folder, name), dtype=np.uint32)
    image = counts.reshape(config["frames"], len(config["observers"]), config["size"], config["size"])
    return image.transpose(1, 0, 2, 3).sum(axis=1)


def main():
    nmu = engine.describe_engine(CONFIG, "cpu", 64)[0]["NMU"]
    config = dict(CONFIG, nmu=nmu, observers=ep2_observer_inclinations(len(CONFIG["observers"]), nmu))
    folder = common.scratch_folder("ep2")
    try:
        engine.run_engine(config, os.path.join(folder, "ep4"), "cpu", 64)
        ep4 = check_images.frames_summed(os.path.join(folder, "ep4"))
        ep2 = run_ep2(config, folder)
    finally:
        shutil.rmtree(folder, ignore_errors=True)
    chi2 = independent_images.chi2_between_independent_images(ep4, ep2)
    print("EP4 (sequential CPU, FP64) against EP2, without spots, independent random numbers, frames summed.")
    print(f"N = {config['photons']:.0e}, {config['size']}², {config['frames']} frames, nmu = {nmu}, observers at "
          + ", ".join(f"{i:.4f}" for i in config["observers"]) + f" rad, seed {config['seed']}.\n")
    print(f"  χ²/dof = {chi2['chi2_per_dof']:.4f} over {chi2['dof']} pixels ({chi2['sigma_from_1']:+.2f} σ from 1): "
          + ("the same physics within noise" if abs(chi2["sigma_from_1"]) < 3 else "THE IMAGES DIFFER"))
    print("  photons per observer, EP4 vs EP2:")
    for observer, (a, b) in enumerate(zip(ep4.sum(axis=(1, 2)), ep2.sum(axis=(1, 2)))):
        print(f"    observer {observer}: {a} vs {b} ({(int(a) - int(b)) / np.sqrt(a + b):+.2f} σ)")
    os.makedirs(FIGURE_FOLDER, exist_ok=True)
    independent_images.plot_independent_comparison(
        ep4, ep2, chi2, ("EP4", "EP2"), "O EP4 contra o EP2: a mesma estrela sem manchas, números aleatórios independentes",
        os.path.join(FIGURE_FOLDER, "comparison.png"))
    print(f"\n  the figure: {os.path.relpath(os.path.join(FIGURE_FOLDER, 'comparison.png'), common.EP4_FOLDER)}")


with common.recorded(__file__):
    main()
