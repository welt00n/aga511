"""Prints the class's decks to PDF, to hand in, with Edge headless (run in WSL: python3 make_pdfs.py). Writes pdf/:
  aula_2026-11-24_introducao_fundamentos_ep3.pdf: the first class as presented (deck_old): the opening, the
      Introdução, the Fundamentos and EP3, Buffon's needle (EP4 and the Conclusão were left for the second class);
  aula_2026-12-01_ep4_completa.pdf: the EP4 talk, every slide (deck/aula_completa.html);
  aula_2026-12-01_ep4_30min.pdf: the EP4 talk as given in 30 minutes, with its extras (deck/aula.html, without the
      slides kept after "Fora dos 30 minutos").
Each slide is one page, with every click's step shown; a video is shown as its first frame. The decks are printed
from a temporary copy (_print.html, removed afterwards), so the decks themselves are not changed. Edge reads them
from a local web server on this folder: first run, in cuda_class/, python3 -m http.server 8792 --bind 127.0.0.1
(the "decks" entry of .claude/launch.json)."""
import os
import re
import shutil
import subprocess
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(HERE, "pdf")
EDGE = "/mnt/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"
SERVER = "http://localhost:8792"
FRAMES = {  # the first frame of each video, from the runs of 2026-11-30 (the same images, labels in Portuguese)
    "observers_around": "EP4/runs/make/2026-11-30_17-16-11-1024-f300-gpu32-snr10/observers_around_frame_0.png",
    "observers_grid": "EP4/runs/make/2026-11-30_17-16-11-1024-f300-gpu32-snr10/observers_grid_frame_0.png",
    "snr_ladder": "EP4/runs/make/2026-11-30_17-34-50-ladder-1024-f300-gpu32-n1e09-n1e13/snr_ladder_frame_0.png",
}
BOTTOM = "\n</div>\n</div>\n\n<script"
PRINTS = [
    ("deck_old", "aula.html", "<!-- ================================ 21_ep4 -->",
     "aula_2026-11-24_introducao_fundamentos_ep3.pdf"),
    ("deck", "aula_completa.html", None, "aula_2026-12-01_ep4_completa.pdf"),
    ("deck", "aula.html", '<section><p class="statement">Fora dos 30 minutos', "aula_2026-12-01_ep4_30min.pdf"),
]


def windows(path):
    return subprocess.run(["wslpath", "-w", path], capture_output=True, text=True, check=True).stdout.strip()


def print_copy(html, cut_at):
    """The deck's page for printing: the slides up to cut_at, videos as their first frame, one page per slide."""
    if cut_at:
        html = html[:html.index(cut_at)] + html[html.rindex(BOTTOM):]
    html = re.sub(r'<video([^>]*?)src="videos/(\w+)\.mp4"></video>', r'<img\1src="figures/frame_\2.png" alt="">', html)
    if "<video" in html:
        raise SystemExit("a video is left in the print copy")
    return html.replace("Reveal.initialize({", "Reveal.initialize({\n    pdfSeparateFragments: false,\n"
                                               "    pdfMaxPagesPerSlide: 1,", 1)


def server_is_up():
    try:
        urllib.request.urlopen(f"{SERVER}/deck/aula.html", timeout=5).close()
        return True
    except OSError:
        return False


def main():
    if not server_is_up():
        raise SystemExit(f"no server at {SERVER}: run, in cuda_class/, python3 -m http.server 8792 --bind 127.0.0.1")
    os.makedirs(OUT, exist_ok=True)
    for deck, page, cut_at, pdf in PRINTS:
        folder = os.path.join(HERE, deck)
        for name, frame in FRAMES.items():
            shutil.copy(os.path.join(ROOT, frame), os.path.join(folder, "figures", f"frame_{name}.png"))
        with open(os.path.join(folder, page), encoding="utf-8") as file:
            html = print_copy(file.read(), cut_at)
        source = os.path.join(folder, "_print.html")
        with open(source, "w", encoding="utf-8") as file:
            file.write(html)
        target = os.path.join(OUT, pdf)
        if os.path.exists(target):
            os.remove(target)  # so a print that fails leaves no old PDF behind to be mistaken for a new one
        try:
            subprocess.run([EDGE, "--headless", "--disable-gpu", "--no-pdf-header-footer",
                            "--run-all-compositor-stages-before-draw", "--virtual-time-budget=30000",
                            f"--print-to-pdf={windows(target)}", f"{SERVER}/{deck}/_print.html?print-pdf"],
                           capture_output=True, check=True, timeout=300)
        finally:
            os.remove(source)
        if not os.path.exists(target) or os.path.getsize(target) < 100_000:
            raise SystemExit(f"pdf/{pdf} was not printed: is the server at {SERVER} serving cuda_class/?")
        slides = len(re.findall(r"<section", html))
        print(f"pdf/{pdf}: {slides} slides, {os.path.getsize(target) / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
