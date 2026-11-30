import shutil

import common
from lab import engine, key_values, points

CONFIG = {"photons": 100_000_000, "seed": 42, "limb": 1.0, "spots": 3, "observers": [1.5708, 1.0472, 0.5236, 0.0],
          "size": 256, "frames": 300, "chunk_size": 1024, "nmu": None, "observers_per_pass": None}
SM_COUNTS = (1, 2, 9, None)


def traced_on(sms, precision):
    folder = common.scratch_folder(f"sms_{sms}")
    try:
        output = engine.engine_output(engine.engine_command({**CONFIG, "sms": sms}, folder, "gpu", precision, None))
        chunks = [line["CHUNKS"] for line in key_values.lines_of_kind(output, "SM")]
        return points.image_digest(folder), chunks
    finally:
        shutil.rmtree(folder, ignore_errors=True)


with common.recorded(__file__):
    print("The SM mask: every block reads %smid and returns at once on an SM not chosen, so the same launch runs on")
    print("1 to all SMs. Who traces a chunk never changes its photons, so every SM count must give the same image.")
    print(f"N = {CONFIG['photons']:.0e}, {CONFIG['size']}², {CONFIG['frames']} frames, 4 observers, seed {CONFIG['seed']}.\n")
    for precision in (64, 32):
        digests = set()
        for sms in SM_COUNTS:
            digest, chunks = traced_on(sms, precision)
            digests.add(digest)
            balance = f", chunks per SM {min(chunks)} to {max(chunks)} ({max(chunks) / min(chunks) - 1:.2%} apart)" \
                if len(chunks) > 1 else ""
            print(f"  FP{precision}, {'all' if sms is None else sms} SMs: {len(chunks)} SMs used, image {digest}{balance}")
        print(f"  FP{precision}: {'the same image on every SM count, bit for bit' if len(digests) == 1 else 'THE IMAGES DIFFER'}\n")
