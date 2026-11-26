import glob
import os

from lab import files, paths, run_page


INDEX = os.path.join(paths.RUNS_FOLDER, "index.md")


def run_records():
    records = []
    for path in glob.glob(os.path.join(paths.RUNS_FOLDER, "*", "*", "run.json")):
        record = files.read_json(path)
        record["folder"] = os.path.relpath(os.path.dirname(path), paths.RUNS_FOLDER)
        records.append(record)
    return sorted(records, key=lambda record: record["started"], reverse=True)


def index_lines(records):
    lines = ["# Runs", "", "Newest first. Each run's page is its `summary.md`.", "",
             "| started | kind | run | result | headline |", "|---|---|---|---|---|"]
    for record in records:
        lines.append(f"| {record['started'].replace('T', ' ')} | {record['kind']} | "
                     f"[{record['label']}]({record['folder']}/summary.md) | {run_page.verdict(record)} | "
                     f"{record['headline'] or ''} |")
    return lines


def write_index():
    os.makedirs(paths.RUNS_FOLDER, exist_ok=True)
    lines = index_lines(run_records())
    files.save_text(lines, INDEX)
    return lines
