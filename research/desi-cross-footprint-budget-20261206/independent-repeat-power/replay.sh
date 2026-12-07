#!/usr/bin/env bash
set -euo pipefail
here="$(cd -- "$(dirname -- "$0")" && pwd)"
if [ "$#" -ne 3 ]; then
  printf 'Usage: %s BIGBOUNCE_REPO PYTHON EMPTY_REPLAY_DIRECTORY\n' "$0" >&2
  exit 2
fi
repo="$1"
runtime="$2"
output="$3"
source_commit=54d70951aae9e07f61e922402093789578366b86
archive=research/desi-cross-footprint-budget-20261206/paired-prefix-futility
mkdir -- "$output"
git -C "$repo" ls-tree --full-tree -r --name-only "$source_commit" "$archive/" |
  awk -F / '$NF ~ /(raw-(NGC|SGC)|(NGC|SGC)-gates)\.json$/ {print}' |
  while IFS= read -r path; do
    trial="${path%/*}"
    destination="$output/${trial##*/}/${path##*/}"
    mkdir -p -- "$(dirname -- "$destination")"
    test ! -e "$destination"
    git -C "$repo" show "$source_commit:$path" > "$destination"
  done
"$runtime" "$here/calculate.py" "$output" > "$output/result.json"
cmp "$here/result.json" "$output/result.json"
printf 'Archived DESI power result reproduced byte for byte.\n'
