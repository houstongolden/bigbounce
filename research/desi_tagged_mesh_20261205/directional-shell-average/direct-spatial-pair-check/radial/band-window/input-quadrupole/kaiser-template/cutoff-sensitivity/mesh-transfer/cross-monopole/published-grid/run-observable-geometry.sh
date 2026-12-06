#!/bin/bash
set -euo pipefail
lab="$HOME/Code/science-stewards"
lane="$lab/desi-direct-pair"
source_dir="$HOME/Code/bigbounce-wt-stewards-validation/research/stewards_validation/desi"
setup="$lab/desi-latitude/fit-dev"
cd "$setup"
source ./build-env.sh
cd "$lane"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
export PYTHONPATH="$lab/desi-angular-continuum:$lab/desi-shell-average:$lab/desi-interlaced-injection:$lab/desi-interlaced-los:$lab/desi-mesh-origin:$lab/desi-mesh-resolution/precision-confirmation:$source_dir/cross-tracer-intake:$source_dir/fit-dev:$lab/desi-tagged-lattice"
shasum -a 256 -c frozen.sha256
shasum -a 256 -c profile-frozen.sha256
(cd "$lab/desi-angular-continuum" && shasum -a 256 -c frozen.sha256)
shasum -a 256 -c radial-reference-frozen.sha256
shasum -a 256 -c radial-profile-frozen.sha256
shasum -a 256 -c radial-reference-results.sha256
shasum -a 256 -c band-frozen.sha256
shasum -a 256 -c input-p2-control-frozen.sha256
shasum -a 256 -c input-p2-frozen.sha256
shasum -a 256 -c input-p2-sightline-frozen.sha256
shasum -a 256 -c input-p2-control-results.sha256
shasum -a 256 -c output-p2-sightline-frozen.sha256
shasum -a 256 -c kaiser-frozen.sha256
shasum -a 256 -c kaiser-cutoff-frozen.sha256
shasum -a 256 -c kaiser-mesh-frozen.sha256
shasum -a 256 -c kaiser-monopole-frozen.sha256
shasum -a 256 -c observable-geometry-frozen.sha256
/usr/bin/time -p "$setup/.venv/bin/python" observable_geometry.py \
  "$lab/desi-custody-audit/released-lrg-mock1" "$lab/desi-angular-continuum/angular96.json" "$lane" "$1"
