"""Homogeneous cubic boundary sensitivity on the archived paper branch."""

import argparse
import json
import math
from pathlib import Path
import sys

import numpy as np
from scipy.integrate import quad, solve_ivp
from scipy.optimize import brentq


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paper", type=Path, help="Extracted cubic-boundary-response directory")
    parser.add_argument("output", type=Path, help="Output receipt")
    args = parser.parse_args()
    sys.path.insert(0, str(args.paper / "code"))
    from axial_dhost import COEFFICIENTS, density, integrate
    from regular_axial import background

    record = json.loads((args.paper / "data" / "transport-replay.json").read_text())
    early, late = record["early_phi"], record["exit_phi"]
    reference = record["reference_phi"]
    fixed_k = record["fixed_k"]
    momentum_unit = record["fixed_momentum_unit"]
    f2, f3 = COEFFICIENTS["x3"]

    def shear_residual(seed):
        h, velocity, shear, _, _ = integrate(seed)(reference)
        return 3 * shear**2 / density(reference, h, velocity) - 0.01

    seed = brentq(shear_residual, 0, 1e-5, xtol=5e-17)
    history, log_axis = background(seed, 5e-13)

    def coefficients(phi):
        _, velocity, _, _, log_mean = history(phi)
        volume = math.exp(3 * log_mean)
        x = velocity**2 / 2
        f = 1 + f2*x**2 + f3*x**3
        speed_squared = 9 * fixed_k**2 * f * math.exp(-2 * log_axis(phi))
        return momentum_unit / (volume * velocity), volume * speed_squared / (momentum_unit * velocity)

    def adaptive(scale, method="DOP853"):
        def rhs(phi, state):
            a, b = coefficients(phi)
            return np.r_[a * state[2:], -(scale**2) * b * state[:2]]

        result = solve_ivp(rhs, (early, late), [1., 0., 0., 1.], method=method,
                           atol=3e-14, rtol=4e-13)
        if not result.success:
            raise RuntimeError(result.message)
        return result.y[:, -1].reshape(2, 2)

    def midpoint(scale, cells):
        step = (late - early) / cells
        transfer = np.eye(2)
        for index in range(cells):
            a, b = coefficients(early + (index + 0.5) * step)
            b *= scale**2
            w = math.sqrt(a * b)
            cosine = math.cos(w * step)
            sine_over_w = step * np.sinc(w * step / np.pi)
            transfer = np.array([[cosine, a*sine_over_w], [-b*sine_over_w, cosine]]) @ transfer
        return transfer

    factors = tuple(range(0, 161, 2))
    sweep = [(scale, adaptive(scale)) for scale in factors]
    for (left, lo), (right, hi) in zip(sweep[:-1], sweep[1:], strict=True):
        if lo[0, 0] > 0 >= hi[0, 0]:
            bracket = (left, right)
            break
    else:
        raise RuntimeError("No change of sign in the scanned range")

    root = brentq(lambda scale: adaptive(scale)[0, 0], *bracket, xtol=1e-10)
    root_radau = brentq(lambda scale: adaptive(scale, "Radau")[0, 0], *bracket, xtol=1e-10)
    root_midpoints = {
        str(n): brentq(lambda scale: midpoint(scale, n)[0, 0], *bracket, xtol=1e-10)
        for n in (2048, 4096)
    }

    # With a'=A p, p'=-lambda B a and A,B>0, the continuous angle
    # atan2(-p,a) is strictly increasing in lambda=k^2/k_ref^2 for phi>early.
    def angle_rhs(phi, angle):
        a, b = coefficients(phi)
        return root**2 * b * np.cos(angle)**2 + a * np.sin(angle)**2

    angle_result = solve_ivp(angle_rhs, (early, late), [0.], method="DOP853",
                             rtol=4e-13, atol=3e-14)
    assert angle_result.success
    endpoint_angle = float(angle_result.y[0, -1])
    assert abs(endpoint_angle - math.pi / 2) < 1e-9
    baseline = adaptive(1)
    zero_k = adaptive(0)
    expected_zero_k = np.array([[1., quad(lambda phi: coefficients(phi)[0], early, late)[0]], [0., 1.]])
    assert np.max(np.abs(zero_k - expected_zero_k)) < 1e-10
    fixed_gain = 9 * float(baseline[0, 0])
    archived_gain = record["methods"]["DOP853"]["gain_per_initial_a3"]
    assert abs(fixed_gain - archived_gain) < 1e-8
    root_transfer = adaptive(root)
    probe_transfers = [adaptive(scale) for scale in (0., 0.5, 1., 2., 10., 50., root)]
    determinant_error = max(abs(float(np.linalg.det(t)) - 1) for _, t in sweep)
    assert determinant_error < 1e-9
    result = {
        "model": "cubic axial x3 sector, fixed archived background and lower orders",
        "archived_paper_commit": "7198aeb0a22228c76333c3e62c6cb852f2b0ba1c",
        "background_shear_fraction": 0.01,
        "clock_span": [early, late],
        "reference_k": fixed_k,
        "gradient_coefficient_minimum_on_257_samples": min(
            coefficients(phi)[1] for phi in np.linspace(early, late, 257)
        ),
        "fixed_momentum_unit": momentum_unit,
        "zero_k_matrix": zero_k.tolist(),
        "baseline_coordinate_gain": fixed_gain,
        "archived_coordinate_gain": archived_gain,
        "baseline_momentum_gain": 9 * float(baseline[0, 1]),
        "coordinate_cancel_shift_per_momentum_shift": -float(baseline[0, 1] / baseline[0, 0]),
        "first_coordinate_zero": {
            "k_over_reference_k": root, "K_over_abs_H_at_reference": root / 2,
            "bracket": bracket, "radau_k_over_reference_k": root_radau,
            "midpoint_k_over_reference_k": root_midpoints,
            "endpoint_phase": endpoint_angle, "coordinate_gain": 9 * float(root_transfer[0, 0]),
            "momentum_gain": 9 * float(root_transfer[0, 1]),
        },
        "max_determinant_error_in_sweep": determinant_error,
        "probes": [
            {"k_over_reference_k": scale, "matrix": t.tolist()}
            for scale, t in zip((0., 0.5, 1., 2., 10., 50., root), probe_transfers, strict=True)
        ],
        "sweep": [
            {"k_over_reference_k": scale, "coordinate_gain": 9 * float(t[0, 0]),
             "momentum_gain": 9 * float(t[0, 1])}
            for scale, t in sweep
        ],
    }
    args.output.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    main()
