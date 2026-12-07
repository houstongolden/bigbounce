#!/bin/bash
set -euo pipefail
if [[ $# -ne 1 ]]; then
  printf 'Usage: bash prepare-replay.sh BIGBOUNCE_GIT\n' >&2
  exit 2
fi
repo=$(cd "$1" && pwd)
cd "$(dirname "$0")"
mkdir -p painter/{fit-dev,native,manifest-estimator,radial} archive
native=8f3321b5681581c2b9605762b5b3e25485d751a7
parent=177ff7173168066fa7179f9f1d6ba3eb289d1adc
pilot=c379c411194e6544b091c0e01150f85eb35a3690
design=cbe6f283769dc326fc9fc3c1e3a07ef608bc6c5c
north=32aa3838ddaf7bcce1ec929285ff57698a054096
south=41a56e7d3ec52c41fd1917a7968db55c65143ef2
base=b48ba50858f1313298dba689d9b17187873e09e4
source=research/stewards_validation/desi
design_path=research/desi-radial-allocation-20261206
budget=research/desi-cross-footprint-budget-20261206
git -C "$repo" archive "$native:$source/cross-tracer-intake" | tar -xf - -C painter/native
git -C "$repo" show "$native:$source/fit-dev/catalog_reduction.py" > painter/fit-dev/catalog_reduction.py
git -C "$repo" show "$native:$source/manifest-estimator/mock1.manifest.json" > painter/manifest-estimator/mock1.manifest.json
git -C "$repo" show "$parent:research/desi-placement-mesh-20261206/meshes.json" > painter/meshes.json
git -C "$repo" archive "$parent:research/desi-external-radial-20261206" | tar -xf - -C painter/radial
(cd painter/radial/dr1-v1.5 && shasum -a 256 -c densities.sha256)
git -C "$repo" show "$pilot:research/desi-crossed-radial-seeds-20261206/result.json" > painter/pilot-result.json
git -C "$repo" show "$design:$design_path/allocation.py" > painter/allocation.py
git -C "$repo" show "$design:$design_path/result.json" > painter/design-result.json
git -C "$repo" show "$north:research/desi-radial-ngc-transfer-20261206/result.json" > archive/north-design.json
git -C "$repo" show "$south:research/desi-radial-minimax-20261206/result.json" > archive/south-design.json
git -C "$repo" archive "$base:$budget" design.json design.py reduction.py fresh.py result-NGC.json result-SGC.json | tar -xf - -C archive
shasum -a 256 -c FREEZE.sha256
