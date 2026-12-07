"""Exploratory exact paired-difference sign flip for the released South tranche."""
import argparse
from bisect import bisect_right
from fractions import Fraction
import hashlib
import json
from math import lcm
from pathlib import Path

PIN = "0919bd5ff66205b8183303a5aaf1688d323c153b0d928f0363d0a853d5f45370"


def subset_sums(values):
    totals = [0]
    for weight in values:
        totals += [total + weight for total in totals]
    return totals


def exact_p(weights):
    denominator = lcm(*(w.denominator for w in weights))
    integer_weights = [w.numerator * (denominator // w.denominator) for w in weights]
    split = len(weights) // 2
    left, right = subset_sums(integer_weights[:split]), sorted(subset_sums(integer_weights[split:]))
    tail = sum(bisect_right(right, -part) for part in left)
    # Independent direct enumeration has the same closed tail, including ties.
    brute_force = sum(value <= 0 for value in subset_sums(integer_weights))
    assert tail == brute_force
    return Fraction(tail, 2**len(weights))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("south_reduction", type=Path)
    args = parser.parse_args()
    raw = args.south_reduction.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == PIN
    report = json.loads(raw, parse_float=Fraction)
    assert report["status"] == "verified_complete" and report["completed_banks"] == 40
    assert [b["seed"] for b in report["banks"]] == list(range(2026121201, 2026121241))
    odds = report["banks"][::2]
    evens = report["banks"][1::2]
    rows = []
    for shell in range(9):
        ceiling = Fraction(19,20) if shell == 0 else Fraction(21,20)
        weights = []
        for first, second in zip(odds, evens, strict=True):
            a, b = first["prefix_means"], second["prefix_means"]
            dx = a["challenger_48_24"][shell]-b["challenger_48_24"][shell]
            dy = a["reference_32_32"][shell]-b["reference_32_32"][shell]
            weights.append((ceiling*dy)**2-dx**2)
        p = exact_p(weights)
        rows.append(dict(shell=shell+1, ceiling=float(ceiling), numerator=p.numerator,
                         denominator=p.denominator, conditional_p=float(p)))
    print(json.dumps(dict(label="Exploratory single-public-mock exchangeability sensitivity",
                          primary_shell=9, banks=40, differences=20, subsets=2**20,
                          pairing="Adjacent banks in frozen seed order",
                          reduction_sha256=PIN, shells=rows), indent=2))


if __name__ == "__main__":
    main()
