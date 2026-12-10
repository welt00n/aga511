"""Where white sits in the 2048² image of 2026-11-23 (TCD figure 1), made before the exposure scale.

Its pictures were scaled each by its own 99.9th percentile; the exposure scale puts white at 1.25 n(1), n(1) the
count expected at the disk's center (lab/frames.py, lab/snr.py). Its raw counts are gone, but its stills are
lossless PNGs of the `hot` color map, whose 256 colors can be read back exactly: in the center of the disk
(r < 0.2), the color gives count / white, and the expected profile (1 + a mu)/(1 + a) gives count / n(1), so
white / n(1) is their ratio (medians: a spot in the center region moves a mean, not a median). No GPU.
Writes results/old_white_2048.txt.
"""
import json
import os

import numpy as np
from matplotlib import colormaps
from PIL import Image

import common
from lab import snr

RUN = os.path.join(common.EP4_FOLDER, "runs", "make", "2026-11-23_02-19-28-2048-f300-gpu32-snr10")
NEW_WHITE = 1.25

with common.recorded(__file__):
    made = json.load(open(os.path.join(RUN, "make.json")))
    limb = json.load(open(os.path.join(RUN, "run.json")))["asked"]["limb"]
    hot = (colormaps["hot"](np.arange(256) / 255)[:, :3] * 255).astype(np.uint8)
    index_of = {tuple(color): index for index, color in enumerate(hot)}
    print(f"{os.path.relpath(RUN, common.EP4_FOLDER)}: frame 0 of each observer, the center of the disk (r < "
          f"{snr.CENTER_RADIUS}); a = {limb:g}.\n")
    print("| observer | pixels read back | white / n(1) |")
    print("|---|---|---|")
    ratios = []
    for observer in made["observers"]:
        still = os.path.join(RUN, observer["image"].removesuffix(".bin") + "_frame_0.png")
        rgb = np.asarray(Image.open(still).convert("RGB"))
        size = rgb.shape[0]
        radius = snr.disk_radius(size)
        center = radius < snr.CENTER_RADIUS
        colors = rgb[center]
        indices = np.array([index_of.get(tuple(color), -1) for color in colors])
        known = indices >= 0
        over_white = (indices[known] + 0.5) / 256
        mu = np.sqrt(np.clip(1 - radius[center][known] ** 2, 0, 1))
        over_center = (1 + limb * mu) / (1 + limb)
        ratio = float(np.median(over_center) / np.median(over_white))
        ratios.append(ratio)
        print(f"| {observer['image'].removesuffix('.bin')} | {known.mean():.4f} | {ratio:.3f} |")
    print(f"\nWhite in figure 1: {min(ratios):.2f} to {max(ratios):.2f} times n(1); the exposure scale puts it at "
          f"{NEW_WHITE} n(1) for every N.")
