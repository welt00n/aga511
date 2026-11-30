"""Writes templates/: pandoc's own LaTeX template, with two partials changed so the PDF builds from the TeX files tectonic
already has (no bookmark, xurl or microtype). Run once, with the project's Python, when pandoc changes."""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATES = os.path.join(HERE, "templates")
PANDOC = os.path.join(sys.prefix, "bin", "pandoc")
CHANGES = {
    "after-header-includes.latex": [("\\usepackage{bookmark}", "\\usepackage{hyperref}"),
                                    ("\\IfFileExists{xurl.sty}{\\usepackage{xurl}}{} % add URL line breaks if available", "")],
    "font-settings.latex": [("\\IfFileExists{microtype.sty}{% use microtype if available",
                             "\\IfFileExists{no-microtype-here.sty}{% microtype is not in tectonic's cache")],
}


def default(name):
    arguments = ["-D", "latex"] if name == "template.latex" else ["--print-default-data-file", f"templates/{name}"]
    return subprocess.run([PANDOC, *arguments], capture_output=True, text=True, check=True).stdout


def write(name, text):
    with open(os.path.join(TEMPLATES, name), "w") as file:
        file.write(text)


if __name__ == "__main__":
    os.makedirs(TEMPLATES, exist_ok=True)
    write("template.latex", default("template.latex"))
    for name, replacements in CHANGES.items():
        text = default(name)
        for old, new in replacements:
            if old not in text:
                raise SystemExit(f"{name}: '{old}' not found; pandoc's template changed")
            text = text.replace(old, new)
        write(name, text)
    print(f"templates/: template.latex and {', '.join(CHANGES)}")
