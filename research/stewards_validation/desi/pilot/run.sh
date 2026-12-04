#!/bin/sh
set -eu
cd "$(dirname "$0")"
base=https://data.desi.lbl.gov/public/dr1/survey/catalogs/dr1/mocks/EZmock/dark/v1/mock1
while read -r digest filename; do
    if [ ! -f "$filename" ]; then
        curl -fLsS --retry 2 "$base/$filename" -o "$filename.partial"
        mv "$filename.partial" "$filename"
    fi
done < SHA256SUMS
.venv/bin/python analyze.py
