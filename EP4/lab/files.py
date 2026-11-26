import os
import json


def read_text(path):
    if not os.path.exists(path):
        return None
    with open(path) as file:
        return file.read().strip()


def write_text(path, text):
    with open(path, "w") as file:
        file.write(text + "\n")


def plain(value):
    if hasattr(value, "tolist"):
        return value.tolist()
    if hasattr(value, "item"):
        return value.item()
    raise TypeError(f"{type(value).__name__} is not JSON")


def save_json(data, path):
    partial_path = path + ".partial"
    with open(partial_path, "w") as file:
        json.dump(data, file, indent=2, default=plain)
    os.replace(partial_path, path)


def read_json(path):
    with open(path) as file:
        return json.load(file)


def save_text(lines, path):
    with open(path, "w") as file:
        file.write("\n".join(lines) + "\n")
