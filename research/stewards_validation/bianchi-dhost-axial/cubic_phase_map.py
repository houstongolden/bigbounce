"""Map the outgoing third harmonic over real classical initial phases."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import json
import math

import numpy as np

from cubic_exterior_transfer import ROOT, curvature, prepare
from cubic_preparation_controls import HALF_WIDTH, integrate, momentum_scale
from tensor_feedback import feedback_equations_for_material

STARTS = (-5.5, -5.1, -4.7)
CALIBRATION = (0., math.pi/2, math.pi/4, -math.pi/4)
HELD_OUT = (.3, 1.1, 2.4, .3 + math.pi)
BRACKET_RADIUS = .01


def fit_basis(values):
    a, d, plus, minus = values
    sum_bc = 2*math.sqrt(2)*plus-a-d
    difference_cb = 2*math.sqrt(2)*minus-a+d
    return np.array([a, (sum_bc-difference_cb)/2, (sum_bc+difference_cb)/2, d])


def angular_value(basis, theta):
    c, s = math.cos(theta), math.sin(theta)
    return float(basis@np.array([c**3, c*c*s, c*s*s, s**3]))


def zeros_in_half_turn(basis):
    # This dataset has a nonzero vertical-axis coefficient. At general d=0
    # the tangent chart would need a separate root at theta=pi/2.
    assert abs(basis[-1]) > 1e-6*np.max(np.abs(basis))
    tangents = np.roots(basis[::-1])
    angles = [math.atan(float(root.real)) % math.pi for root in tangents if abs(root.imag) < 1e-10]
    return sorted(angles)


def phase_integrator(start, method):
    bridge = json.loads((ROOT/"smooth-exterior-bridge.json").read_text())
    h_unit = json.loads((ROOT/"tensor-state-transport.json").read_text())["fixed_hubble_unit"]
    end, k, unit = (bridge[key] for key in (
        "tensor_output_phi", "fixed_comoving_k", "canonical_momentum_unit",
    ))
    material, _, _ = prepare("DOP853", HALF_WIDTH, start, end)
    rhs, _ = feedback_equations_for_material(material, h_unit, unit, k)
    p_unit = momentum_scale(material, start, k, unit)

    def measure(theta):
        initial = np.r_[math.cos(theta), math.sin(theta)*p_unit, np.zeros(12)]
        solved = integrate(rhs, (start, end), initial, method)
        value, *_ = curvature(solved.y[:, -1])
        return float(value)

    return measure, p_unit, end, k


def scan(start):
    measure, p_unit, end, k = phase_integrator(start, "DOP853")
    sensitivity = json.loads((ROOT/"cubic-sensitivity.json").read_text())

    measured = [measure(theta) for theta in CALIBRATION]
    reference = next(row for row in sensitivity if row["input_phi"] == start and row["k"] == k
                     and row["switch_steepness"] == 1.)
    np.testing.assert_allclose(measured[:2],
        [reference["results"][phase]["total"] for phase in ("displacement", "velocity")],
        rtol=3e-6, atol=1e-7)
    basis = fit_basis(measured)
    scale = float(np.max(np.abs(basis)))
    holdout = []
    for theta in HELD_OUT:
        model, result = angular_value(basis, theta), measure(theta)
        assert abs(model-result) < 2e-7*scale
        holdout.append({"theta": theta, "cubic": model, "direct": result})

    roots = []
    for root in zeros_in_half_turn(basis):
        theta = (root-BRACKET_RADIUS, root, root+BRACKET_RADIUS)
        values = [measure(point) for point in theta]
        assert values[0]*values[-1] < 0, (start, root, values)
        assert abs(values[1]) < 2e-7*scale
        roots.append({"theta": root, "left": values[0], "at_root": values[1], "right": values[2]})
    assert len(roots) in (1, 3)
    return {
        "input_phi": start,
        "output_phi": end,
        "fixed_k": k,
        "half_width": HALF_WIDTH,
        "initial_momentum_scale": p_unit,
        "basis_order": ["A^3", "A^2 B", "A B^2", "B^3"],
        "coefficients": basis.tolist(),
        "calibration": dict(zip(map(str, CALIBRATION), measured, strict=True)),
        "held_out": holdout,
        "root_bracket_half_width": BRACKET_RADIUS,
        "half_turn_roots": roots,
    }


def verify_independent(row):
    measure, _, _, _ = phase_integrator(row["input_phi"], "LSODA")
    scale = max(map(abs, row["coefficients"]))
    delta = row["root_bracket_half_width"]
    checks = []
    for root in row["half_turn_roots"]:
        theta = root["theta"]
        left, at, right = (measure(point) for point in (theta-delta, theta, theta+delta))
        assert left*root["left"] > 0 and right*root["right"] > 0
        assert abs(at) < 2e-7*scale
        checks.append({"theta": theta, "left": left, "at_root": at, "right": right})
    return {"input_phi": row["input_phi"], "half_turn_roots": checks}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify-lsoda", action="store_true")
    args = parser.parse_args()
    with ProcessPoolExecutor(max_workers=3) as pool:
        if args.verify_lsoda:
            predicted = json.loads((ROOT/"cubic-phase-map.json").read_text())
            result = list(pool.map(verify_independent, predicted))
        else:
            result = list(pool.map(scan, STARTS))
    print(json.dumps(result, indent=2, allow_nan=False))
