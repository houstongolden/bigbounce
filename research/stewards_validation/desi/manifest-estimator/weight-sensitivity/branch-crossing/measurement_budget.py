"""Compare auxiliary measurements and bandpower precision in a fixed DESI model."""
import json
from math import ceil, sqrt
from pathlib import Path
from statistics import NormalDist

from scipy.optimize import least_squares

from directional_information import NUISANCE, Z_ALPHA, describe, parameters
from gaussian_sign_stress import control_signal
from trace import block_diag, jacobian, load_model, np, population_covariance, solve_triangular, value

HERE = Path(__file__).resolve().parent
TARGET_POWER = .8
REQUIRED_DISTANCE = NormalDist().inv_cdf(TARGET_POWER) - Z_ALPHA
READOUTS = {
    "modest_nuisance": (.15, .15, .15, np.inf),
    "tight_nuisance": (.05, .05, .05, np.inf),
    "tight_nuisance_plus_contrast": (.05, .05, .05, .20),
}


def power_bound(distance):
    return NormalDist().cdf(Z_ALPHA + distance)


def coordinates(row):
    return np.array([row["low_bias_shift"], row["high_bias_shift"], row["common_fnl"] / 100,
                     row["contrast"] / 100])


def same_nuisance_witness(design, alternative, target, interval):
    def mean(contrast):
        return value(design, parameters([*alternative[:3], contrast]))

    mean_zero = mean(0.)
    mean_plus, mean_minus = mean(1.), mean(-1.)
    coefficients = np.column_stack((mean_zero - target, (mean_plus - mean_minus) / 2,
                                     (mean_plus + mean_minus) / 2 - mean_zero))
    quartic = np.zeros(5)
    for row in coefficients:
        quartic += np.convolve(row, row)
    roots = np.polynomial.polynomial.polyroots(np.polynomial.polynomial.polyder(quartic))
    admitted = [float(root.real) for root in roots
                if abs(root.imag) < 1e-10 and interval[0] <= root.real <= interval[1]]
    candidates = [*interval, *admitted]
    for contrast in candidates:
        polynomial = np.polynomial.polynomial.polyval(contrast, quartic)
        np.testing.assert_allclose(polynomial, np.linalg.norm(mean(contrast) - target)**2,
                                   atol=1e-10, rtol=0)
    best = min(candidates, key=lambda x: np.linalg.norm(mean(x) - target))
    return np.array([*alternative[:3], best])


def best_with_readouts(design, target, alternative, starts, bounds, sigma):
    reciprocal = 1 / np.array(sigma)

    def residual(z):
        return np.r_[value(design, parameters(z)) - target, (z - alternative) * reciprocal]

    def gradient(z):
        j = jacobian(design, parameters(z))
        return np.vstack((np.column_stack((j[:, 0], j[:, 2], j[:, 1]+j[:, 3], (j[:, 3]-j[:, 1])/2)),
                          np.diag(reciprocal)))

    fits = [least_squares(residual, np.clip(seed, *bounds), jac=gradient, bounds=bounds,
                          ftol=1e-12, gtol=1e-12, xtol=1e-12) for seed in starts]
    return min([*(np.clip(seed, *bounds) for seed in starts), *(f.x for f in fits if f.success)],
               key=lambda z: np.linalg.norm(residual(z)))


def run():
    receipt = json.loads((HERE / "directional-information-results.json").read_text())
    tables, _, _, windows = load_model()
    assert windows == receipt["window_sha256"]
    covariance = population_covariance()
    design = solve_triangular(np.linalg.cholesky(covariance), block_diag(*(tab.T for tab in tables)), lower=True)
    precision = np.linalg.solve(covariance, np.eye(len(design)))

    def native(z):
        low, low_fnl, high, high_fnl = parameters(z)
        return control_signal(tables, low, high, 100 * low_fnl, 100 * high_fnl)

    rows = []
    for endpoint in receipt["endpoints"]:
        alternative = coordinates(endpoint["injection"])
        interval = (-.4, 0.) if alternative[3] > 0 else (0., .4)
        lower, upper = np.array([-.4, -.4, -.4, interval[0]]), np.array([.4, .4, .4, interval[1]])
        target = value(design, parameters(alternative))
        observed_raw = native(alternative)

        def check(witness, sigma):
            assert np.all(witness >= lower) and np.all(witness <= upper)
            difference = observed_raw - native(witness)
            band_sq = float(difference @ precision @ difference)
            np.testing.assert_allclose(band_sq, np.linalg.norm(value(design, parameters(witness))-target)**2,
                                       atol=1e-10, rtol=0)
            auxiliary = float(np.linalg.norm((witness-alternative) / sigma)**2)
            return band_sq, auxiliary

        same = same_nuisance_witness(design, alternative, target, interval)
        band_sq, auxiliary = check(same, np.full(4, np.inf))
        assert auxiliary == 0
        known_distance = sqrt(band_sq)
        precision_needed = None if known_distance >= REQUIRED_DISTANCE else (
            100 * abs(alternative[3]-same[3]) / sqrt(REQUIRED_DISTANCE**2-band_sq)
        )
        cells = [np.array([*z, d]) for z in NUISANCE for d in interval]
        baseline = coordinates(endpoint["continuous_pair"]["null"])
        scenarios = {}
        for key, sigma in READOUTS.items():
            starts = sorted(cells, key=lambda z: (
                np.linalg.norm(value(design, parameters(z))-target)**2
                + np.linalg.norm((z-alternative)/sigma)**2
            ))[:4]
            witness = best_with_readouts(design, target, alternative, [*starts, same, baseline], (lower, upper), sigma)
            band, extra = check(witness, np.array(sigma))
            distance = sqrt(band + extra)
            scenarios[key] = dict(null=describe(witness), bandpower_distance_sq=band,
                                  auxiliary_distance_sq=extra, distance=distance,
                                  power_upper=power_bound(distance))
        for key in ("modest_nuisance", "tight_nuisance"):
            assert scenarios[key]["distance"] <= known_distance + 1e-10
        rows.append({
            "injection": endpoint["injection"], "current_power_upper": power_bound(sqrt(check(baseline, np.full(4, np.inf))[0])),
            "readouts": scenarios,
            "perfect_nuisance": {"null": describe(same), "distance": known_distance,
                                 "power_upper": power_bound(known_distance)},
            "necessary_for_80_percent": {
                "max_direct_contrast_sd_from_this_witness": precision_needed,
                "min_independent_equal_bandpower_replicates": max(1, ceil(REQUIRED_DISTANCE**2 / band_sq)),
            },
        })
    return dict(window_sha256=windows,
                readout_sd_biases_common_contrast={
                    k: [sigma[0], sigma[1], sigma[2]*100, None if not np.isfinite(sigma[3]) else sigma[3]*100]
                    for k, sigma in READOUTS.items()
                },
                target_power=TARGET_POWER, required_pair_distance=REQUIRED_DISTANCE, endpoints=rows)


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, allow_nan=False))
