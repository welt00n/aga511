import os


def verdict(record):
    return {True: "passed", False: "FAILED"}.get(record["passed"], record["status"])


def asked_rows(asked):
    return [f"| {key} | {value} |" for key, value in asked.items() if value is not None]


def file_list(folder):
    names = sorted(os.listdir(folder))
    return [f"- [`{name}/`]({name}/)" if os.path.isdir(os.path.join(folder, name)) else f"- [`{name}`]({name})"
            for name in names if not name.endswith(".partial")]


def summary_lines(record, results, figures, folder):
    machine = "; ".join(record["machine"]) or record["host"]
    lines = [f"# {record['kind'].capitalize()}: {record['label']}", "",
             f"{record['started']} · {machine} · code `{record['code_hash']}` · {verdict(record)}", "",
             f"**{record['headline']}**", "", f"`{' '.join(record['command'])}`", "",
             "## What was asked", "", "| option | value |", "|---|---|", *asked_rows(record["asked"]), "",
             "## Results", "", *results]
    if figures:
        lines += ["", "## Figures", ""] + [f"![{os.path.basename(path)}]({path})" for path in figures]
    return lines + ["", "## Files", "", *file_list(folder)]
