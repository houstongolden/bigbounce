#!/bin/bash
set -euo pipefail
lab="$HOME/Code/science-stewards"
source_dir="$HOME/Code/bigbounce-wt-stewards-validation/research/stewards_validation/desi"
setup="$lab/desi-latitude/fit-dev"
cd "$setup"
source ./build-env.sh
cd "$lab/desi-direct-pair"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
export PYTHONPATH="$lab/desi-fog-bridge:$lab/desi-direct-pair:$lab/desi-angular-continuum:$lab/desi-shell-average:$lab/desi-interlaced-injection:$lab/desi-interlaced-los:$lab/desi-mesh-origin:$lab/desi-mesh-resolution/precision-confirmation:$source_dir/cross-tracer-intake:$source_dir/fit-dev:$lab/desi-tagged-lattice"
for manifest in frozen profile-frozen radial-reference-frozen radial-profile-frozen radial-reference-results band-frozen input-p2-control-frozen input-p2-frozen input-p2-sightline-frozen input-p2-control-results output-p2-sightline-frozen kaiser-frozen kaiser-cutoff-frozen kaiser-mesh-frozen kaiser-monopole-frozen observable-geometry-frozen; do
  shasum -a 256 -c "$manifest.sha256"
done
(cd "$lab/desi-angular-continuum" && shasum -a 256 -c frozen.sha256)
(cd "$lab/desi-fog-bridge" && shasum -a 256 -c preflight.sha256)
(cd "$lab/desi-cross-mean" && shasum -a 256 -c preflight.sha256)
export PYTHONPATH="$lab/desi-cross-mean:$PYTHONPATH"
cd "$lab/desi-radial-projection"
shasum -a 256 -c preflight.sha256
/usr/bin/time -p "$setup/.venv/bin/python" project_radial.py \
  "$lab/desi-custody-audit/released-lrg-mock1" "$lab/desi-angular-continuum/angular96.json" \
  "$lab/desi-direct-pair" "$lab/desi-fog-bridge" "$lab/desi-cross-mean" "$1"
