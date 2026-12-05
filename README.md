# AGA0511: Computational Methods in Astronomy (IAG/USP, 2026)

> **Em português:** o EP4, a estrela com manchas na GPU, está explicado no TCD, [`tcd/tcd.pdf`](tcd/tcd.pdf); a entrada do código é [`EP4/LEIA-ME.md`](EP4/LEIA-ME.md), e ele roda no Google Colab com um clique: [`EP4/colab.ipynb`](https://colab.research.google.com/github/welt00n/aga511/blob/main/EP4/colab.ipynb).

Welton's projects for the course. The last one, EP4, redoes EP2's spotted star in CUDA: the same Monte Carlo engine on the CPU and on the GPU, checked bit for bit, and measured on two GPUs (an RTX 5070 Laptop and IAG's A30).

## EP4: the spotted star on the GPU

| | |
|---|---|
| **Run it on Colab** | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/welt00n/aga511/blob/main/EP4/colab.ipynb): clones EP4, builds the engine, runs the checks and makes a small star, in a few minutes on a free GPU |
| **The TCD** (Portuguese) | [`tcd/tcd.pdf`](tcd/tcd.pdf): the physics, the sequential and the CUDA implementations, and every analysis, each number with the command it comes from |
| **The code** | [`EP4/`](EP4): [`LEIA-ME.md`](EP4/LEIA-ME.md) (Portuguese) and [`README.md`](EP4/README.md); the map of every file is [`docs/code_guide.md`](docs/code_guide.md) |
| **The research** | [`EP4/research/`](EP4/research): one script per question, with its result; the register is [`docs/research.md`](docs/research.md) |
| **The talks** (Portuguese) | [`cuda_class/pdf/`](https://github.com/welt00n/aga511/tree/main/cuda_class/pdf): the class of 2026-11-24 (CUDA fundamentals and EP3) and the EP4 talk of 2026-12-01; the decks themselves are in [`cuda_class/deck/`](https://github.com/welt00n/aga511/tree/main/cuda_class/deck) |

On a machine with an NVIDIA GPU and the CUDA Toolkit, in `EP4/` (the conda environment is [`EP4/environment.yml`](EP4/environment.yml)):

```
python main.py test            # does it work here? (~1 min)
python main.py make --snr 10   # the star's images and videos, N set by the signal-to-noise ratio
python main.py measure         # every measurement on this machine, with its report
```

## The other projects

| | |
|---|---|
| [`EP1/`](https://github.com/welt00n/aga511/tree/main/EP1) | Buffon's needle: a Monte Carlo estimate of π |
| [`EP2/`](https://github.com/welt00n/aga511/tree/main/EP2) | the spotted star, sequential, in C: the model EP4 starts from (the report: [`EP2/docs/`](https://github.com/welt00n/aga511/tree/main/EP2/docs)) |
| [`EP3/`](https://github.com/welt00n/aga511/tree/main/EP3) | EP1's needle in CUDA, with Amdahl's law measured over the SMs ([`README.md`](https://github.com/welt00n/aga511/blob/main/EP3/README.md)) |
| [`docs/`](docs) | the working notes: the plan and log ([`roadmap.md`](docs/roadmap.md)), the research register, the code guide |
