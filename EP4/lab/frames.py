import numpy as np
from matplotlib import colormaps
from PIL import Image as PilImage
import os
from PIL import Image, ImageDraw, ImageFont


def frame_to_picture(frame, brightest):
    normalized = np.clip(frame / brightest, 0, 1) if brightest > 0 else np.zeros_like(frame)
    rgb = (colormaps["hot"](normalized)[:, :, :3] * 255).astype(np.uint8)
    return PilImage.fromarray(np.flipud(rgb).copy(), mode="RGB")


def observer_frames(folder, record):
    path = os.path.join(folder, record["IMAGE"])
    return np.memmap(path, dtype=np.uint32, mode="r", shape=(record["FRAMES"], record["SIZE"], record["SIZE"]))


def brightest_level(frames):
    sample = np.asarray(frames[::max(1, len(frames) // 30)], dtype=np.float32)
    return float(np.percentile(sample, 99.9))


def views_of(folder, records):
    views = []
    for record in records:
        frames = observer_frames(folder, record)
        views.append({"record": record, "frames": frames, "brightest": brightest_level(frames),
                      "inclination": record["INCLINATION_BIN_CENTER"], "stem": record["IMAGE"].removesuffix(".bin")})
    return views


def picture(view, index, side=None):
    image = frame_to_picture(np.asarray(view["frames"][index], dtype=np.float32), view["brightest"])
    return image if side is None or side == image.width else image.resize((side, side), Image.BILINEAR)


def frame_count(views):
    return len(views[0]["frames"])
