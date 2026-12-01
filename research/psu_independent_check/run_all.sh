#!/bin/sh
# Runs the four parts and writes .txt logs + JSON under results/.  Needs python3 with numpy and scipy.
set -e
cd "$(dirname "$0")"
mkdir -p results
for s in s1_linear_map s2_deltaN_second_order s3_inin_raw_adm s4_second_order_map; do
  echo "### $s"
  python3 $s.py | tee results/$s.txt
done
