"""Independently project the fixed-polarization cubic tensor forcing."""

import argparse
import json
from pathlib import Path
import sys
from unittest.mock import patch

import mpmath as mp
import numpy as np


angle = 2 * np.pi * np.arange(32) / 32
cosine = np.cos(angle)
cosine2 = np.cos(2 * angle)
sine = np.sin(angle)
sine2 = np.sin(2 * angle)
modes = np.array([1, 1, 3])
coordinate_projector = np.cos(modes[:, None] * angle) * (2 / angle.size)
momentum_projector = modes[:, None] * np.sin(modes[:, None] * angle) * (2 / angle.size)


def project(A, v, K, F, G, homogeneous, second):
    """Project Hamiltonian velocity and momentum flux at order epsilon cubed."""
    volume, axial, lapse0 = homogeneous
    scalar, lapse2, divergence = second
    tensor_gradient = -A * sine
    momentum = v * cosine
    shift = divergence * sine2 / 2
    volume2 = 2 * scalar * cosine2
    lapse_profile2 = lapse2 * cosine2

    velocity = np.vstack((
        (lapse0 - volume) * momentum,
        (lapse_profile2 - volume2) * momentum + shift * tensor_gradient,
        (lapse_profile2 - volume2) * momentum + shift * tensor_gradient,
    ))
    flux0 = K**2 * (F * (volume - 2 * axial) + G * lapse0) * tensor_gradient
    flux2 = K**2 * (F * volume2 + G * lapse_profile2) * tensor_gradient + shift * momentum
    flux = np.vstack((flux0, flux2, flux2))
    return np.column_stack((
        np.einsum("ij,ij->i", coordinate_projector, velocity),
        np.einsum("ij,ij->i", momentum_projector, flux),
    ))


def exact_projection(eps, mode, A, v, K, X, volume, axial, lapse0, scalar, lapse2, divergence):
    """Coefficient estimate from unexpanded metric factors and the nonlinear lapse."""
    size = 64
    v_sum, p_sum = mp.mpf(0), mp.mpf(0)
    F = 1 + 2_000_000 * X**3
    for index in range(size):
        u = 2 * mp.pi * index / size
        cos2 = mp.cos(2 * u)
        lapse = 1 + eps**2 * (lapse0 + lapse2 * cos2)
        dlog_volume = eps**2 * (volume + 2 * scalar * cos2)
        dlog_axis = eps**2 * axial
        shift = eps**2 * divergence * mp.sin(2 * u) / 2
        t_u = -eps * A * mp.sin(u)
        p = eps * v * mp.cos(u)
        curvature_coefficient = 1 + 2_000_000 * (X / lapse**2)**3
        velocity = lapse * mp.exp(-dlog_volume) * p + shift * t_u
        flux = K**2 * lapse * curvature_coefficient * mp.exp(dlog_volume - 2 * dlog_axis) * t_u + shift * p
        v_sum += (velocity - p) * mp.cos(mode * u)
        p_sum += (flux - K**2 * F * t_u) * mode * mp.sin(mode * u)
    return tuple(value * 2 / (size * eps**3) for value in (v_sum, p_sum))


