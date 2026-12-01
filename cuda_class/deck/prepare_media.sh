#!/bin/bash
# Makes the figures the deck shows and cuts one rotation out of each looped video (the browser loops it). Every text in
# them is Portuguese: the charts of part 5 are drawn by tcd/make_figures.py, the same as the TCD's, from the
# measurements' own files; the two comparisons by research scripts; the videos by `main.py make`.
set -e
cd "$(dirname "$0")"
ROOT=../..
RESULTS=$ROOT/EP4/research/results
SHOW=$ROOT/EP4/runs/make/2026-11-30_17-16-11-1024-f300-gpu32-snr10    # the run of 2026-11-22 again, labels in Portuguese
LADDER=$ROOT/EP4/runs/make/2026-11-30_17-34-50-ladder-1024-f300-gpu32-n1e09-n1e13    # labels in Portuguese
STAR_2K=$ROOT/EP4/runs/make/2026-11-23_02-19-28-2048-f300-gpu32-snr10
PYTHON=${PYTHON:-$HOME/miniconda3/envs/aga511/bin/python}
FFMPEG=${FFMPEG:-$HOME/miniconda3/envs/aga511/bin/ffmpeg}
ONE_ROTATION=300
mkdir -p figures videos
$PYTHON $ROOT/tcd/make_figures.py
cp $RESULTS/independent_comparison/comparison.png figures/independent_comparison.png   # research/independent_comparison.py
cp $RESULTS/ep2_comparison/comparison.png figures/ep2_comparison.png                   # research/ep2_comparison.py
cp $RESULTS/philox_streams/philox_streams.png figures/philox_streams.png
$FFMPEG -y -loglevel error -i $STAR_2K/observer_mu0071_i1.0411_frame_0.png -q:v 2 figures/star_2k_60deg.jpg
one_rotation() {
    $FFMPEG -y -loglevel error -i "$1" -frames:v $ONE_ROTATION -c copy -an -movflags +faststart "$2"
}
one_rotation $SHOW/observers_around.mp4 videos/observers_around.mp4
one_rotation $SHOW/observers_grid.mp4 videos/observers_grid.mp4
one_rotation $LADDER/snr_ladder.mp4 videos/snr_ladder.mp4
echo "figures: $(du -sh figures | cut -f1), videos: $(du -sh videos | cut -f1)"
