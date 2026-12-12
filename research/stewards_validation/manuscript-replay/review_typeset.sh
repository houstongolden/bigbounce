#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
unset TEXINPUTS BIBINPUTS BSTINPUTS TEXMFOUTPUT
export SOURCE_DATE_EPOCH=1797062400 FORCE_SOURCE_DATE=1 TEXMFHOME="$PWD/typeset/empty"
mkdir typeset
for paper in axial-readout cubic-exterior; do
    mkdir "typeset/$paper"
    tar -xzf "papers/$paper-source.tar.gz" -C "typeset/$paper"
    (
        cd "typeset/$paper"
        for pass in 1 2 3; do
            pdflatex -no-shell-escape -halt-on-error -interaction=nonstopmode main.tex > "pass$pass.log"
        done
        if grep -E 'Overfull|undefined|multiply defined|Token not allowed' main.log; then exit 1; fi
        cp main.bbl packaged.bbl
        bibtex main > bibliography.log
        cmp packaged.bbl main.bbl
        cmp main.pdf "../../papers/$paper.pdf"
        echo "PASS $paper bibliography and PDF"
    )
done
