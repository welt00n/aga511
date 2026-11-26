#!/bin/bash
# The GPU kernel before and after a refactor: gpu/gpu.cu (the one translation unit that holds trace_photons) compiled
# from git HEAD and from the working tree, in FP64 and FP32, and the kernel's SASS compared with its encodings
# (the instructions and the scheduling bits). The same SASS means the same kernel, so the same images and speed.
set -e
EP4=$(cd "$(dirname "$0")/.." && pwd)
PYTHON=${PYTHON:-$HOME/miniconda3/envs/aga511/bin/python}
NVCC=$(cd "$EP4" && $PYTHON -c "from lab import build; print(build.NVCC)")
CUOBJDUMP=$(dirname "$NVCC")/cuobjdump
WORK=/tmp/refactor_kernel
rm -rf "$WORK" && mkdir -p "$WORK/head"
(cd "$EP4/.." && git archive HEAD EP4/engine | tar -x -C "$WORK/head")

kernel_sass() {
    (cd "$1" && $NVCC -O2 -std=c++17 -I. -arch=native $2 -cubin gpu/gpu.cu -o "$3.cubin")
    $CUOBJDUMP -sass "$3.cubin" | awk '/Function : .*trace_photons/{on=1} on&&/Function : / && !/trace_photons/{on=0} on' > "$3"
}

for precision in 64 32; do
    flag=$([ $precision = 32 ] && echo -DSTAR_FP32 || true)
    kernel_sass "$WORK/head/EP4/engine" "$flag" "$WORK/head_fp$precision.sass"
    kernel_sass "$EP4/engine" "$flag" "$WORK/now_fp$precision.sass"
    lines=$(wc -l < "$WORK/head_fp$precision.sass")
    if cmp -s "$WORK/head_fp$precision.sass" "$WORK/now_fp$precision.sass"; then
        echo "FP$precision: trace_photons identical to git HEAD ($lines lines of SASS, encodings included)"
    else
        echo "FP$precision: trace_photons DIFFERS from git HEAD"
        diff "$WORK/head_fp$precision.sass" "$WORK/now_fp$precision.sass" | head -20
    fi
done
