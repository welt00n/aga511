"""Packs the EP4 delivery as a zip, from a commit (run in WSL: python3 make_zip.py). Writes entrega/:
  EP4_welton_<commit>.zip, with, under the folder EP4_welton/:
    EP4/                    the code, the lab, the research scripts and their results, the runs the TCD cites, the
                            Colab notebook (EP4/colab.ipynb) and the entry point in Portuguese (EP4/LEIA-ME.md);
    tcd/tcd.pdf             the TCD;
    docs/                   the working notes, in English: among them research.md, the register of the research
                            scripts (TCD, appendix C), and code_guide.md, every file of the engine and the lab (TCD,
                            appendix B); EP4/README.md links the rest;
    README.md               the repository's front page (its links to the other projects go to GitHub).
Only committed files go in (git archive), so the zip is exactly the commit named in its file name; the script stops if
any of these paths has uncommitted changes. The videos (*.mp4) are not in git, so they are not in the zip either:
main.py make makes them again."""
import os
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
PATHS = ["EP4", "tcd/tcd.pdf", "docs", "README.md"]
FOLDER = "EP4_welton"


def git(*args):
    return subprocess.run(["git", "-C", HERE, *args], capture_output=True, text=True, check=True).stdout.strip()


def main():
    changed = git("status", "--porcelain", "--", *PATHS)
    if changed:
        raise SystemExit("uncommitted changes in the delivery; commit them first:\n" + changed)
    commit = git("rev-parse", "--short=7", "HEAD")
    os.makedirs(os.path.join(HERE, "entrega"), exist_ok=True)
    target = os.path.join(HERE, "entrega", f"{FOLDER}_{commit}.zip")
    git("archive", "--format=zip", f"--prefix={FOLDER}/", "-o", target, "HEAD", "--", *PATHS)
    files = git("ls-tree", "-r", "--name-only", "HEAD", "--", *PATHS).splitlines()
    print(f"entrega/{os.path.basename(target)}: {len(files)} files, {os.path.getsize(target) / 1e6:.0f} MB, "
          f"commit {commit}")


if __name__ == "__main__":
    main()
