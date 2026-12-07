"""Synthetic paired-variance comparison. Run with Python, NumPy and SciPy."""
import os

for thread_variable in (
    "OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS", "BLIS_NUM_THREADS", "NUMEXPR_NUM_THREADS",
):
    os.environ[thread_variable] = "1"

import json
import math

import numpy as np
from scipy.special import stdtr

SEED = 2026120701
DRAWS = 4096
MASKS = 511
ALPHA = 0.05
RHO = 0.84
S_ALT = 0.8939436768 / 1.05
MEAN_X = 1.25
MEAN_CY = -0.75
SIZES = (40, 120, 240)
LAWS = {
    "gaussian": "Z_Y=G, Z_X=rho*G+sqrt(1-rho^2)*H, for independent standard normals G,H.",
    "shared_t5": "Gaussian pair multiplied by shared sqrt(3/chi2(5)), independently per bank.",
    "shared_rare_variance": (
        "Gaussian pair multiplied by the same sqrt(V) per bank. "
        "V=9 with probability .02 and V=(1-.02*9)/.98 otherwise, matching the prior coverage stress."
    ),
    "heavy_x_innovation": (
        "Z_Y=G, Z_X=rho*G+sqrt(1-rho^2)*sqrt(3/5)*T, "
        "where G is standard normal and T is independent standard Student t5."
    ),
}


def observations(rng, n, law, s):
    shape = (DRAWS, n)
    zy = rng.standard_normal(shape)
    if law == "heavy_x_innovation":
        innovation = math.sqrt(3 / 5) * rng.standard_t(5, size=shape)
    else:
        innovation = rng.standard_normal(shape)
    zx = RHO * zy + math.sqrt(1 - RHO**2) * innovation

    if law == "shared_t5":
        multiplier = np.sqrt(3 / rng.chisquare(5, size=shape))
        zx *= multiplier
        zy *= multiplier
    elif law == "shared_rare_variance":
        variance = np.where(rng.random(shape) < 0.02, 9, (1 - 0.02 * 9) / 0.98)
        multiplier = np.sqrt(variance)
        zx *= multiplier
        zy *= multiplier
    return s * zx + MEAN_X, zy + MEAN_CY


def pitman_morgan_pvalues(x, cy):
    total = cy + x
    difference = cy - x
    total -= total.mean(axis=1, keepdims=True)
    difference -= difference.mean(axis=1, keepdims=True)
    correlation = np.sum(total * difference, axis=1) / (
        np.linalg.norm(total, axis=1) * np.linalg.norm(difference, axis=1)
    )
    df = x.shape[1] - 2
    statistic = correlation * np.sqrt(df / (1 - correlation**2))
    return stdtr(df, -statistic)


def difference_flip_pvalues(x, cy, rng):
    dx = x[:, 1::2] - x[:, ::2]
    dcy = cy[:, 1::2] - cy[:, ::2]
    weights = dcy**2 - dx**2
    pvalues = np.empty(len(weights))
    for i, row in enumerate(weights):
        masks = rng.integers(0, 2, size=(MASKS, len(row)), dtype=np.uint8)
        # A synthetic signed sum reaches the observed sum iff its flipped subset sums to <= 0.
        pvalues[i] = (1 + np.count_nonzero(masks @ row <= 0)) / (MASKS + 1)
    return pvalues


def binomial_summary(rejections):
    count = int(np.count_nonzero(rejections))
    rate = count / DRAWS
    z = 1.959963984540054
    denominator = 1 + z**2 / DRAWS
    center = (rate + z**2 / (2 * DRAWS)) / denominator
    half_width = z * math.sqrt(rate * (1 - rate) / DRAWS + z**2 / (4 * DRAWS**2)) / denominator
    return {
        "rejections": count,
        "rate": rate,
        "binomial_mc_standard_error": math.sqrt(rate * (1 - rate) / DRAWS),
        "pointwise_95_percent_wilson_interval": [
            0.0 if count == 0 else center - half_width,
            1.0 if count == DRAWS else center + half_width,
        ],
    }


def run():
    cells = []
    for law_index, law in enumerate(LAWS):
        for n in SIZES:
            for hypothesis_index, s in enumerate((1.0, S_ALT)):
                sample_seed, mask_seed = np.random.SeedSequence(
                    [SEED, law_index, n, hypothesis_index]
                ).spawn(2)
                x, cy = observations(np.random.default_rng(sample_seed), n, law, s)
                gaussian = pitman_morgan_pvalues(x, cy) <= ALPHA
                flip = difference_flip_pvalues(x, cy, np.random.default_rng(mask_seed)) <= ALPHA
                cells.append({
                    "law": law,
                    "n_banks": n,
                    "n_disjoint_differences": n // 2,
                    "s": s,
                    "estimand": "boundary null rejection" if hypothesis_index == 0 else "power",
                    "pitman_morgan": binomial_summary(gaussian),
                    "difference_sign_flip": binomial_summary(flip),
                    "pitman_morgan_only": int(np.count_nonzero(gaussian & ~flip)),
                    "difference_sign_flip_only": int(np.count_nonzero(flip & ~gaussian)),
                })
    return {
        "scope": "Synthetic iid paired banks only",
        "seed": SEED,
        "rng": "NumPy PCG64, separate data and mask streams per cell",
        "replicates_per_cell": DRAWS,
        "masks_per_replicate": MASKS,
        "alpha": ALPHA,
        "latent_correlation": RHO,
        "null": "s>=1, evaluated at s=1",
        "alternative_s": S_ALT,
        "model": {
            "observations": "X=s*Z_X+mu_x, cY=Z_Y+mu_cy. Latent margins have unit variances.",
            "mu_x": MEAN_X,
            "mu_cy": MEAN_CY,
            "laws": LAWS,
        },
        "decisions": {
            "pitman_morgan": "Upper-tail t(n-2) probability of r*sqrt((n-2)/(1-r^2)), where r=Pearson corr(cY+X,cY-X). Reject p<=alpha.",
            "difference_sign_flip": (
                "Take disjoint successive paired-bank differences, then W=(delta cY)^2-(delta X)^2. "
                "Reject p<=alpha for p=(1+count(mask dot W <= 0))/(1+B). "
                "Each replicate independently draws B masks with iid Bernoulli(1/2) entries."
            ),
        },
        "interpretation": (
            "The Gaussian reference is exact at the bivariate Gaussian boundary. The first three "
            "laws are exchangeable at s=1, yielding symmetric independent difference weights. "
            "The heavy-X law has equal boundary variances but different marginal laws. "
            "The sign-flip decision is monotone in s for fixed latent data and masks."
        ),
        "cells": cells,
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, allow_nan=False))
