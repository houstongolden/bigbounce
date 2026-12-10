"""Check the cost minimum using quadrature and exact integer binomial thresholds."""
import json
import math
from pathlib import Path

from analyze import ROOT, RHO, TAU, moments


def upper_count_threshold(pairs):
    upper = 0
    denominator = 2**pairs
    for count in range(pairs, -1, -1):
        term = math.comb(pairs, count)
        if 20 * (upper + term) > denominator:
            return count + 1
        upper += term
    raise AssertionError("No critical count found")


def main():
    result = json.loads((ROOT / "result.json").read_text())
    optimum = result["cases"]["least_banks_in_planning_grid"]
    ceiling = optimum["total_banks"]
    critical = {
        count: upper_count_threshold(count)
        for count in range(4, min(ceiling // 40, 1024) + 1)
    }
    winners = []
    checked = 0
    for banks in range(5, 81):
        variance = sum(moments.ratio_variance(banks, rho) for rho in RHO)
        concordance = 1 - math.acos(TAU**2 / (TAU**2 + variance)) / math.pi
        for count, threshold in critical.items():
            cost = 8 * count * banks
            if cost > ceiling:
                break
            power = math.fsum(
                math.comb(count, successes) * concordance**successes * (1 - concordance)**(count - successes)
                for successes in range(threshold, count + 1)
            )
            checked += 1
            if power >= 0.8:
                winners.append((cost, 2 * count, banks, power))
    winner = min(winners)
    assert winner[:3] == (ceiling, optimum["mocks"], optimum["banks_per_cap_per_batch"])
    assert abs(winner[-1] - optimum["gaussian_planning_power"]) < 1e-9
    assert upper_count_threshold(4) == 5
    assert upper_count_threshold(5) == 5
    print(json.dumps({"checked_designs_at_or_below_optimum": checked, "independent_minimum": winner}, indent=2))


if __name__ == "__main__":
    main()
