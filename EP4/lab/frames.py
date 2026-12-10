import numpy as np
from matplotlib import colormaps
from PIL import Image as PilImage
import os
from PIL import Image, ImageDraw, ImageFont

# The pictures are scaled by the exposure, like photographs: N plays the exposure time, so a count is divided by
# the count expected at the center of the disk for this N (snr.center_count). Every N then shows the star equally
# bright and only the noise changes. White is WHITE times that expected count, room for the noise above it.
WHITE = 1.25


def frame_to_picture(frame, white):
    normalized = np.clip(frame / white, 0, 1) if white > 0 else np.zeros_like(frame)
    rgb = (colormaps["hot"](normalized)[:, :, :3] * 255).astype(np.uint8)
    return PilImage.fromarray(np.flipud(rgb).copy(), mode="RGB")


def observer_frames(folder, record):
    path = os.path.join(folder, record["IMAGE"])
    return np.memmap(path, dtype=np.uint32, mode="r", shape=(record["FRAMES"], record["SIZE"], record["SIZE"]))


def views_of(folder, records, center_count):
    views = []
    for record in records:
        views.append({"record": record, "frames": observer_frames(folder, record), "white": WHITE * center_count,
                      "inclination": record["INCLINATION_BIN_CENTER"], "stem": record["IMAGE"].removesuffix(".bin")})
    return views


def picture(view, index, side=None):
    frame = np.asarray(view["frames"][index], dtype=np.float32)
    if side is not None and side < frame.shape[-1]:
        # shrink the counts, then color them: shrinking colored pixels averages a photon's white with its black
        # neighbors into gray, which hides the brightness of a short exposure (and is not in the color map)
        frame = np.asarray(Image.fromarray(frame).resize((side, side), Image.BOX))
    image = frame_to_picture(frame, view["white"])
    return image if side is None or side == image.width else image.resize((side, side), Image.BILINEAR)


def frame_count(views):
    return len(views[0]["frames"])
