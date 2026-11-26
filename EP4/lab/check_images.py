import shutil
import numpy as np
from lab.frames import observer_frames

from lab import engine, observer_files


COUNTS = ("PHOTONS", "BLOCKED", "MISSED", "RECORDED")
FRAMES_AT_ONCE = 25


def run(config, folder, processor, precision, chunk_range=None):
    return engine.run_engine(config, folder, processor, precision, chunk_range)


def frame_batches(folder, record):
    frames = observer_frames(folder, record)
    for start in range(0, len(frames), FRAMES_AT_ONCE):
        yield np.asarray(frames[start:start + FRAMES_AT_ONCE], dtype=np.int64)


def observers_side_by_side(*folders):
    records = [observer_files.observer_records(folder) for folder in folders]
    return [list(zip(folders, same_observer)) for same_observer in zip(*records)]


def frames_summed(folder):
    return np.stack([sum(batch.sum(axis=0) for batch in frame_batches(folder, record))
                     for record in observer_files.observer_records(folder)])


def comparison(folder_a, folder_b):
    differing, moved, total = 0, 0, 0
    for (_, a_record), (_, b_record) in observers_side_by_side(folder_a, folder_b):
        for a, b in zip(frame_batches(folder_a, a_record), frame_batches(folder_b, b_record)):
            differing += int(np.count_nonzero(a != b))
            moved += int(np.abs(a - b).sum())
            total += int(a.sum())
    return {"identical": differing == 0, "differing_pixels": differing, "moved": moved / 2 / max(total, 1)}


def halves_add_up(first, second, full):
    for (_, a), (_, b), (_, c) in observers_side_by_side(first, second, full):
        for x, y, z in zip(frame_batches(first, a), frame_batches(second, b), frame_batches(full, c)):
            if not np.array_equal(x + y, z):
                return False
    return True


def delete(*folders):
    for folder in folders:
        shutil.rmtree(folder, ignore_errors=True)


def differing_counts(a, b):
    return [f"{key} {a[key]} vs {b[key]}" for key in COUNTS if a[key] != b[key]]


def outcome(passed, headline, results, figures=(), summaries=(), data=None):
    return {"passed": passed, "headline": headline, "results": results, "figures": list(figures),
            "summaries": list(summaries), "data": data or {}}