def coefficient_checks(published):
    # Distinct amplitudes, products, and wavelengths; include a zero wavenumber.
    points = [
        (.21, -.34, .08, .005, .031, -.12, .08, -.022, .04, -.07),
        (-.19, .22, .4, .008, -.17, .11, -.03, .12, -.17, .09),
        (.11, .18, 0., .02, .17, -.07, .09, -.03, .08, -.1),
        (.22, -.18, .12, .012, .0, .0, .0, .09, .0, .0),
        (.19, .22, .11, .006, .0, .0, .0, .0, -.08, .0),
        (-.24, .17, .15, .004, .0, .0, .0, .0, .0, .12),
    ]
    results = []
    with mp.workdps(65):
        epsilon = mp.mpf(2)**-15
        for A, v, K, X, *fields in points:
            homogeneous, second = fields[:3], fields[3:]
            F, G = 1 + 2_000_000 * X**3, 1 - 10_000_000 * X**3
            projected = project(A, v, K, F, G, homogeneous, second)
            expected = np.array(published(A, v, K, F, G, homogeneous, second))
            exact_rows = []
            parameters = tuple(mp.mpf(str(x)) for x in (A, v, K, X))
            for index, mode in enumerate(modes):
                active = [*homogeneous, 0, 0, 0] if index == 0 else [0, 0, 0, *second]
                active = tuple(mp.mpf(str(x)) for x in active)
                raw = exact_projection(epsilon, int(mode), *parameters, *active)
                finer = exact_projection(epsilon / 2, int(mode), *parameters, *active)
                exact_rows.append([float((4 * fine - coarse) / 3) for coarse, fine in zip(raw, finer, strict=True)])
            exact = np.array(exact_rows)
            np.testing.assert_allclose(projected, expected, atol=2e-16, rtol=2e-13)
            np.testing.assert_allclose(projected, exact, atol=2e-16, rtol=2e-13)
            results.append({
                "inputs": [A, v, K, X, *fields],
                "unexpanded_projection": exact.tolist(),
                "projected": projected.tolist(),
                "published": expected.tolist(),
                "max_exact_delta": float(np.max(np.abs(exact-projected))),
                "max_published_delta": float(np.max(np.abs(expected-projected))),
            })
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paper", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    sys.path.insert(0, str(args.paper.resolve() / "code"))
    import tensor_feedback
    from tensor_state_transport import ATOL, run

    published = tensor_feedback.tensor_sources
    checks = coefficient_checks(published)
    observed = {"calls": 0, "max_scaled_pointwise_delta": 0.0, "max_absolute_pointwise_delta": 0.0}

    def checked_projection(*arguments):
        calculated = project(*arguments)
        baseline = np.asarray(published(*arguments))
        delta = np.abs(calculated - baseline)
        observed["calls"] += 1
        observed["max_absolute_pointwise_delta"] = max(observed["max_absolute_pointwise_delta"], float(delta.max()))
        observed["max_scaled_pointwise_delta"] = max(
            observed["max_scaled_pointwise_delta"], float(delta.max() / (1e-24 + np.abs(baseline).max()))
        )
        return calculated

    with patch.object(tensor_feedback, "tensor_sources", checked_projection):
        actual = run()
    assert observed["max_scaled_pointwise_delta"] < 1e-12, observed
    archived = json.loads((args.paper / "data" / "transport-replay.json").read_text())
    methods = {}
    for method, row in actual["methods"].items():
        baseline = archived["methods"][method]
        state_delta = np.abs(np.asarray(row["direct_exit_state"]) - baseline["direct_exit_state"])
        state_tolerance = 1000 * ATOL + 1e-9 * np.abs(baseline["direct_exit_state"])
        max_scaled_state = float(np.max(state_delta / state_tolerance))
        assert max_scaled_state <= 1, (method, state_delta, state_tolerance)
        np.testing.assert_allclose(
            [cut["curvature"] for cut in row["cuts"]],
            [cut["curvature"] for cut in baseline["cuts"]], rtol=1e-9, atol=1e-14
        )
        metrics = ("curvature", "reset_curvature", "gain_per_initial_a3", "cancelling_initial_a3", "cancelled_curvature")
        changes = {key: abs(row[key] - baseline[key]) for key in metrics}
        for key in metrics:
            np.testing.assert_allclose(row[key], baseline[key], rtol=1e-9, atol=1e-14)
        methods[method] = {
            "absolute_delta": changes,
            "direct_curvature": row["curvature"],
            "reset_curvature": row["reset_curvature"],
            "max_exit_state_scaled_delta": max_scaled_state,
            "max_restart_curvature_delta": max(abs(real["curvature"] - ref["curvature"])
                                               for real, ref in zip(row["cuts"], baseline["cuts"], strict=True)),
        }
    report = {
        "scope": "independent tensor forcing projection; shared published background and lower-order fields",
        "sample_inputs": ["A", "v", "K", "X", "w", "eta0", "alpha0", "Z", "alpha2", "xi2"],
        "points": checks, "trajectory": observed, "methods": methods,
    }
    args.output.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    main()
