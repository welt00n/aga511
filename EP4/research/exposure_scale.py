"""The pictures' scale: each image's own 99.9th percentile (until 2026-12-09) against the exposure (since).

N plays the exposure time: with twice the photons every pixel counts twice as much. Scaled by its own brightest
pixels, an image with few photons is scaled to its noise peaks, so a short exposure looks dimmer than a long one,
not only noisier. Scaled by the exposure, a count is divided by the count expected at the disk's center for this N
(lab/snr.py center_count) and white is lab/frames.py WHITE times it: every N shows the star equally bright and only
the noise changes. A small star (128², 30 frames, the observer at 60°, FP32 on the GPU), from 10⁶ to 10⁹ photons.
Writes results/exposure_scale.txt and results/exposure_scale/exposure_scale.png (Portuguese labels).
"""
import os
import shutil

import numpy as np
from PIL import Image, ImageDraw

import common
from lab import engine, frames, observer_files, snr, videos

SIZE, FRAMES, INCLINATION = 128, 30, 1.0472
PHOTONS = (10**6, 10**7, 10**8, 10**9)
SIDE, LABEL = 320, 44
FIGURE_FOLDER = os.path.join(common.RESULTS_FOLDER, "exposure_scale")
SUPERSCRIPTS = str.maketrans("0123456789", "⁰¹²³⁴⁵⁶⁷⁸⁹")


def power_of_ten(photons):
    return "10" + str(len(str(photons)) - 1).translate(SUPERSCRIPTS)


def star(photons):
    config = engine.default_star_config(photons, observers=[INCLINATION], size=SIZE, frames=FRAMES)
    nmu = engine.describe_engine(dict(config, photons=1), "gpu", 32)[0]["NMU"]
    folder = common.scratch_folder("exposure")
    try:
        engine.run_engine(config, folder, "gpu", 32)
        record = observer_files.observer_records(folder)[0]
        counts = np.asarray(frames.observer_frames(folder, record), dtype=np.float32)
    finally:
        shutil.rmtree(folder, ignore_errors=True)
    center = snr.center_count(photons, SIZE, FRAMES, nmu, config["limb"])
    radius = snr.disk_radius(SIZE)
    inner = radius < snr.CENTER_RADIUS
    sample = counts[::max(1, len(counts) // 30)]
    return {"photons": photons, "frame": counts[0], "center": center, "center_measured": float(counts[:, inner].mean()),
            "percentile": float(np.percentile(sample, 99.9)), "exposure": frames.WHITE * center}


def figure(stars):
    width, height = SIDE * len(stars), 2 * (SIDE + LABEL) + LABEL
    canvas = Image.new("RGB", (width, height), videos.BACKGROUND)
    draw, label_font = ImageDraw.Draw(canvas), videos.font(20)
    rows = [("em cima: cada imagem pelo seu percentil 99,9 (a escala antiga)", "percentile"),
            ("embaixo: pela exposição, o branco em 1,25 vezes a contagem esperada no centro", "exposure")]
    for row, (title, white) in enumerate(rows):
        top = row * (SIDE + LABEL)
        draw.text((10, top + 10), title, fill=videos.INK, font=label_font)
        for column, result in enumerate(stars):
            picture = frames.frame_to_picture(result["frame"], result[white]).resize((SIDE, SIDE), Image.NEAREST)
            canvas.paste(picture, (column * SIDE, top + LABEL))
    for column, result in enumerate(stars):
        draw.text((column * SIDE + 10, height - LABEL + 10), f"N = {power_of_ten(result['photons'])}", fill=videos.INK,
                  font=label_font)
    os.makedirs(FIGURE_FOLDER, exist_ok=True)
    path = os.path.join(FIGURE_FOLDER, "exposure_scale.png")
    canvas.save(path)
    return path


with common.recorded(__file__):
    print(f"A star of {SIZE}², {FRAMES} frames, the observer at i = 60°, seed 42, FP32 on the GPU; frame 0 shown.")
    print(f"White: the old scale, each image's 99.9th percentile; the new one, {frames.WHITE} × the count expected at")
    print("the disk's center for this N.\n")
    print("| N | center: expected / measured | old white | old white / center | new white |")
    print("|---|---|---|---|---|")
    stars = [star(photons) for photons in PHOTONS]
    for result in stars:
        print(f"| {result['photons']:.0e} | {result['center']:.3g} / {result['center_measured']:.3g} | "
              f"{result['percentile']:.3g} | {result['percentile'] / result['center']:.2f} | {result['exposure']:.3g} |")
    print(f"\nFigure: {os.path.relpath(figure(stars), common.EP4_FOLDER)}")
    print("\nFound on 2026-12-09: the old white was 8.69, 2.61, 1.45 and 1.11 times the expected center for")
    print("N = 1e6 ... 1e9: a short exposure looked dimmer, not only noisier. The new one is 1.25 at every N.")
