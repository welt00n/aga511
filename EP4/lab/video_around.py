import math
import os
from PIL import Image, ImageDraw, ImageFont

from lab import frames, mp4, videos


AROUND_RING = 1100
AROUND_LARGEST_VIEW = 360
AROUND_GAP = 1.45


def view_side(inclinations):
    angles = sorted(inclinations)
    gaps = [b - a for a, b in zip(angles, angles[1:])] or [math.pi]
    fits = AROUND_RING * 2 * math.sin(max(min(gaps), 1e-3) / 2) / AROUND_GAP
    return mp4.even(min(AROUND_LARGEST_VIEW, fits))


def direction(inclination):
    return math.sin(inclination), -math.cos(inclination)


def around_layout(views):
    inclinations = [view["inclination"] for view in views]
    side, star = view_side(inclinations), 0.12 * AROUND_RING
    centers = [(AROUND_RING * dx, AROUND_RING * dy) for dx, dy in map(direction, inclinations)]
    half = side / 2
    boxes = [(x - half, y - half, x + half, y + half + videos.LABEL_HEIGHT) for x, y in centers]
    boxes.append((-1.7 * star, -1.7 * star, 1.7 * star, 1.7 * star))
    left, top = min(box[0] for box in boxes) - videos.MARGIN, min(box[1] for box in boxes) - videos.MARGIN
    right, bottom = max(box[2] for box in boxes) + videos.MARGIN, max(box[3] for box in boxes) + videos.MARGIN
    return {"origin": (-left, -top), "centers": centers, "side": side, "star": star,
            "size": (mp4.even(right - left), mp4.even(bottom - top))}


def around_background(views, layout):
    (ox, oy), star = layout["origin"], layout["star"]
    canvas = Image.new("RGB", layout["size"], videos.BACKGROUND)
    draw = ImageDraw.Draw(canvas)
    draw.ellipse([ox - star, oy - star, ox + star, oy + star], fill=videos.STAR_FILL, outline=videos.INK, width=2)
    draw.ellipse([ox - star, oy - 0.28 * star, ox + star, oy + 0.28 * star], outline=videos.FAINT, width=1)
    draw.line([(ox, oy - 1.6 * star), (ox, oy + 1.6 * star)], fill=videos.FAINT, width=2)
    draw.text((ox + 8, oy - 1.6 * star - 4), "eixo de rotação", fill=videos.FAINT, font=videos.font(20))
    side = layout["side"]
    for view, (cx, cy) in zip(views, layout["centers"]):
        dx, dy = direction(view["inclination"])
        start = (ox + 1.05 * star * dx, oy + 1.05 * star * dy)
        end = (ox + cx - 0.55 * side * dx, oy + cy - 0.55 * side * dy)
        draw.line([start, end], fill=videos.FAINT, width=1)
        draw.text((ox + cx - side / 2, oy + cy + side / 2 + 6), videos.inclination_label(view["inclination"]),
                  fill=videos.INK, font=videos.font(20))
    return canvas


def around_frame(views, layout, background, index):
    canvas = background.copy()
    (ox, oy), side = layout["origin"], layout["side"]
    for view, (cx, cy) in zip(views, layout["centers"]):
        canvas.paste(frames.picture(view, index, side), (int(ox + cx - side / 2), int(oy + cy - side / 2)))
    return canvas


def around_video(views, output_folder, loops):
    layout = around_layout(views)
    background = around_background(views, layout)
    around_frame(views, layout, background, 0).save(os.path.join(output_folder, "observers_around_frame_0.png"))
    pictures = (around_frame(views, layout, background, index) for index in range(frames.frame_count(views)))
    width, height = layout["size"]
    return mp4.write_video(pictures, width, height, os.path.join(output_folder, "observers_around.mp4"), loops)
