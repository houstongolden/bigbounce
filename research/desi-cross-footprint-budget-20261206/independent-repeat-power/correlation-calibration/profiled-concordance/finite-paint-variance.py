"""Replay finite-batch paint noise with public DESI development correlations."""
import argparse
import hashlib
import json
import math
from pathlib import Path

import numpy as np
from scipy.integrate import quad
from scipy.special import betainc, polygamma
from scipy.stats import chi2

NORTH = "b3a23d36cc1a725ee95f0c780caaded8876536b440d704afd8aa205cab90554a"
SOUTH = "0919bd5ff66205b8183303a5aaf1688d323c153b0d928f0363d0a853d5f45370"


def calibration(path, digest):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError(f"Unexpected development calibration bytes: {path}")
    record = json.loads(raw)
    shell = next(row for row in record["shells"] if row["shell"] == 9)
    return shell["prefix_correlation"], record["total_bank_wall_seconds"] / record["completed_banks"]


def series_variance(n, rho):
    shape = (n - 1) / 2
    q = rho**2
    term = q / shape
    covariance = 0.0
    k = 1
    while term:
        covariance += term
        term *= q * k**2 / ((k + 1) * (shape + k))
        # Successive ratios are bounded above by q.
        if term <= 1e-15 * (1 - q):
            break
        k += 1
    return (float(polygamma(1, shape)) - covariance) / 2


def ratio_variance(n, rho):
    shape = (n - 1) / 2
    gap = 1 - rho**2

    def integrand(x):
        t = math.sinh(x)
        d = math.hypot(t, math.sqrt(gap))
        beta_argument = gap / (2 * d * (d + t))
        return 4 * x * betainc(shape, shape, beta_argument)

    result, error = quad(integrand, 0, 40, epsabs=1e-12, epsrel=1e-12)
    assert error < 1e-9
    return result


def simulate(n, rho, rng, draws=200_000):
    log_ratios = []
    for start in range(0, draws, 10_000):
        rows = min(10_000, draws - start)
        x = rng.normal(size=(rows, n))
        y = rho * x + math.sqrt(1 - rho**2) * rng.normal(size=x.shape)
        log_ratios.append(np.log(x.std(axis=1) / y.std(axis=1)))
    ratios = np.concatenate(log_ratios)
    variance = float(ratios.var(ddof=1))
    variance_se = float(np.std((ratios - ratios.mean())**2, ddof=1) / math.sqrt(draws))
    return {"draws": draws, "mean": float(ratios.mean()), "variance": variance, "variance_mc_se": variance_se}


def scenario(mocks, bank_count, batches, rho):
    batch_banks = bank_count // batches
    exact = sum(series_variance(batch_banks, r) for r in rho)
    delta = sum((1-r**2) / (batch_banks-1) for r in rho)
    average = exact / batches
    cutoff = chi2.ppf(.95, mocks-1)
    return {
        "mocks": mocks, "banks_per_cap": bank_count, "independent_batches": batches,
        "exact_batch_variance": exact, "delta_batch_variance": delta,
        "average_contrast_sd": math.sqrt(average),
        "modeled_power_tau_point_15": float(chi2.sf(cutoff * average / (average + .15**2), mocks-1)),
        "modeled_tau_for_80_percent": math.sqrt(average * (cutoff / chi2.ppf(.20, mocks-1) - 1)),
        "replicate_covariance_sd_tau_point_15": (
            math.sqrt((2 * .15**4 + 2 * .15**2 * exact + exact**2) / (mocks-1))
            if batches == 2 else None
        ),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("north", type=Path)
    parser.add_argument("south", type=Path)
    args = parser.parse_args()
    rho, seconds_per_cap_bank = map(list, zip(calibration(args.north, NORTH), calibration(args.south, SOUTH)))
    seed = 2026120902
    rng = np.random.default_rng(seed)
    cap_results = []
    for cap, r in zip(("north", "south"), rho, strict=True):
        results = []
        for n in (5, 8, 10, 16, 20, 40):
            exact = series_variance(n, r)
            independent = ratio_variance(n, r)
            delta = (1 - r**2) / (n-1)
            assert abs(exact - independent) < 1e-11
            result = {
                "banks": n, "exact_variance": exact, "ratio_integral_variance": independent,
                "delta_variance": delta, "exact_over_delta": exact / delta,
            }
            if n in (10, 20):
                replay = simulate(n, r, rng)
                assert abs(replay["mean"]) < 5 * math.sqrt(exact / replay["draws"])
                assert abs(replay["variance"] - exact) < 5 * replay["variance_mc_se"]
                result["row_simulation"] = replay
            results.append(result)
        cap_results.append({"cap": cap, "correlation": r, "batches": results})

    designs = [scenario(k, n, b, rho) for k, n in ((4, 40), (5, 32), (8, 20), (10, 16), (16, 10)) for b in (1, 2)]
    # Find the least total banks in this grid under the optimistic known-noise model.
    contrasts = {n: sum(series_variance(n, r) for r in rho) for n in range(5, 81)}
    mocks = np.arange(4, 257)
    cutoff = chi2.ppf(.95, mocks - 1)
    targets = []
    for batches in (1, 2):
        candidates = []
        for n, variance in contrasts.items():
            average = variance / batches
            power = chi2.sf(cutoff * average / (average + .15**2), mocks - 1)
            passing = np.flatnonzero(power >= .8)
            if passing.size:
                k = int(mocks[passing[0]])
                candidates.append((2 * batches * k * n, k, n, float(power[passing[0]])))
        total, k, n, power = min(candidates)
        targets.append({
            "mocks": k, "banks_per_cap_per_batch": n, "independent_batches": batches,
            "total_banks": total, "modeled_power_tau_point_15": power,
            "summed_serial_bank_hours": total * sum(seconds_per_cap_bank) / 7200,
        })
    print(json.dumps({
        "scope": "Conditional Gaussian planning with fixed public mock-1 correlations. No new mock inputs.",
        "seed": seed, "input_sha256": {"north": NORTH, "south": SOUTH},
        "caps": cap_results, "fixed_320_bank_designs": designs,
        "known_noise_planning_grid": {"mocks": [4, 256], "banks_per_cap_per_batch": [5, 80], "least_banks_at_80_percent": targets},
    }, indent=2))


if __name__ == "__main__":
    main()
