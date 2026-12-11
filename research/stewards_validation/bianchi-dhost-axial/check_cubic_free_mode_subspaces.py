"""Test repeated-root sensitivity for scalar and tensor mode pairs separately."""

import argparse
import json
import math
from pathlib import Path

import numpy as np
from numpy.polynomial import Polynomial

from cubic_common_free_modes import rows
from cubic_incoming_cutoff import projective_roots
from verify_cubic_common_free_modes import interior_roots


def chart_candidates(baseline, responses, *, reciprocal):
    f = Polynomial(baseline)
    a, b = (Polynomial(response) for response in responses)
    determinant = a * b.deriv() - a.deriv() * b
    first = b * f.deriv() - b.deriv() * f
    second = a.deriv() * f - a * f.deriv()
    numerator = first**2 + second**2
    stationary = numerator.deriv() * determinant - 2 * numerator * determinant.deriv()
    stationary = stationary.trim(1e-13 * max(abs(stationary.coef)))

    def phase(tangent):
        return (math.atan2(1., tangent) if reciprocal else math.atan(tangent)) % math.pi

    singular = []
    for tangent in interior_roots(determinant):
        matrix = np.array([[a(tangent), b(tangent)], [a.deriv()(tangent), b.deriv()(tangent)]])
        target = -np.array([f(tangent), f.deriv()(tangent)])
        solution = np.linalg.lstsq(matrix, target, rcond=1e-9)[0]
        residual = np.linalg.norm(matrix @ solution - target) / np.linalg.norm(target)
        assert residual > 1e-8, "a rank-deficient phase must be evaluated as a candidate"
        singular.append({"phase": phase(tangent), "relative_incompatibility": float(residual)})

    points = [-1., 0., 1., *interior_roots(stationary)]
    candidates = []
    for tangent in points:
        assert abs(determinant(tangent)) > 1e-10 * max(abs(determinant.coef))
        amplitudes = np.array([first(tangent), second(tangent)]) / determinant(tangent)
        candidates.append((float(np.linalg.norm(amplitudes)), phase(tangent), amplitudes))
    return candidates, singular


def minimize(baseline, responses):
    forward, forward_poles = chart_candidates(baseline, responses, reciprocal=False)
    reverse, reverse_poles = chart_candidates(baseline[::-1], responses[:, ::-1], reciprocal=True)
    norm, phase, amplitudes = min(forward + reverse, key=lambda item: item[0])
    change = amplitudes @ responses
    np.testing.assert_allclose(rows(phase) @ (baseline + change), 0., atol=1e-8 * max(abs(baseline)))
    counts = [len(projective_roots(baseline + fraction * change)) for fraction in (.99, 1.01)]
    assert counts == [1, 3]
    return {
        "norm": norm,
        "phase": phase,
        "mode_amplitudes": amplitudes.tolist(),
        "roots_at_99_and_101_percent": counts,
        "rank_loss_phases": forward_poles + reverse_poles,
        "stationary_points_and_endpoints_checked": len(forward) + len(reverse),
    }


def analyze(analysis, baseline):
    assert analysis["factor"] == baseline["factor"]
    responses = np.array(analysis["response_basis"])
    assert analysis["modes"] == ["scalar_real", "scalar_imaginary", "tensor_real", "tensor_imaginary"]
    results = []
    for fitted, common in zip(baseline["maps"], analysis["root_change_estimates"], strict=True):
        assert fitted["clock"] == common["start"]
        basis = np.array(fitted["basis"])
        results.append({
            "start": fitted["clock"],
            "full_mode_norm": common["norm"],
            "scalar": minimize(basis, responses[:2]),
            "tensor": minimize(basis, responses[2:]),
        })
    return {"factor": analysis["factor"], "reference_clock": analysis["reference_clock"], "results": results}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("analysis", type=Path)
    parser.add_argument("baseline", type=Path)
    args = parser.parse_args()
    print(json.dumps(analyze(json.loads(args.analysis.read_text()), json.loads(args.baseline.read_text())),
                     indent=2, allow_nan=False))
