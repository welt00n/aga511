#!/bin/bash
# Makes the figures the deck shows and cuts one rotation out of each looped video (the browser loops it). The charts
# of part 5 are drawn in Portuguese by tcd/make_figures.py, the same as the TCD's, from the measurements' own files; the
# rest are copied from EP4's runs.
set -e
cd "$(dirname "$0")"
ROOT=../..
MEASURE=$ROOT/EP4/runs/measure/2026-11-22_20-25-24-Welton-all
SHOW=$ROOT/EP4/runs/make/2026-11-22_20-07-02-1024-f300-gpu32-snr10
LADDER=$ROOT/EP4/runs/make/2026-11-23_04-02-09-ladder-1024-f300-gpu32-n1e09-n1e13
STAR_2K=$ROOT/EP4/runs/make/2026-11-23_02-19-28-2048-f300-gpu32-snr10
EP2_CHECK=$ROOT/EP4/runs/checks/2026-11-22_11-29-37-ep2-cpu64
PYTHON=${PYTHON:-$HOME/miniconda3/envs/aga511/bin/python}
FFMPEG=${FFMPEG:-$HOME/miniconda3/envs/aga511/bin/ffmpeg}
ONE_ROTATION=300
mkdir -p figures videos
$PYTHON $ROOT/tcd/make_figures.py
cp $MEASURE/validation/independent-gpu64/comparison.png figures/independent_comparison.png
cp $EP2_CHECK/comparison.png figures/ep2_comparison.png
cp $ROOT/EP4/research/results/philox_streams/philox_streams.png figures/philox_streams.png
$FFMPEG -y -loglevel error -i $STAR_2K/observer_mu0071_i1.0411_frame_0.png -q:v 2 figures/star_2k_60deg.jpg
one_rotation() {
    $FFMPEG -y -loglevel error -i "$1" -frames:v $ONE_ROTATION -c copy -an -movflags +faststart "$2"
}
one_rotation $SHOW/observers_around.mp4 videos/observers_around.mp4
one_rotation $SHOW/observers_grid.mp4 videos/observers_grid.mp4
one_rotation $LADDER/snr_ladder.mp4 videos/snr_ladder.mp4
echo "figures: $(du -sh figures | cut -f1), videos: $(du -sh videos | cut -f1)"
