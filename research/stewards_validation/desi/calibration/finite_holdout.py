"""Exact operating characteristics for the frozen finite-holdout protocol."""

import json
from fractions import Fraction
from math import comb

import numpy as np
from scipy.stats import beta, binom

SIZE = CONFIDENCE_ERROR = 0.05
SAMPLE_SIZES = (100, 250, 499, 899)
RATES = (0.01, 0.02, 0.03, 0.04, 0.05)


def count_cutoff(n, alpha):
    """Largest count with lower-tail probability at most alpha."""
    k = binom.ppf(alpha, n, SIZE).astype(int)
    return k - (binom.cdf(k, n, SIZE) > alpha)


def exact_boundary_cdf(n, x):
    """Independent rational arithmetic for the selected 5% null boundaries."""
    weighted = sum(comb(n, j) * 19 ** (n - j) for j in range(x + 1))
    return Fraction(weighted, 20 ** n)


def rank_properties(n, k):
    if k == 0:
        return dict(rank=0, marginal_size=0, probability_conditional_size_above_limit=0,
                    conditional_size_central_95=[0, 0])
    tail = float(beta.sf(SIZE, k, n + 1 - k))
    assert abs(tail - float(exact_boundary_cdf(n, k - 1))) < 1e-12
    return dict(rank=k, marginal_size=k / (n + 1),
                probability_conditional_size_above_limit=tail,
                conditional_size_central_95=beta.ppf([0.025, 0.975], k, n + 1 - k).tolist())


def audit(cells, simultaneous_bounds):
    alpha = Fraction(1, 20 * (cells if simultaneous_bounds else 1))
    evaluations = []
    for n in SAMPLE_SIZES:
        x = int(count_cutoff(n, float(alpha)))
        assert exact_boundary_cdf(n, x) <= alpha < exact_boundary_cdf(n, x + 1)
        pass_chances = [float(binom.cdf(x, n, p)) for p in RATES]
        evaluations.append(dict(n=n, largest_passing_count=x, rates=[
            dict(true_rate=p, one_cell=chance,
                 all_cells_lower=max(0, 1 - cells * (1 - chance)),
                 all_cells_upper=chance, all_if_independent=chance ** cells)
            for p, chance in zip(RATES, pass_chances)
        ]))

    sizes = np.arange(1, 50_001)
    thresholds = count_cutoff(sizes, float(alpha))

    def first(mask):
        eligible = sizes[mask]
        return int(eligible[0]) if eligible.size else None

    required = []
    for p in RATES:
        chance = binom.cdf(thresholds, sizes, p)
        if p == SIZE:
            assert np.max(chance) <= float(alpha)
        required.append(dict(true_rate=p, first_marginal_90=first(chance >= 0.9),
                             first_all_cells_lower_90=first(1 - cells * (1 - chance) >= 0.9)))
    return dict(cells=cells, cell_alpha=float(alpha), evaluations=evaluations, required=required)


def main():
    rank = []
    for n in SAMPLE_SIZES:
        ordinary = (n + 1) // 20
        assured = int(count_cutoff(n, CONFIDENCE_ERROR)) + 1
        rank.append(dict(n=n, ordinary=rank_properties(n, ordinary),
                         assured=rank_properties(n, assured)))
    print(json.dumps(dict(
        false_positive_limit=SIZE, confidence_level=1 - CONFIDENCE_ERROR,
        max_audit_sample_searched=50_000, rank=rank,
        all_cells_intersection_union=[audit(k, False) for k in (1, 4, 54)],
        simultaneous_cellwise_bounds=[audit(k, True) for k in (1, 4, 54)],
    ), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
