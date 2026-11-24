# The A30 at IAG: checklist (2026-11-23)

## Before leaving home
- [ ] Push (Terminal tab "git push": Ctrl+C, ↑, Enter, sign in as **welt00n**). If it fails, the backup is `~/aga511-code.tar.gz` (170 MB, commit 713ed5e) in WSL.
- [ ] Laptop charger.

## At IAG (on its network)
1. Log in, and change the shared password right away:
   ```
   ssh AGA0511_welton@pituna.iag.usp.br
   passwd
   ```
2. Look around (GPU free? CUDA, git, conda? disk?):
   ```
   nvidia-smi && which nvcc git conda; df -h /dados
   ```
3. Get the code, in your home (`/dados/AGA0511_welton`):
   ```
   git clone https://github.com/welt00n/aga511 && cd aga511/EP4
   ```
   If the push didn't happen, from the laptop instead:
   ```
   scp ~/aga511-code.tar.gz AGA0511_welton@pituna.iag.usp.br:/dados/AGA0511_welton/
   ```
   and on pituna: `mkdir aga511 && tar -xzf aga511-code.tar.gz -C aga511 && cd aga511/EP4`
4. The environment (conda-forge only):
   ```
   conda env create -f environment.yml && conda activate aga511
   ```
   No conda? Install Miniforge in your home (no root needed).
5. Run everything, safe from a dropped connection:
   ```
   tmux new -s a30 'bash run_a30.sh'
   ```
   - Detach: Ctrl+B, then D. Come back: `tmux attach -t a30`.
   - Short on time: `REPEATS=1 bash run_a30.sh`. No space for 20 GB: `SKIP_2K=1 bash run_a30.sh`.
   - The measure's plan prints its predicted time first: read it.
   - `nvcc` not found: `ls -d /usr/local/cuda*`, then `export CUDA_HOME=/usr/local/cuda-XX` and run again.
6. Bring back (from the laptop, still on IAG's network) the folders `run_a30.sh` prints at the end:
   ```
   scp -r AGA0511_welton@pituna.iag.usp.br:/dados/AGA0511_welton/aga511/EP4/runs/measure/<folder> ~/aga511/EP4/runs/measure/
   scp -r AGA0511_welton@pituna.iag.usp.br:/dados/AGA0511_welton/aga511/EP4/runs/make/<folder> ~/aga511/EP4/runs/make/
   scp AGA0511_welton@pituna.iag.usp.br:/dados/AGA0511_welton/aga511/EP4/runs/a30_*.log ~/aga511/EP4/runs/
   ```

## Worth noting while there (for the class)
- The launch line `run_a30.sh` prints (registers, warps, occupancy on the A30).
- `nvidia-smi`: other users on the GPU? Then the times are skewed (the measure warns).
- How long the measure and the 2k image took.
