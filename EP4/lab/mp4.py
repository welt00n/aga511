import math
import os
import subprocess

from lab import environment


FRAMES_PER_SECOND = 30
MP4_BYTES_PER_PIXEL_AND_FRAME = 0.15


def even(value):
    value = int(math.ceil(value))
    return value + value % 2


def encode(pictures, width, height, path):
    command = [environment.tool("ffmpeg"), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
               "-s", f"{width}x{height}", "-r", str(FRAMES_PER_SECOND), "-i", "-",
               "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "23", path]
    video = subprocess.Popen(command, stdin=subprocess.PIPE)
    for image in pictures:
        video.stdin.write(image.tobytes())
    video.stdin.close()
    if video.wait() != 0:
        raise RuntimeError(f"ffmpeg failed writing {path}")


def repeat(one_cycle, path, loops):
    if loops == 1:
        os.replace(one_cycle, path)
        return
    command = [environment.tool("ffmpeg"), "-y", "-loglevel", "error", "-stream_loop", str(loops - 1),
               "-i", one_cycle, "-c", "copy", path]
    if subprocess.run(command).returncode != 0:
        raise RuntimeError(f"ffmpeg failed repeating {one_cycle}")
    os.remove(one_cycle)


def write_video(pictures, width, height, path, loops):
    one_cycle = path.removesuffix(".mp4") + ".one-cycle.mp4"
    encode(pictures, width, height, one_cycle)
    repeat(one_cycle, path, loops)
    return path


def media_bytes(width, height, frames, loops):
    return width * height * frames * loops * MP4_BYTES_PER_PIXEL_AND_FRAME
