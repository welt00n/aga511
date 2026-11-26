import json
import os
import sys

import common
from lab import occupancy

MEASUREMENTS = os.path.join(common.EP4_FOLDER, "runs", "measure")
FOLDERS = ["2026-11-22_20-25-24-Welton-all", "2026-11-23_16-18-11-pituna-all"]
DERIVED = ("warps_allowed_by_registers", "threads_per_sm", "occupancy_at_most")


def with_the_rule_of_today(recorded):
    fixed = json.loads(json.dumps(recorded))
    for row in fixed["rows"].values():
        for each in row:
            each["warps_allowed_by_registers"] = occupancy.warps_allowed_by_registers(each["registers"],
                                                                                      fixed["device"])
    for name, row in fixed["this_gpu"].items():
        fixed["this_gpu"][name] = occupancy.occupancy_row(row["registers"], row["spill_bytes"], fixed["device"])
    for target in fixed["targets"]:
        for name, row in target["precisions"].items():
            target["precisions"][name] = occupancy.occupancy_row(row["registers"], row["spill_bytes"], target["device"])
    return fixed


def changes(before, after, path=""):
    if isinstance(before, dict):
        for key in before:
            yield from changes(before[key], after[key], f"{path}.{key}")
    elif isinstance(before, list):
        for index, (one, other) in enumerate(zip(before, after)):
            yield from changes(one, other, f"{path}[{index}]")
    elif before != after:
        yield path, before, after


def check(folder, write):
    path = os.path.join(MEASUREMENTS, folder, "parts", "occupancy.json")
    occupancy = json.load(open(path))
    fixed = with_the_rule_of_today(occupancy)
    found = list(changes(occupancy, fixed))
    print(f"\n{folder} ({occupancy['device']['NAME']}): {len(found)} values the rule of 2026-11-23 changes")
    for where, before, after in found:
        print(f"   {where}: {before} → {after}")
    unexpected = [where for where, *_ in found if not where.endswith(DERIVED)]
    if unexpected:
        print(f"   NOT WRITTEN: values other than {DERIVED} would change: {unexpected}")
    elif write and found:
        with open(path, "w") as file:
            json.dump(fixed, file, indent=2)
        print(f"   written: {path}")
    return fixed


with common.recorded(__file__):
    print("Both measurements were analysed before the occupancy rule was corrected (2026-11-23: a warp's registers")
    print("come from one of 4 quarters of the register file). Their parts/occupancy.json keep the old rule's warps.")
    print("Here the rule of today is applied to the registers they recorded, with each GPU's recorded limits.")
    print("Only the fields derived from the rule may change: " + ", ".join(DERIVED) + ".")
    for each in FOLDERS:
        check(each, "--write" in sys.argv)
