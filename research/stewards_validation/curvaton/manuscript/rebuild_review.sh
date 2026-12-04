#!/bin/sh
# Usage: sh rebuild_review.sh CANONICAL_FIGURE_DIRECTORY NEW_BUILD_DIRECTORY
set -eu
assets=$(cd "$1" && pwd)
root=$(cd "$(dirname "$0")" && pwd)
mkdir "$2"
cd "$2"
cp "$root/a3m-review.tex" main.tex
cp "$assets/pbh_compaction_fnl.png" "$assets/sigw_nhz_from_lab_spectrum_2026_09_04.png" .
cp "$root/../metric-constraints/scalar-paths.png" .
export SOURCE_DATE_EPOCH=1796342400 FORCE_SOURCE_DATE=1
for pass in 1 2; do
    pdflatex -no-shell-escape -interaction=nonstopmode -halt-on-error '\pdftrailerid{}\input{main.tex}' > "pass-$pass.txt"
done
if grep -E '^Overfull|^!|undefined|Rerun to get' main.log; then exit 1; fi
shasum -a 256 main.pdf
