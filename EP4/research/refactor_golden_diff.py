import filecmp
import json
import os
import re
import sys

ROOT = "/tmp/refactor_golden"
VARYING = re.compile(r"\d{4}-\d\d-\d\d[T_ ]\d\d[:-]\d\d[:-]\d\d|\d+(\.\d+)? (GB|GiB) free|now \d+ MHz.*|"
                     r"\d+(\.\d+)?e[+-]\d+/s|elapsed.*|real\s.*|\d+\.\d+ s\b|other GPU work.*|[0-9a-f]{12}")
IGNORED = {"run.json", "machine.json", "progress.log", "summary.md", "plan.json", "report.pdf"}


def text_of(path):
    if path.endswith(".ipynb"):
        cells = json.load(open(path))["cells"]
        return "\n".join("".join(cell["source"]) for cell in cells)
    return open(path, errors="replace").read()


def comparable(text):
    return VARYING.sub("·", text.replace("/before/", "/·/").replace("/after/", "/·/"))


def same_text(a, b):
    return comparable(text_of(a)) == comparable(text_of(b))


def compare_folders(before, after):
    problems = []
    for folder, _, files in os.walk(before):
        for name in files:
            old = os.path.join(folder, name)
            new = os.path.join(after, os.path.relpath(old, before))
            relative = os.path.relpath(old, ROOT + "/before")
            if not os.path.exists(new):
                problems.append(f"missing after: {relative}")
            elif name in IGNORED or "/points/" in old or "/validation/" in old:
                continue
            elif name.endswith((".json", ".png")):
                if not filecmp.cmp(old, new, shallow=False):
                    problems.append(f"differs: {relative}")
            elif not same_text(old, new):
                problems.append(f"text differs: {relative}")
    return problems


problems = compare_folders(ROOT + "/before", ROOT + "/after")
for problem in problems:
    print(problem)
print("identical" if not problems else f"{len(problems)} differences")
sys.exit(1 if problems else 0)
