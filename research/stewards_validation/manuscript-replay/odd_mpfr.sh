#!/bin/bash
set -euo pipefail
out=${1:?supply a new build directory}
mkdir "$out"
sed -e '/^int main()/,$d' \
    -e '/^bool step(I t/i\
array<int,3> slopes; void accumulate_rates(I h, array<I,3> tail,const V& box);
' -e '/^    expand(N);/a\
    evaluate(N-1); array<I,3> tail; for(int i=0;i<3;i++)tail[i]=graph[slopes[i]].v[N-1];
' -e '/^    load(t,x);expand(N-1);/a\
    accumulate_rates(h,tail,box);
' ../axial-expansion-bracket/mpfr_check.cpp > "$out/check.cpp"
grep -Fq 'accumulate_rates(h,tail,box);' "$out/check.cpp"
grep -Fq 'evaluate(N-1); array' "$out/check.cpp"
cat odd_mpfr.cpp >> "$out/check.cpp"
c++ -std=c++17 -O3 "$out/check.cpp" $(pkg-config --cflags --libs mpfr) \
    -I"$(brew --prefix gmp)/include" -L"$(brew --prefix gmp)/lib" -o "$out/check"
"$out/check"
