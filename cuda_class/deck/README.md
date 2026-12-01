# The class deck

The slides of the class as a web page (reveal.js), presented from the laptop, with a tablet as the presenter screen and remote. Everything it needs is in this folder; nothing loads from the internet.

This is the deck for the talk of Tuesday 2026-12-01: **EP4 only**, in six parts that follow the chapters of the TCD ([`../../tcd`](../../tcd), outline in [`docs/ep4_plan.md`](../../docs/ep4_plan.md)): Introdução, A estrela, O código sequencial, O código em CUDA, As análises, Conclusão. The full deck of the first class (2026-11-24) is frozen in [`../deck_old`](../deck_old) for reference; it runs the same way.

**Two versions, from the same sources** (`build_deck.py` writes both):
- **`aula.html` and `roteiro.html`: the talk, 30 minutes** (the slot is 20; 30 were asked for). 41 slides, about 22.5 minutes of script, ~28 with clicks and pauses (the tablet's clock plan, `minutos:` in `corte_30.txt`). The 21 slides listed in [`corte_30.txt`](corte_30.txt) leave the talk and come after the Extras, under "Fora dos 30 minutos", for questions (Esc shows every slide).
- **`aula_completa.html` and `roteiro_completo.html`: every slide in its place** (62; 45 minutes of script, ~54 delivered; `PART_MINUTES` in `deck.js`), to hand in with the TCD.

**The PDFs, to hand in:** [`../make_pdfs.py`](../make_pdfs.py) prints this deck's two versions, and the first class's deck (`../deck_old`: the opening, the Introdução, the Fundamentos and EP3), to `../pdf/`, one page per slide with every click's step shown and each video as its first frame. It needs a local web server on `cuda_class/` first: `python3 -m http.server 8792 --bind 127.0.0.1` there (the "decks" entry of `.claude/launch.json`).

Seven slides are kept after "Obrigado", in an Extras section of `parts/60_conclusao.html`, to answer questions; the likely questions and their measured answers are in [`../perguntas.md`](../perguntas.md). The A30's 2048² time is shown as a prediction: that run was interrupted.

## Presenting

1. Turn on the phone's hotspot and connect the laptop and the tablet to it. Don't rely on the room's Wi-Fi: university networks often keep devices from reaching each other.
2. On the laptop, in this folder, with **Windows** Python (not WSL: the tablet can't reach WSL's network):
   ```
   py apresentar.py
   ```
   The first time, Windows asks whether Python may use the network: allow it, or the tablet won't connect.
3. The deck opens in the browser. Press **F** for full screen.
4. On the tablet, open the address the script prints (`http://192.168.….:8765/`), in landscape.

**The tablet** shows, for the current slide:
- **the slide as the room sees it**, a live miniature (the deck itself, read-only: `aula.html?espelho`), with the steps still to come drawn faintly; below it, one dot per click on this slide, filled as they are shown; in landscape, the next slide too;
- **pistas** (cues), big: a few words and numbers to glance at; **roteiro completo**: the full script, one tap away, if you lose the thread;
- the yellow box: **▶ actions**, what to do now (click to reveal, ask the room, wait);
- the part, the title, and "slide n de 33" (the talk, up to "Obrigado"; then "extras");
- the clock: the time left in this part, big, with a bar (green, yellow in the last minute, red and "+m:ss atrasado" when late), and the total below; it starts at the first ▶ (tap it to start or reset);
- buttons: back, next (big), black screen, and **⋯** for the rare ones: text size, back to the start (it asks first), and the help.

It works in landscape and in portrait. The projected deck shows no arrows and no slide number (the PDFs keep the number).

Without the script, `aula.html` also opens directly in the browser; only the tablet is missing (S still opens reveal.js's own speaker view).

**To study before the class:** `roteiro.html`, the 30-minute talk's script, slide by slide, with the cues and the actions, then the scripts of the slides left out; it prints one part per page. `roteiro_completo.html` is the same for the complete deck.

## Keys on the laptop

| key | what it does |
|---|---|
| → / space, ← | next, back (including the steps inside a slide) |
| F | full screen |
| S | reveal.js speaker view |
| Esc | overview of all slides |
| B | black screen |
| `?print-pdf` at the end of the address, then print | the deck as a PDF |

## Editing

The deck is built from parts and notes; don't edit `aula*.html` or `roteiro*.html` by hand.

- `corte_30.txt`: the slides left out of the 30-minute talk, one per line as `part: the start of its title`, and the clock's plan (`minutos:`, one number per part). The build stops if a line matches no slide, or more than one.
- `parts/NN_name.html`: the slides of each part, one `<section>` per slide. A step that appears on a click has `class="fragment"`. The A30 spaces are `<span class="a30">[A30: …]</span>`.
- `notes/NN_name.md`: the notes of the same part, one block per slide, opened by `## <the start of the slide's title>` (`## divisor` for the part's divider). In a block: `• ` cue, `▶ ` action, any other line is the script; `**bold**`.
- Then: `python3 build_deck.py` (rebuilds both versions, and lists any slide without notes).
- The part names and the complete deck's minutes per part are in `deck.js` (`PARTS`, `PART_MINUTES`); the 30-minute plan is in `corte_30.txt`; `build_deck.py` has the names again for the roteiros.
- Math is LaTeX between `\(` and `\)`; the look is in `style.css`.
- The diagrams of part 2 (the star) are drawn by `make_star_diagrams.py` between `<!-- diagram NAME -->` and `<!-- end diagram -->`, each curve from its formula: edit the slides' text by hand, change a diagram in the script, then run it and `build_deck.py`. For the TCD, `python3 make_star_diagrams.py --png ../../tcd/figures` exports the same seven diagrams as PNGs (through Edge, headless).
- The charts of part 5 and the Extras are the TCD's: [`../../tcd/make_figures.py`](../../tcd/make_figures.py) draws them in Portuguese from the measurements' own files and writes them to both `tcd/figures/` and `figures/`. `prepare_media.sh` runs it.

## Files

| file | what it is |
|---|---|
| `parts/`, `notes/` | the sources: slides and notes per part |
| `build_deck.py` | builds the two versions: `aula.html` + `roteiro.html` (30 min) and `aula_completa.html` + `roteiro_completo.html` |
| `corte_30.txt` | the slides left out of the 30-minute talk, and its clock plan |
| `make_star_diagrams.py` | draws part 2's seven diagrams into `parts/20_estrela.html` (`--png DIR`: the same diagrams as PNGs, for the TCD) |
| `aula.html`, `aula_completa.html` | the slides, 30 minutes and complete (built) |
| `roteiro.html`, `roteiro_completo.html` | the script, 30 minutes and complete (built) |
| `guia.html` | the handout: the CUDA guide with our code, four sections |
| `historias.html` | study guide for the Introdução: each story in full, the numbers, the bridge to the next slide, likely questions, what not to claim (from `reports/GPU history fun facts and images.md`) |
| `style.css`, `deck.js` | the look; the agenda, the era strip, the drawn warp slots and SM grid, the parts and their minutes |
| `remote.js` | the deck's side of the remote (only active when served by `apresentar.py`) |
| `tablet.html` | the presenter screen |
| `apresentar.py` | serves the deck and the tablet; Python standard library only |
| `prepare_media.sh` | draws the charts (`tcd/make_figures.py`), copies the other figures from the runs and cuts one rotation out of each video (run in WSL) |
| `lib/` | reveal.js 5.1.0 and KaTeX 0.16.11, from the npm registry |

The videos are git-ignored (`*.mp4`): `prepare_media.sh` rebuilds them from the runs. Bring this whole folder on a USB stick as well.
