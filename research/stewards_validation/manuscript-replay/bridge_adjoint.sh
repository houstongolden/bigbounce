#!/bin/bash
set -euo pipefail
out=${1:?supply fresh directory}
mkdir "$out"
path0=research/stewards_validation/bianchi-dhost-axial
ref=219f8ab74431bd48f064563f0faeb42e515a1984
git -C "$(git rev-parse --show-toplevel)" archive "$ref" "$path0" | tar -x -C "$out"
python -B -W error bridge_adjoint.py "$out/$path0" "${@:2}"
