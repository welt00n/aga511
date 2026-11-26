import os
import socket
import traceback
from datetime import datetime

from lab import build, files, paths, run_index, run_page


STAMP = "%Y-%m-%d_%H-%M-%S"
COMMAND = []


def now():
    return datetime.now().isoformat(timespec="seconds")


def remember_command(argv):
    COMMAND[:] = ["python", "main.py", *argv]


def machine_of(summary):
    name = summary["PROCESSOR_NAME"].replace("_", " ")
    if summary["PROCESSOR"] == "GPU":
        return f"{name} (cc {summary['COMPUTE_CAPABILITY']}, {summary['COMPUTE_UNITS_TOTAL']} SMs)"
    return f"{name} (the sequential reference)"


class Run:
    def __init__(self, kind, label, asked, folder=None):
        self.folder = folder or os.path.join(paths.RUNS_FOLDER, kind, datetime.now().strftime(STAMP) + "-" + label)
        self.record_path = os.path.join(self.folder, "run.json")
        self.record = files.read_json(self.record_path) if folder else {
            "kind": kind, "label": label, "command": COMMAND, "asked": asked, "code_hash": build.code_hash(),
            "host": socket.gethostname(), "machine": [], "started": now(), "finished": None,
            "status": "running", "passed": None, "headline": None}

    @classmethod
    def reopen(cls, folder):
        return cls(None, None, None, os.path.abspath(folder))

    def __enter__(self):
        os.makedirs(self.folder, exist_ok=True)
        self.record.update(status="running", finished=None)
        files.save_json(self.record, self.record_path)
        return self

    def __exit__(self, kind, error, trace):
        if error is None:
            return False
        stopped = isinstance(error, KeyboardInterrupt)
        self.record.update(status="interrupted" if stopped else "failed", finished=now(),
                           headline=self.record["headline"] or ("interrupted" if stopped else f"failed: {error}"))
        files.save_json(self.record, self.record_path)
        details = [] if stopped else ["```", traceback.format_exc().rstrip(), "```"]
        files.save_text(run_page.summary_lines(self.record, details, [], self.folder), os.path.join(self.folder,
                                                                                                    "summary.md"))
        run_index.write_index()
        return False

    def path(self, *parts):
        return os.path.join(self.folder, *parts)

    def add_machine(self, summary):
        machine = machine_of(summary)
        if machine not in self.record["machine"]:
            self.record["machine"].append(machine)

    def finish(self, headline, results, figures=(), passed=None):
        self.record.update(status="done", finished=now(), headline=headline,
                           passed=None if passed is None else bool(passed))
        files.save_json(self.record, self.record_path)
        files.save_text(run_page.summary_lines(self.record, results, figures, self.folder), self.path("summary.md"))
        run_index.write_index()
        print(f"\n{headline}\n  {os.path.relpath(self.path('summary.md'), paths.EP4_FOLDER)}")
