#!/bin/bash
set -euo pipefail
# Keep the original verification harness intact and substitute the guard source.
grep -Fq 'cat angle_mpfr.cpp' angle_mpfr.sh
sed 's/cat angle_mpfr.cpp/cat region_mpfr.cpp/' angle_mpfr.sh | bash -s -- "${1:?supply a new build directory}"
