import math


def nmu_for(frames):
    return max(1, 2 * round((frames / math.pi - 1) / 2) + 1)


def rotation_blur(size, frames):
    return size / 2 * 2 * math.pi / frames


def inclination_bin(inclination, nmu):
    mu = math.cos(inclination)
    index = min(int((mu + 1) / 2 * nmu), nmu - 1)
    mu_low, mu_high = -1 + 2 * index / nmu, -1 + 2 * (index + 1) / nmu
    return math.acos((mu_low + mu_high) / 2), math.acos(mu_high), math.acos(mu_low)


def tilt_blur(size, inclination, nmu):
    _, low, high = inclination_bin(inclination, nmu)
    return size / 2 * (high - low)
