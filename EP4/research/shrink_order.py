"""Shrink the counts, then color them, or the other way round? Found in the ladder of 2026-12-09.

A picture smaller than its frame (the ladder's 384-pixel panels from 1024², the grid, the views around the star) was
colored at full size and then shrunk. Shrinking colored pixels averages a photon's white with its black neighbors
into gray: a color the map never gives, and half the brightness of a short exposure. Now lab/frames.py shrinks the
counts first. Synthetic Poisson frames of a limb-darkened disk (a = 1) at 1024², at the ladder's expected counts at
the center, through the lab's own frames.picture and videos.ladder_frame; no GPU. Writes results/shrink_order.txt.
"""
import numpy as np
from matplotlib import colormaps
from PIL import Image, ImageDraw

import common
from lab import frames, videos

SIZE, LIMB, SEED = 1024, 1.0, 1
# the ladder's count expected per pixel at the center, N = 10⁹ … 10¹³ at 1024² and 300 frames (lab/snr.py)
LADDER = [(0.0527, "1e9", "0,19", "0,19"), (0.527, "1e10", "0,59", "0,59"), (5.27, "1e11", "1,87", "1,88"),
          (52.7, "1e12", "5,90", "5,93"), (527.0, "1e13", "18,67", "18,78")]
SNR_10_CENTER = 199.0          # the count at the center for SNR 10 at the limb (TCD §1.9)
CENTER_DISK = 0.2
HOT = colormaps["hot"](np.linspace(0, 1, 512))[:, :3] * 255
OFF_MAP = 25                   # an RGB distance: farther than this from every color of the map is off the map

rng = np.random.default_rng(SEED)
centers = (np.arange(SIZE) + 0.5) * 2 / SIZE - 1
x, y = np.meshgrid(centers, centers)
r2 = x ** 2 + y ** 2
profile = np.where(r2 < 1, (1 + LIMB * np.sqrt(np.clip(1 - r2, 0, 1))) / (1 + LIMB), 0.0)


def view(center, labels):
    return {"frames": rng.poisson(profile * center).astype(np.uint32)[None], "white": frames.WHITE * center,
            "labels": labels, "record": {"SIZE": SIZE}, "inclination": 1.0472}


def colored_then_shrunk(v, side):
    image = frames.frame_to_picture(np.asarray(v["frames"][0], dtype=np.float32), v["white"])
    return image.resize((side, side), Image.BILINEAR)


def on_the_map(image, mask):
    pixels = np.asarray(image, dtype=np.float32).reshape(-1, 3)[mask.ravel()]
    distances = np.linalg.norm(pixels[:, None, :] - HOT[None, :, :], axis=2)
    return np.min(distances, axis=1) <= OFF_MAP, np.argmin(distances, axis=1) / (len(HOT) - 1)


with common.recorded(__file__):
    print(f"Synthetic Poisson frames of a limb-darkened disk (a = {LIMB:g}) at {SIZE}², seed {SEED}; white at "
          f"{frames.WHITE} × the count expected at the center.\n")
    views = [view(center, [f"N = {n}", f"SNR na borda {measured} (prevista {predicted})"])
             for center, n, measured, predicted in LADDER]
    side = videos.ladder_side(views)
    disk = np.asarray(Image.fromarray((r2 < CENTER_DISK ** 2).astype(np.uint8) * 255).resize((side, side),
                                                                                           Image.NEAREST)) > 0
    print(f"The ladder's {side}-pixel panels, the center (r < {CENTER_DISK}): the share of pixels off the color map,")
    print(f"and the brightness read back from the map (1 is white; the expected center is 1/{frames.WHITE} = "
          f"{1 / frames.WHITE:.2f}).\n")
    print("| N | colored, then shrunk: off the map | brightness | shrunk, then colored: off the map | brightness |")
    print("|---|---|---|---|---|")
    for (center, n, *_), v in zip(LADDER, views):
        old_on, old_value = on_the_map(colored_then_shrunk(v, side), disk)
        new_on, new_value = on_the_map(frames.picture(v, 0, side), disk)
        print(f"| {n} | {1 - old_on.mean():.2f} | {old_value.mean():.2f} | {1 - new_on.mean():.2f} | "
              f"{new_value.mean():.2f} |")

    strip = videos.ladder_frame(views, 0)
    draw = ImageDraw.Draw(strip)
    labels = [text for v in views for text in v["labels"]]
    label_font = videos.fitted_font(draw, labels, side - 20, max(16, min(24, side // 14)))
    widest = max(draw.textlength(text, font=label_font) for text in labels)
    print(f"\nThe ladder's labels: {label_font.size}-pixel font, the widest {widest:.0f} pixels in a {side}-pixel panel "
          f"({'fits' if widest <= side - 20 else 'does not fit'}).")

    full = views[2]
    same = np.array_equal(np.asarray(frames.picture(full, 0)), np.asarray(
        frames.frame_to_picture(np.asarray(full["frames"][0], dtype=np.float32), full["white"])))
    print(f"A full-size picture: {'identical' if same else 'different'} to coloring the frame directly.")

    snr_10 = view(SNR_10_CENTER, ["", ""])
    grid = videos.grid_side([snr_10] * 7)
    difference = np.abs(np.asarray(colored_then_shrunk(snr_10, grid), dtype=np.int16)
                        - np.asarray(frames.picture(snr_10, 0, grid), dtype=np.int16)).max(axis=2)
    print(f"At SNR 10 (the grid's {grid}-pixel panels, 7 observers): the two orders differ by {difference.mean():.1f} "
          f"of 255 on average, {np.percentile(difference, 99):.0f} at the 99th percentile, {difference.max()} at most.")
    print("\nFound on 2026-12-09: colored then shrunk, the 1e10 panel was 100% off the map (gray), brightness 0.32;")
    print("shrunk then colored, 0% off the map and 0.71. At 1e9 both are dim: one photon is far above white.")
