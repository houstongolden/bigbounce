#!/bin/sh
set -eu
src=$(cd "$(dirname "$0")" && pwd)
mkdir "$1"
cd "$1"
python3 "$src/table.py" > table.tex
cp "$src/addendum.tex" .
export SOURCE_DATE_EPOCH=1796342400 FORCE_SOURCE_DATE=1
for pass in 1 2; do
 pdflatex -no-shell-escape -interaction=nonstopmode -halt-on-error '\pdftrailerid{}\input{addendum.tex}' > "pass-$pass.log"
done
if grep -E '^Overfull|^!|undefined|Rerun to get' addendum.log; then exit 1; fi
pdfinfo addendum.pdf | grep '^Pages:'
shasum -a 256 addendum.pdf
