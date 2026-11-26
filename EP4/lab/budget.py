import math

from lab import blur, snr


BYTES_PER_COUNT = 4
LIMB_DARKENING = 1.0


def photons(size, frames, nmu, wanted_snr):
    return snr.photons_for_snr(wanted_snr, size, frames, nmu, LIMB_DARKENING)


def image_bytes(size, frames, observers):
    return BYTES_PER_COUNT * observers * frames * size ** 2


def passes(size, frames, observers, memory):
    per_observer = image_bytes(size, frames, 1)
    fit = int(memory // per_observer)
    return math.ceil(observers / fit) if fit else None


def configuration(size, frames, observers, wanted_snr, speed, memory):
    nmu = blur.nmu_for(frames)
    n = photons(size, frames, nmu, wanted_snr)
    runs = passes(size, frames, observers, memory)
    return {"size": size, "frames": frames, "nmu": nmu, "observers": observers, "snr": wanted_snr,
            "photons": n, "passes": runs, "seconds": runs * n / speed if runs else None,
            "bytes": image_bytes(size, frames, observers), "bytes_per_observer": image_bytes(size, frames, 1),
            "rotation_blur_px": blur.rotation_blur(size, frames), "equator_blur_px": blur.tilt_blur(size, math.pi / 2,
                                                                                                    nmu),
            "pole_blur_px": blur.tilt_blur(size, 0.0, nmu), "video_seconds_at_30fps": frames / 30}
