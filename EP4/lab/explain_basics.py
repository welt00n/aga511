import os

from lab import engine, files


POINT_FIELDS = {
    "processor, precision, sms, photons, variant, repeat, star": "what was asked (sms empty = all SMs)",
    "SUMMARY.PHOTONS_TIME": "seconds of the photon phase (the kernel, or the CPU loop): the speed is measured on it",
    "SUMMARY.TIME": "seconds of the whole engine run: setup + zero + photons + copy + save",
    "SUMMARY.SETUP_TIME, ZERO_TIME, COPY_TIME, SAVE_TIME": "the serial parts of the run",
    "SUMMARY.PHOTONS_PER_SECOND": "N / PHOTONS_TIME",
    "SUMMARY.RECORDED, BLOCKED, MISSED": "photons that reached an observer's image, hit a spot, or no observer's μ bin",
    "SUMMARY.REGISTERS_PER_THREAD, LOCAL_BYTES_PER_THREAD": "the kernel's registers, and its local memory (spills)",
    "SUMMARY.THREADS_PER_BLOCK, BLOCKS_PER_UNIT, OCCUPANCY": "the launch chosen by the occupancy API",
    "KERNEL[].KERNEL_TIME": "seconds of each pass's kernel, from CUDA events",
    "SMS[].CYCLES": "clock cycles of the slowest SM in each pass: speed with the clock removed",
    "GPU_MONITOR.*": "nvidia-smi sampled every 200 ms: clock (MHz), power (W), temperature, and the share of samples "
                     "with each clock-limit reason active (POWER_CAP, VOLTAGE_CEILING, ...)",
    "IMAGE_DIGEST": "a hash of the observers' images: equal digests = identical images, bit for bit",
    "PROCESS_TIME": "wall-clock seconds of the engine process, measured from Python",
    "validity": "valid (N at or above this GPU's minimum for that many SMs) or INVALID",
}


def number(value, digits=3):
    return f"{value:.{digits}g}" if value is not None else "—"


def times(value):
    return f"{value:.2f}×" if value is not None else "—"


def capability(value):
    return f"{value // 10}.{value % 10}" if isinstance(value, int) else value


def about_one(ratio, tolerance=0.02):
    return ratio is not None and abs(ratio - 1) < tolerance


def measured_star(record):
    config = engine.default_star_config(0, **record["asked"].get("star", {}))
    bytes_per_run = len(config["observers"]) * config["frames"] * config["size"] ** 2 * 4
    return (f"{config['size']}² pixels, {config['frames']} frames, {len(config['observers'])} observers, "
            f"{config['spots']} spots: {bytes_per_run / 1e9:.2f} GB of image per run")


def load_parts(folder, names):
    return {name: files.read_json(os.path.join(folder, "parts", name + ".json")) for name in names
            if os.path.exists(os.path.join(folder, "parts", name + ".json"))}
