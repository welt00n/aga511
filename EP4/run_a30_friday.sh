#!/bin/bash
# Friday 2026-11-27 at IAG: the two A30 results the class still lacks (A30_friday.md).
#   1. the 2048² image: the run of 2026-11-23 was stopped at 24 min, before its photons were done;
#   2. the scaling part again, from a checkout on a local disk, so the saves measure the GPU's run and not /dados.
# Run it inside tmux, and do not press Ctrl+C in that window:   tmux new -s friday 'bash run_a30_friday.sh'
# REPEATS=1 shortens the scaling part; SKIP_2K=1 or SKIP_SCALING=1 skips one of the two.
cd "$(dirname "$0")"
FORGE=${FORGE:-$HOME/miniforge3}
if [ -f "$FORGE/bin/activate" ]; then
    source "$FORGE/bin/activate" aga511
fi
LOG=runs/a30_friday_$(date +%Y-%m-%d_%H-%M-%S).log
mkdir -p runs
REPEATS=${REPEATS:-3}

step() {
    echo "=== $(date '+%F %T') $*" | tee -a "$LOG"
}

step "the machine, its disks, the code"
{ hostname; nvidia-smi; df -hT . /dados /tmp; git log -1 --oneline; command -v nvcc && nvcc --version | tail -2; } 2>&1 | tee -a "$LOG"

step "test"
python main.py test --yes 2>&1 | tee -a "$LOG"
if ! grep -q "all .* tests passed" "$LOG"; then
    step "test FAILED: stopping (read $LOG)"
    exit 1
fi

if [ -z "$SKIP_2K" ]; then
    step "make 2k"
    python main.py make --size 2048 --snr 10 --observers 1.5708,1.0472,0.5236,0 --yes 2>&1 | tee -a "$LOG"
    step "make 2k exit ${PIPESTATUS[0]}"
fi

if [ -z "$SKIP_SCALING" ]; then
    step "measure scaling (repeats $REPEATS)"
    python main.py measure --parts scaling --repeats "$REPEATS" --yes 2>&1 | tee -a "$LOG"
    step "measure exit ${PIPESTATUS[0]}"
fi

step "done; bring back these folders:"
{ [ -z "$SKIP_SCALING" ] && ls -dt runs/measure/*/ | head -1; [ -z "$SKIP_2K" ] && ls -dt runs/make/*/ | head -1; echo "$LOG"; } 2>/dev/null | tee -a "$LOG"
