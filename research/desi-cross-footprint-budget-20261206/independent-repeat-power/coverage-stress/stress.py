"""Stress-test paired variance-ratio certification with known synthetic means."""
from fractions import Fraction
from math import factorial
from pathlib import Path
import json
import sys

import numpy as np
from scipy.stats import norm, t

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from calculate import power, transformed_correlation

ALPHA = .05
CEILING = 1.05
CORRELATION = .82720
BATCH = 256
REPLICATES = 32_768
RATIOS = (.96006, 1.05, 1.071)
LAWS = ("gaussian", "student_t5", "scale_contamination", "exponential_dependence")


def moments_for_exp():
    """Independently verify symbolic moments in the polynomial basis E^k."""
    from numpy.polynomial import Polynomial
    u = Polynomial([-1, 1])
    v = (u*u - 1 - 2*u)/2
    def expected(p):
        return sum(Fraction(float(coefficient)) * factorial(k) for k, coefficient in enumerate(p.coef))
    assert [expected(p) for p in (u, v, u*u, v*v, u*v)] == [0, 0, 1, 1, 0]
    return float(expected(u*u*v*v))


def latent(rng, shape, law):
    if law == "exponential_dependence":
        u = rng.exponential(size=shape) - 1
        return u, (u*u - 1 - 2*u)/2
    u, v = rng.standard_normal((2, *shape))
    if law == "student_t5":
        scale = np.sqrt(3/rng.chisquare(5, size=shape))
    elif law == "scale_contamination":
        scale = np.sqrt(np.where(rng.random(shape) < .02, 9, (1-.02*9)/.98))
    else:
        return u, v
    return u*scale, v*scale


def statistics(u, v, ratio, check=False):
    n = u.shape[1]
    cross = 2*ratio*CEILING*CORRELATION
    marginal = ratio**2 + CEILING**2
    rho = transformed_correlation(ratio, CEILING, CORRELATION)
    s = np.sqrt(marginal+cross)*u
    d = np.sqrt(marginal-cross)*(rho*u + np.sqrt(1-rho*rho)*v)
    if check:
        x, y = (s-d)/2, (s+d)/(2*CEILING)
        xc, yc = x-x.mean(axis=1, keepdims=True), y-y.mean(axis=1, keepdims=True)
        delta = (CEILING*yc)**2 - xc**2
        np.testing.assert_allclose(delta.mean(axis=1), CEILING**2*yc.var(axis=1) - xc.var(axis=1),
                                   rtol=1e-11, atol=1e-12)
    s -= s.mean(axis=1, keepdims=True)
    d -= d.mean(axis=1, keepdims=True)
    product = s*d
    sample_rho = np.sum(product, axis=1)/np.sqrt(np.sum(s*s, axis=1)*np.sum(d*d, axis=1))
    classic = sample_rho*np.sqrt((n-2)/(1-sample_rho*sample_rho))
    robust = np.sqrt(n)*product.mean(axis=1)/product.std(axis=1, ddof=1)
    if check:
        np.testing.assert_allclose(product, delta, rtol=1e-11, atol=2e-10)
        np.testing.assert_allclose(robust, np.sqrt(n)*delta.mean(axis=1)/delta.std(axis=1, ddof=1),
                                   rtol=1e-11, atol=1e-12)
    assert np.isfinite(classic).all() and np.isfinite(robust).all()
    return classic, robust


def wilson(k):
    p = k/REPLICATES
    z = norm.isf(.025)
    den = 1 + z*z/REPLICATES
    center = (p + z*z/(2*REPLICATES))/den
    margin = z*np.sqrt(p*(1-p)/REPLICATES + z*z/(4*REPLICATES**2))/den
    return {"rejections": int(k), "rate": p, "wilson_95": [center-margin, center+margin]}


def run_case(seed, n, law):
    rng = np.random.Generator(np.random.PCG64(seed))
    totals = np.zeros((len(RATIOS), 4), dtype=int)
    normal_cutoff = norm.isf(ALPHA)
    t_cutoff = t.isf(ALPHA, n-2)
    for index in range(REPLICATES//BATCH):
        u, v = latent(rng, (BATCH, n), law)
        for i, ratio in enumerate(RATIOS):
            classic, robust = statistics(u, v, ratio, check=index == 0)
            a, b = classic > t_cutoff, robust > normal_cutoff
            totals[i] += (a.sum(), b.sum(), (a & ~b).sum(), (b & ~a).sum())
    rows = []
    for ratio, (classic, robust, classic_only, robust_only) in zip(RATIOS, totals):
        exact = None
        if law == "gaussian":
            exact = power(n, transformed_correlation(ratio, CEILING, CORRELATION))
            assert abs(classic/REPLICATES-exact) < 5*np.sqrt(exact*(1-exact)/REPLICATES)
        assert classic - robust == classic_only - robust_only
        rows.append({
            "repeat_banks": n,
            "law": law,
            "sd_ratio": ratio,
            "gaussian_t": wilson(classic),
            "studentized_product": wilson(robust),
            "gaussian_only": int(classic_only),
            "studentized_only": int(robust_only),
            "exact_gaussian_power": exact,
        })
    return rows


def campaign(seed, sizes):
    streams = iter(np.random.SeedSequence(seed).spawn(len(sizes)*len(LAWS)))
    return {
        "seed": seed,
        "cases": [row for n in sizes for law in LAWS for row in run_case(next(streams), n, law)],
    }


variance = (1., 3., .02*9**2 + .98*((1-.02*9)/.98)**2, moments_for_exp())
print(json.dumps({
    "replicates_per_case": REPLICATES,
    "ceiling": CEILING,
    "paired_correlation": CORRELATION,
    "asymptotic_gaussian_test_null_rejection": {
        law: {"standardized_product_variance": v, "rate": norm.sf(norm.isf(ALPHA)/np.sqrt(v))}
        for law, v in zip(LAWS, variance)
    },
    "primary": campaign(2026121017, (59, 247, 615)),
    "replication": campaign(2026121018, (615,)),
}, indent=2, allow_nan=False))
