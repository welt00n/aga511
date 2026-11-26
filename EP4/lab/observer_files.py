import glob
import os
import shutil
import numpy as np

from lab import key_values


def read_record(path):
    with open(path) as file:
        return key_values.parse_key_values(file.read())


def observer_records(output_dir):
    records = (read_record(path) for path in glob.glob(os.path.join(output_dir, "*.record")))
    return sorted(records, key=lambda record: record["OBSERVER"])


def load_observer(output_dir, record):
    return load_observer_image(os.path.join(output_dir, record["IMAGE"]), record["FRAMES"], record["SIZE"])


def load_observers(output_dir):
    records = observer_records(output_dir)
    return records, np.stack([load_observer(output_dir, record) for record in records])


def load_and_delete_observers(output_dir):
    records, image = load_observers(output_dir)
    shutil.rmtree(output_dir)
    return records, image


def delete_observer_images(output_dir):
    for record in observer_records(output_dir):
        os.remove(os.path.join(output_dir, record["IMAGE"]))


def load_observer_image(path, frames, size):
    counts = np.fromfile(path, dtype=np.uint32)
    expected = frames * size * size
    if counts.size != expected:
        raise ValueError(f"{path}: expected {expected} counts, found {counts.size}")
    return counts.reshape(frames, size, size)
