"""Bound sign-test power in the fixed mock-1 Gaussian development model."""
from itertools import product
import json
from math import sqrt
from statistics import NormalDist

from scipy.optimize import least_squares, minimize

from gaussian_sign_stress import control_signal
from trace import B, block_diag, jacobian, load_model, np, population_covariance, solve_triangular, value

ALPHA = .05
Z_ALPHA = NormalDist().inv_cdf(ALPHA)
NUISANCE = list(product((-.4, 0., .4), (-.4, 0., .4), (-.4, 0., .4)))


def parameters(z):
    low, high, common, difference = z
    return [B + low, common - difference / 2, B + high, common + difference / 2]


def describe(z):
    low, high, common, difference = z
    return dict(low_bias_shift=float(low), high_bias_shift=float(high),
                common_fnl=float(100 * common), contrast=float(100 * difference))


def continuous_witness(design, target, starts, sign):
    lower = np.array([-.4, -.4, -.4, -.4 if sign > 0 else 0.])
    upper = np.array([.4, .4, .4, 0. if sign > 0 else .4])

    def residual(z):
        return value(design, parameters(z)) - target

    def gradient(z):
        j = jacobian(design, parameters(z))
        return np.column_stack((j[:, 0], j[:, 2], j[:, 1] + j[:, 3], (j[:, 3] - j[:, 1]) / 2))

    opts = [least_squares(residual, seed, jac=gradient, bounds=(lower, upper),
                          ftol=1e-12, gtol=1e-12, xtol=1e-12) for seed in starts]
    z = min([*starts, *(x.x for x in opts if x.success)], key=lambda v: np.linalg.norm(residual(v)))
    assert np.all(z >= lower) and np.all(z <= upper) and sign * z[3] <= 0
    return z


def hull_witness(displacements, best_index):
    count = len(displacements)

    def objective(weights):
        residual = weights @ displacements
        return float(residual @ residual / 2)

    def gradient(weights):
        return displacements @ (weights @ displacements)

    initial = np.eye(count)[best_index]
    scale = np.max(np.sum(displacements**2, axis=1))
    result = minimize(lambda w: objective(w)/scale, initial, method="SLSQP",
                      jac=lambda w: gradient(w)/scale,
                      bounds=[(0, 1)] * count, constraints=[
                          {"type": "eq", "fun": lambda v: v.sum() - 1, "jac": lambda v: np.ones(count)},
                      ], options={"ftol": 1e-15, "maxiter": 1500})
    weights = np.where(result.x > 1e-12, result.x, 0.)
    weights /= weights.sum()
    assert np.min(weights) >= 0 and abs(weights.sum() - 1) < 1e-12
    cost = objective(weights)
    grad = gradient(weights)
    # Convexity gives f(best) >= f(weights) + min_i grad_i - grad @ weights.
    gap = max(0., float(grad @ weights - grad.min()))
    assert gap < 1e-5, (gap, result.message)
    upper = sqrt(2 * cost)
    # The separating direction is the negative normalized hull residual.
    margin = float(grad.min() / upper)
    return weights, sqrt(2 * max(0., cost - gap)), upper, gap, margin


def run():
    tables, _, _, windows = load_model()
    basis = block_diag(*(table.T for table in tables))
    covariance = population_covariance()
    factor = np.linalg.cholesky(covariance)
    design = solve_triangular(factor, basis, lower=True)
    precision = np.linalg.solve(covariance, np.eye(len(basis)))

    def predict_independent(z):
        b_low, f_low, b_high, f_high = parameters(z)
        return control_signal(tables, b_low, b_high, f_low * 100, f_high * 100)

    def dense_distance(a, b):
        error = a - b
        return sqrt(max(0., float(error @ precision @ error)))

    def cap(distance):
        return NormalDist().cdf(Z_ALPHA + distance)

    rows = []
    for sign in (-1, 1):
        null_parameters = [(*point, difference) for point in NUISANCE for difference in (0., -.4 * sign)]
        null_whitened = np.array([value(design, parameters(z)) for z in null_parameters])
        null_raw = np.array([predict_independent(z) for z in null_parameters])
        for point in NUISANCE:
            alternative = (*point, .4 * sign)
            true_mean = value(design, parameters(alternative))
            raw = predict_independent(alternative)
            diff = null_whitened - true_mean
            distances = np.linalg.norm(diff, axis=1)
            ordered = np.argsort(distances)
            nearest = ordered[0]
            best_null = null_parameters[nearest]
            verified_pair = min(dense_distance(raw, m) for m in null_raw)
            np.testing.assert_allclose(distances[nearest], verified_pair, atol=1e-11, rtol=0)

            feasible = continuous_witness(design, true_mean, [null_parameters[i] for i in ordered[:6]], sign)
            feasible_distance = dense_distance(raw, predict_independent(feasible))
            np.testing.assert_allclose(feasible_distance, np.linalg.norm(value(design, parameters(feasible))-true_mean),
                                       atol=1e-11, rtol=0)
            assert feasible_distance <= verified_pair + 1e-11

            weights, hull_lower, hull_upper, gap, margin = hull_witness(diff, nearest)
            np.testing.assert_allclose(hull_upper, dense_distance(raw, weights @ null_raw), atol=1e-11, rtol=0)
            assert hull_upper <= verified_pair + 1e-10 and margin <= hull_upper + 1e-10
            rows.append({
                "injection": describe(alternative),
                "finite_pair": {"null": describe(best_null), "distance": verified_pair, "power_upper": cap(verified_pair)},
                "continuous_pair": {"null": describe(feasible), "distance": feasible_distance, "power_upper": cap(feasible_distance)},
                "finite_affine": {"distance_bounds": [hull_lower, hull_upper], "objective_gap_upper": gap,
                                  "power_upper": cap(hull_upper), "constructed_score_power": cap(margin),
                                  "weights_in_grid_order": {str(i): float(w) for i, w in enumerate(weights) if w > 0}},
            })
    return {
        "window_sha256": windows, "alpha_per_direction": ALPHA, "null_members_per_direction": 54,
        "null_grid_order": "sorted low, high, common; contrast zero then opposite",
        "endpoints": rows,
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, allow_nan=False))
