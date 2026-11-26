#!/bin/bash
# The make product before and after a refactor: a small image and a small SNR ladder, made by the committed code
# (git HEAD, in /tmp) and by the working tree; every picture and video compared byte for byte, every record
# without its code hash, times and timestamp.
set -e
PYTHON=${PYTHON:-$HOME/miniconda3/envs/aga511/bin/python}
EP4=$(cd "$(dirname "$0")/.." && pwd)
HEAD_TREE=/tmp/refactor_make/head
rm -rf /tmp/refactor_make && mkdir -p "$HEAD_TREE"
(cd "$EP4/.." && git archive HEAD EP4/lab EP4/main.py EP4/engine EP4/runs/speeds.json | tar -x -C "$HEAD_TREE")

make_both() {
    for tree in "$HEAD_TREE/EP4" "$EP4"; do
        (cd "$tree" && $PYTHON main.py make "$@" --yes > /dev/null 2>&1)
    done
}

newest() { ls -dt "$1"/runs/make/*/ | head -1; }

VOLATILE='^\(CODE_HASH\|FINISHED\|MEMORY_FREE\|[A-Z_]*_TIME\)='

same_file() {
    case "$1" in
        *.record) diff -q <(grep -v "$VOLATILE" "$1") <(grep -v "$VOLATILE" "$2") > /dev/null ;;
        *) cmp -s "$1" "$2" ;;
    esac
}

compare_newest() {
    before=$(newest "$HEAD_TREE/EP4"); after=$(newest "$EP4")
    same=0; different=0
    while read -r file; do
        if same_file "$before/$file" "$after/$file"; then same=$((same + 1)); else different=$((different + 1)); echo "  differs: $file"; fi
    done < <(cd "$before" && find . -type f \( -name '*.mp4' -o -name '*.png' -o -name '*.record' \) | sort)
    echo "$1: $same files identical, $different different"
    rm -rf "$after"
}

make_both --size 256 --frames 60 --snr 3 --observers 1.5708,0.5236
compare_newest "make 256²"
make_both --ladder 1e8:1e9 --size 256 --frames 60
compare_newest "ladder 1e8–1e9"
(cd "$EP4/.." && git checkout -- EP4/runs/index.md)
