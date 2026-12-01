"""Level 6 of the validation, redone so its figure is in Portuguese: the GPU against the sequential CPU with independent
photons of the same star (TCD §3.10; the deck's extra "O nível 6").

The same star as `main.py measure` of 2026-11-22 (1024², 300 frames, 4 observers, seed 42: the same spots) and the same
N = 10⁸ per side; the CPU traces chunks [0, 97 656) and the GPU [97 656, 195 313). Each chunk is its own random stream,
so the two images are independent: χ²/dof near 1 (in blocks of 8 × 8 pixels) means the same physics. The lab's own check
(lab/checks.py: compare_independent) does the work. Needs the GPU. Writes results/independent_comparison.txt and
results/independent_comparison/comparison.png."""
import os
import shutil

import common
from lab import checks, engine

FIGURE_FOLDER = os.path.join(common.RESULTS_FOLDER, "independent_comparison")
MEASURED = {"gpu64": 0.9903573266728061, "dof": 51899}  # runs/measure/2026-11-22_20-25-24-Welton-all/parts/validation.json


def main():
    config = engine.default_star_config(100_000_000, size=1024, frames=300)
    folder = common.scratch_folder("independent")
    try:
        outcome = checks.compare_independent(config, "gpu", 64, folder)
        os.makedirs(FIGURE_FOLDER, exist_ok=True)
        shutil.copy(os.path.join(folder, "comparison.png"), os.path.join(FIGURE_FOLDER, "comparison.png"))
    finally:
        shutil.rmtree(folder, ignore_errors=True)
    data = outcome["data"]
    print("The GPU (FP64) against the sequential CPU, independent photons of the same star.")
    print(f"N = {config['photons']:.0e} per side, {config['size']}², {config['frames']} frames, "
          f"{len(config['observers'])} observers, seed {config['seed']}; chunks CPU {data['chunks']['cpu']}, "
          f"GPU {data['chunks']['gpu']}.\n")
    print(f"  {outcome['headline']} over {data['dof']} blocks of {data['block_pixels']}×{data['block_pixels']} pixels "
          f"({data['sigma_from_1']:+.2f} σ from 1)")
    same = abs(data["chi2_per_dof"] - MEASURED["gpu64"]) < 1e-12 and data["dof"] == MEASURED["dof"]
    print(f"  the measurement of 2026-11-22 gave {MEASURED['gpu64']:.4f} over {MEASURED['dof']}: "
          + ("the same, to the last digit" if same else "DIFFERENT"))
    print(f"\n  the figure: {os.path.relpath(os.path.join(FIGURE_FOLDER, 'comparison.png'), common.EP4_FOLDER)}")


with common.recorded(__file__):
    main()
