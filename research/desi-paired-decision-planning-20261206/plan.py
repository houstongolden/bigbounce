"""Exact design calculations for paired decision rates, with no catalogue inputs."""
import json
import math

import numpy as np
from scipy.stats import beta, binom

SIZES = (499, 1000, 2000, 4000, 8000)
DISCORDANCE = (.01, .02, .05, .10)
MARGINS = (.01, .02)
SHIFT_EQUIVALENCE = (0., .005)
SHIFT_DIRECTIONAL = (.01, .02)
ALPHA_Q = .025
ALPHA_THETA_TAIL = .0125
ALPHA_DIRECTIONAL = .05


def discordance_upper(n):
    d = np.arange(n + 1)
    bounds = np.ones(n + 1)
    bounds[:-1] = beta.isf(ALPHA_Q, d[:-1] + 1, n - d[:-1])
    return bounds


def equivalence_acceptance(n, margin):
    d = np.arange(n + 1)
    bound = discordance_upper(n)
    theta_ceiling = np.minimum(1., (1. + margin / bound) / 2.)
    high = binom.ppf(ALPHA_THETA_TAIL, d, theta_ceiling).astype(int) - 1
    low = d - high
    all_pass = bound < margin
    high[all_pass], low[all_pass] = d[all_pass], 0
    return low, high


def conditional_mass(d, probability, low, high):
    return np.maximum(0., binom.cdf(high, d, probability) - binom.cdf(low - 1, d, probability))


def simulate_independent(n, q, shift, low, high):
    size = 200_000
    rng = np.random.default_rng(20261206)
    plus, minus, _ = rng.multinomial(n, [(q + shift) / 2., (q - shift) / 2., 1. - q], size=size).T
    discord = plus + minus
    passing = (low[discord] <= plus) & (plus <= high[discord])
    return dict(trials=size, passed=int(passing.sum()), probability=float(passing.mean()))


def verify(n, margin, low, high, exact):
    bound = discordance_upper(n)
    checks = 0
    for d in range(n + 1):
        x = np.arange(d + 1)
        low_theta = np.zeros(d + 1)
        high_theta = np.ones(d + 1)
        if d:
            low_theta[1:] = beta.ppf(ALPHA_THETA_TAIL, x[1:], d - x[1:] + 1)
            high_theta[:-1] = beta.isf(ALPHA_THETA_TAIL, x[:-1] + 1, d - x[:-1])
        direct = (bound[d] * (2. * low_theta - 1.) > -margin) & (bound[d] * (2. * high_theta - 1.) < margin)
        if not np.array_equal(direct, (low[d] <= x) & (x <= high[d])):
            raise ValueError(f"Inverted and direct acceptance disagree for n={n}, d={d}")
        checks += len(x)
    observed = simulate_independent(n, .01, 0., low, high)
    se = math.sqrt(exact * (1. - exact) / observed["trials"])
    if abs(observed["probability"] - exact) > 5. * se:
        raise ValueError("Independent multinomial replay disagrees with exact marginalization")
    numerator = sum(math.comb(n, d) * 198 ** (n - d) * sum(
        math.comb(d, x) for x in range(max(0, low[d]), min(d, high[d]) + 1)
    ) for d in range(n + 1))
    rational = numerator / 200 ** n
    if not math.isclose(rational, exact, rel_tol=1e-12, abs_tol=0.):
        raise ValueError("Exact integer multinomial sum disagrees with SciPy")
    if abs(bound[0] - (1. - ALPHA_Q ** (1. / n))) > 1e-15:
        raise ValueError("Zero-discordance limit disagrees with the analytic result")
    return dict(direct_acceptance_cells=checks, monte_carlo=observed, exact=exact,
                monte_carlo_standard_error=se, exact_integer_multinomial_sum=rational)


def calculate():
    results = {}
    check = None
    for n in SIZES:
        d = np.arange(n + 1)
        critical = binom.isf(ALPHA_DIRECTIONAL, d, .5).astype(int)
        conditional_null = binom.sf(critical, d, .5)
        if np.any(conditional_null > ALPHA_DIRECTIONAL):
            raise ValueError("Directional test exceeds the nominal null size")
        acceptance = {margin: equivalence_acceptance(n, margin) for margin in MARGINS}
        rows = []
        for q in DISCORDANCE:
            weights = binom.pmf(d, n, q)
            equivalence = []
            for margin, (low, high) in acceptance.items():
                for shift in SHIFT_EQUIVALENCE:
                    probability = float(weights @ conditional_mass(d, (1. + shift / q) / 2., low, high))
                    equivalence.append(dict(margin=margin, shift=shift, probability=probability))
                    if n == 499 and q == .01 and shift == 0.:
                        if check is None:
                            check = {}
                        check[str(margin)] = verify(n, margin, low, high, probability)
            directional = {str(shift): float(weights @ binom.sf(critical, d, (1. + shift / q) / 2.))
                           for shift in SHIFT_DIRECTIONAL if shift <= q}
            rows.append(dict(discordance=q, equivalence=equivalence,
                             directional_realized_size=float(weights @ conditional_null), directional=directional))
        results[str(n)] = dict(zero_discordance_upper=float(discordance_upper(n)[0]), scenarios=rows)
    return dict(sizes=SIZES, alpha_discordance=ALPHA_Q, alpha_conditional_each_tail=ALPHA_THETA_TAIL,
                alpha_directional=ALPHA_DIRECTIONAL, verification=check, results=results)


if __name__ == "__main__":
    print(json.dumps(calculate(), indent=2, allow_nan=False))
