# The A30 again: Friday 2026-11-27 at IAG

Two results for the class of 2026-12-01 that the session of 2026-11-23 did not give (see [../docs/roadmap.md](../docs/roadmap.md), section 0.1):

1. **The 2048² image on the A30** (slide 41). On 2026-11-23 the run was stopped with Ctrl+C at 24 min, before its photons were done (predicted 30 min).
2. **The A30's whole run** (slides 43 and 44). Its 2.9× measured pituna's shared `/dados` disk: saving 5 GB took 6–35 s depending on the moment, and the runs on 1 and 56 SMs fell in its slowest half hour ([research.md](../docs/research.md), `a30_save_noise.py`). This time the checkout goes on a local disk.

About 2 h 15 min in all: the test ~5 min, the 2k image ~35 min (30 min of photons, then the videos), the scaling part ~1.5 h.

## Before Friday (at home)
- [ ] Commit and push today's work, so pituna gets the same code (the engine is unchanged: code `72b86b63cbf7`, so the results stay comparable).

## At IAG (on its network)
1. Log in and look at the disks:
   ```
   ssh AGA0511_welton@pituna.iag.usp.br
   nvidia-smi && df -hT /dados /tmp
   ```
   Is the GPU free? Is `/tmp` a local disk (type `ext4` or `xfs`, not `nfs`) with at least 30 GB free?
2. **Local disk with room:** a fresh checkout there.
   ```
   mkdir -p /tmp/AGA0511_welton && cd /tmp/AGA0511_welton
   git clone https://github.com/welt00n/aga511 && cd aga511/EP4
   ```
   **No local disk with room:** use the old checkout and say so on the slide.
   ```
   cd /dados/AGA0511_welton/aga511 && git pull && cd EP4
   ```
3. Run it, safe from a dropped connection, and **don't press Ctrl+C in that window**:
   ```
   tmux new -s friday 'bash run_a30_friday.sh'
   ```
   - Detach: Ctrl+B, then D. Come back: `tmux attach -t friday`.
   - Short on time: run the 2k image first and alone (`SKIP_SCALING=1 bash run_a30_friday.sh`), or shorten the scaling part (`REPEATS=1 …`).
   - The log records each step's exit code and the type of disk under `runs/`.
4. Bring back (from the laptop, still on IAG's network) the folders it prints at the end. Leave out the 2k image's videos (4.5 GB); the slides need only its `make.json`, `run.json`, `summary.md`:
   ```
   scp -r AGA0511_welton@pituna.iag.usp.br:<checkout>/EP4/runs/measure/<folder> ~/aga511/EP4/runs/measure/
   mkdir -p ~/aga511/EP4/runs/make/<folder>
   scp AGA0511_welton@pituna.iag.usp.br:<checkout>/EP4/runs/make/<folder>/{make.json,run.json,summary.md} ~/aga511/EP4/runs/make/<folder>/
   scp AGA0511_welton@pituna.iag.usp.br:<checkout>/EP4/runs/a30_friday_*.log ~/aga511/EP4/runs/
   ```
   Here `<checkout>` is `/tmp/AGA0511_welton/aga511` or `/dados/AGA0511_welton/aga511`.

## Back home
- `python main.py compare runs/measure/2026-11-22_20-25-24-Welton-all runs/measure/<friday folder>`, then the slides marked `[sexta]` in the deck (41, 43, 44, the closing table).
