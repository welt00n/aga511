#!/bin/bash
# The outputs a refactor must not change, saved before it and again after: `bash refactor_golden.sh before`,
# then `bash refactor_golden.sh after` and `python refactor_golden_diff.py`. Writes only under /tmp/refactor_golden.
set -e
STAGE=${1:?before or after}
PYTHON=${PYTHON:-$HOME/miniconda3/envs/aga511/bin/python}
EP4=$(cd "$(dirname "$0")/.." && pwd)
OUT=/tmp/refactor_golden/$STAGE
LAPTOP=$EP4/runs/measure/2026-11-22_20-25-24-Welton-all
A30=$EP4/runs/measure/2026-11-23_16-18-11-pituna-all
rm -rf "$OUT" && mkdir -p "$OUT"
cd "$EP4"

echo "=== the four binaries: a fixed image, the counts, the registers"
(cd research && $PYTHON bit_for_bit_reference.py compare > "$OUT/bit_for_bit.txt" 2>&1 || true)
cp engine/build/*.report "$OUT/" 2>/dev/null || true

echo "=== the analysis of the laptop's measurement, from its saved runs"
cp -a "$LAPTOP" "$OUT/laptop"
$PYTHON main.py measure --continue "$OUT/laptop" --yes > "$OUT/measure_continue.txt" 2>&1

echo "=== the comparison of both measurements"
before=$(ls runs/compare)
$PYTHON main.py compare "$LAPTOP" "$A30" > "$OUT/compare.txt" 2>&1
new=$(comm -13 <(echo "$before") <(ls runs/compare))
mv "runs/compare/$new" "$OUT/compare"
git checkout -- runs/index.md

echo "=== what each product would run"
$PYTHON main.py --help > "$OUT/help.txt" 2>&1
for product in test make measure compare runs build; do $PYTHON main.py $product --help > "$OUT/help_$product.txt" 2>&1 || true; done
$PYTHON main.py test --plan > "$OUT/plan_test.txt" 2>&1
$PYTHON main.py measure --plan > "$OUT/plan_measure.txt" 2>&1
$PYTHON main.py measure --parts scaling --plan > "$OUT/plan_measure_scaling.txt" 2>&1
$PYTHON main.py make --size 2048 --snr 10 --observers 1.5708,1.0472,0.5236,0 --plan > "$OUT/plan_make.txt" 2>&1
$PYTHON main.py make --ladder 1e9:1e11 --plan > "$OUT/plan_ladder.txt" 2>&1
$PYTHON main.py runs > "$OUT/runs.txt" 2>&1
git status --short runs > "$OUT/git_status_runs.txt"
echo "saved in $OUT"
