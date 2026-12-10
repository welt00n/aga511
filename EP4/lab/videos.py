import math
import os
from PIL import Image, ImageDraw, ImageFont

from lab import frames, mp4


GRID_WIDTH = 1024
LADDER_WIDTH = 1920
MARGIN = 28
LABEL_HEIGHT = 34
BACKGROUND = (0, 0, 0)
INK = (214, 211, 204)
FAINT = (110, 108, 104)
STAR_FILL = (38, 37, 35)


def font(size):
    # DejaVu Sans, as in the figures: the labels are in Portuguese (accents, superscripts), which Pillow's own
    # default font cannot draw
    try:
        from matplotlib import font_manager
        return ImageFont.truetype(font_manager.findfont("DejaVu Sans"), size)
    except (ImportError, OSError):
        return ImageFont.load_default()


def inclination_label(radians):
    degrees = math.degrees(radians)
    side = (" (polo norte)" if degrees < 10 else " (polo sul)" if degrees > 170 else
            " (equador)" if abs(degrees - 90) < 1 else "")
    return f"i = {degrees:.0f}°{side}"


def observer_video(view, output_folder, loops):
    frames.picture(view, 0).save(os.path.join(output_folder, view["stem"] + "_frame_0.png"))
    side = view["record"]["SIZE"]
    pictures = (frames.picture(view, index) for index in range(frames.frame_count([view])))
    return mp4.write_video(pictures, mp4.even(side), mp4.even(side), os.path.join(output_folder,
                                                                                  view["stem"] + ".mp4"), loops)


def grid_shape(count):
    columns = math.ceil(math.sqrt(count))
    return columns, math.ceil(count / columns)


def grid_side(views):
    columns, _ = grid_shape(len(views))
    return min(views[0]["record"]["SIZE"], GRID_WIDTH // columns)


def grid_size(views):
    columns, rows = grid_shape(len(views))
    side = grid_side(views)
    return mp4.even(columns * side), mp4.even(rows * side)


def grid_frame(views, index):
    columns, _ = grid_shape(len(views))
    side = grid_side(views)
    canvas = Image.new("RGB", grid_size(views), BACKGROUND)
    draw, label_font = ImageDraw.Draw(canvas), font(max(16, side // 20))
    for number, view in enumerate(views):
        x, y = (number % columns) * side, (number // columns) * side
        canvas.paste(frames.picture(view, index, side), (x, y))
        draw.text((x + side // 40, y + side // 50), inclination_label(view["inclination"]), fill=INK, font=label_font)
    return canvas


def grid_video(views, output_folder, loops):
    grid_frame(views, 0).save(os.path.join(output_folder, "observers_grid_frame_0.png"))
    width, height = grid_size(views)
    pictures = (grid_frame(views, index) for index in range(frames.frame_count(views)))
    return mp4.write_video(pictures, width, height, os.path.join(output_folder, "observers_grid.mp4"), loops)


def ladder_side(views):
    return mp4.even(min(views[0]["record"]["SIZE"], LADDER_WIDTH // len(views)))


def ladder_size(views):
    side = ladder_side(views)
    return mp4.even(side * len(views)), mp4.even(side + 2 * LABEL_HEIGHT)


def fitted_font(draw, texts, width, largest):
    size = largest
    while size > 10 and max(draw.textlength(text, font=font(size)) for text in texts) > width:
        size -= 1
    return font(size)


def ladder_frame(views, index):
    side = ladder_side(views)
    canvas = Image.new("RGB", ladder_size(views), BACKGROUND)
    draw = ImageDraw.Draw(canvas)
    label_font = fitted_font(draw, [text for view in views for text in view["labels"]], side - 20,
                             max(16, min(24, side // 14)))
    for number, view in enumerate(views):
        x = number * side
        canvas.paste(frames.picture(view, index, side), (x, 2 * LABEL_HEIGHT))
        for line, text in enumerate(view["labels"]):
            draw.text((x + 10, 6 + line * (LABEL_HEIGHT - 6)), text, fill=INK, font=label_font)
    return canvas


def ladder_video(views, output_folder, loops, name="snr_ladder"):
    ladder_frame(views, 0).save(os.path.join(output_folder, name + "_frame_0.png"))
    width, height = ladder_size(views)
    pictures = (ladder_frame(views, index) for index in range(frames.frame_count(views)))
    return mp4.write_video(pictures, width, height, os.path.join(output_folder, name + ".mp4"), loops)
