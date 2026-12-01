"""Builds the TCD from its chapters (NN_name.md, in order) with pandoc: tcd.pdf (through tectonic) and tcd.html.

Run with the project's Python, which finds pandoc and tectonic next to it:
    ~/miniconda3/envs/aga511/bin/python tcd/build_tcd.py
Tectonic only uses the TeX files it already has (--only-cached): nothing is downloaded.
The figures in figures/: the charts and the star images from tcd/make_figures.py, the star diagrams from
cuda_class/deck/make_star_diagrams.py --png tcd/figures, the rest copied from EP4/research/results (philox_streams,
ep2_comparison: the research scripts of the same names)."""
import glob
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.join(sys.prefix, "bin")
CHAPTERS = sorted(glob.glob(os.path.join(HERE, "[0-9][0-9]_*.md")))
METADATA = os.path.join(HERE, "metadata.yaml")
RESOURCES = os.pathsep.join([HERE, os.path.join(HERE, "figures")])
COMMON = ["--from", "markdown+tex_math_dollars", "--number-sections", "--toc", "--resource-path", RESOURCES]


def pandoc(arguments):
    result = subprocess.run([os.path.join(TOOLS, "pandoc"), *COMMON, METADATA, *CHAPTERS, *arguments],
                            cwd=HERE, capture_output=True, text=True)
    if result.returncode != 0:
        raise SystemExit(result.stderr[-3000:])
    return result.stderr


def build_pdf():
    return pandoc(["--template", os.path.join(HERE, "templates", "template.latex"),
                   "--lua-filter", os.path.join(HERE, "templates", "short_captions.lua"),
                   "--pdf-engine", os.path.join(TOOLS, "tectonic"), "--pdf-engine-opt=--only-cached",
                   "-o", os.path.join(HERE, "tcd.pdf")])


def build_html():
    return pandoc(["--standalone", "--math-method=mathjax", "-o", os.path.join(HERE, "tcd.html")])


if __name__ == "__main__":
    for name, build in (("tcd.html", build_html), ("tcd.pdf", build_pdf)):
        warnings = build()
        print(f"{name}: {len(CHAPTERS)} chapters" + (f"\n{warnings.strip()}" if warnings.strip() else ""))
