#!/bin/bash
set -euo pipefail
out=${1:?supply a new build directory}
mkdir "$out"
sed -e '/^int main()/,$d' \
    -e '/^bool step(I t/i\
bool angular_guard();
' -e 's/^        if(ok)break;/        if(ok){if(!angular_guard())return false;break;}/' \
    ../axial-expansion-bracket/mpfr_check.cpp > "$out/check.cpp"
grep -Fq 'if(!angular_guard())return false;' "$out/check.cpp"
cat expansion_guard.cpp >> "$out/check.cpp"
c++ -std=c++17 -O3 "$out/check.cpp" $(pkg-config --cflags --libs mpfr) \
    -I"$(brew --prefix gmp)/include" -L"$(brew --prefix gmp)/lib" -o "$out/check"
"$out/check"
