"""Compare phase maps at matched linear state with different prior forcing."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import json
import math

import numpy as np

from cubic_exterior_transfer import ROOT, curvature, prepare
from cubic_phase_map import angular_value, fit_basis, zeros_in_half_turn, CALIBRATION
from cubic_preparation_controls import HALF_WIDTH, integrate, momentum_scale
from cubic_window_attribution import SECTOR, four_coordinate_operator
from tensor_feedback import feedback_equations_for_material

EARLY, MATCH = -5.5, -5.1
WAVENUMBER_FACTORS = (.8, 1., 1.2)
PROBE_PHASES = (.31, 1.2, 2.33)
BRACKET = .008


def linear_transfer(material, k, unit):
    def rhs(phi, flattened):
        _, y, volume, terms, _, _ = material(phi)
        _, _, _, _, tensor, _, inverse_axis_sq, _ = terms
        transport = np.array([[0., unit/volume],
                              [-volume*tensor*k*k*inverse_axis_sq/unit, 0.]])/y
        return (transport@flattened.reshape(2, 2)).ravel()
    transfer = integrate(rhs, (EARLY, MATCH), np.eye(2).ravel(), "DOP853").y[:, -1].reshape(2, 2)
    np.testing.assert_allclose(np.linalg.det(transfer), 1., rtol=4e-10, atol=2e-12)
    return transfer


def summarize_cubic(values, evaluate, mode):
    basis = fit_basis(values)
    scale = max(abs(basis))
    residuals = []
    for theta in PROBE_PHASES:
        direct = evaluate(theta)[mode]
        model = angular_value(basis, theta)
        assert abs(direct-model) < 4e-7*scale
        residuals.append({"theta": theta, "direct": direct, "cubic": model})
    roots = []
    for theta in zeros_in_half_turn(basis):
        left, right = (evaluate(probe)[mode] for probe in (theta-BRACKET, theta+BRACKET))
        assert left*right < 0
        roots.append({"theta": theta, "left": left, "right": right})
    assert len(roots) in (1, 3)
    a, b, c, d = basis
    rms = math.sqrt((5*a*a+b*b+c*c+5*d*d+2*a*c+2*b*d)/16)
    return {"coefficients": basis.tolist(), "uniform_phase_rms": rms,
            "half_turn_roots": roots, "nonfit_checks": residuals}


def configuration(factor):
    bridge = json.loads((ROOT/"smooth-exterior-bridge.json").read_text())
    end, k0, unit = (bridge[key] for key in (
        "tensor_output_phi", "fixed_comoving_k", "canonical_momentum_unit",
    ))
    h_unit = json.loads((ROOT/"tensor-state-transport.json").read_text())["fixed_hubble_unit"]
    k = k0*factor
    material, _, _ = prepare("DOP853", HALF_WIDTH, EARLY, end)
    rhs, _ = feedback_equations_for_material(material, h_unit, unit, k)
    transfer = linear_transfer(material, k, unit)
    local_scale = momentum_scale(material, MATCH, k, unit)
    return material, rhs, transfer, local_scale, end, k, unit


def scan(factor):
    _, rhs, transfer, local_scale, end, k, _ = configuration(factor)
    receipts = {}

    def both(theta):
        if theta not in receipts:
            target = np.array([math.cos(theta), local_scale*math.sin(theta)])
            earlier = np.linalg.solve(transfer, target)
            carried = integrate(rhs, (EARLY, MATCH), np.r_[earlier, np.zeros(12)], "DOP853").y[:, -1]
            np.testing.assert_allclose(carried[:2]/[1.,local_scale], target/[1.,local_scale],
                                       rtol=8e-9, atol=8e-9)
            history = integrate(rhs, (MATCH,end), np.r_[target, carried[2:]], "DOP853").y[:, -1]
            fresh = integrate(rhs, (MATCH,end), np.r_[target, np.zeros(12)], "DOP853").y[:, -1]
            np.testing.assert_allclose(history[:2], fresh[:2], rtol=5e-9, atol=1e-8)
            receipts[theta] = {"history": float(curvature(history)[0]), "fresh": float(curvature(fresh)[0])}
        return receipts[theta]

    basis_values = [both(theta) for theta in CALIBRATION]
    result = {mode: summarize_cubic([value[mode] for value in basis_values], both, mode)
              for mode in ("history", "fresh")}
    if factor == 1.:
        archived = json.loads((ROOT/"cubic-phase-map.json").read_text())[1]["coefficients"]
        np.testing.assert_allclose(result["fresh"]["coefficients"], archived, rtol=3e-7, atol=1e-7)
    return {"wavenumber_factor": factor, "fixed_k": k, "early_phi": EARLY, "match_phi": MATCH,
            "output_phi": end, "transfer_determinant": float(np.linalg.det(transfer)),
            "root_bracket_half_width": BRACKET, "results": result}


def check_memory(factor):
    material, rhs, transfer, scale, end, k, unit = configuration(factor)
    theta = PROBE_PHASES[0]
    target = np.array([math.cos(theta), scale*math.sin(theta)])
    earlier = np.linalg.solve(transfer, target)
    initial = integrate(rhs, (EARLY, MATCH), np.r_[earlier, np.zeros(12)], "DOP853").y[:, -1]
    history = integrate(rhs, (MATCH, end), np.r_[target, initial[2:]], "DOP853", dense=True)
    fresh = integrate(rhs, (MATCH, end), np.r_[target, np.zeros(12)], "DOP853")
    coefficients = four_coordinate_operator(material, lambda clock: history.sol(clock)[:2], k, unit)

    def homogeneous(clock, state):
        matrix, _ = coefficients(clock)
        return matrix@state

    response = integrate(homogeneous, (MATCH,end), initial[SECTOR], "DOP853").y[:, -1]
    projection = np.array([2*history.y[0,-1], 0., 9., 0.])
    predicted = float(projection@response)
    measured = float(curvature(history.y[:, -1])[0]-curvature(fresh.y[:, -1])[0])
    np.testing.assert_allclose(predicted, measured, rtol=2e-7, atol=2e-7)
    start_scale = momentum_scale(material, EARLY, k, unit)
    normalized_transfer = np.diag([1., 1./scale])@transfer@np.diag([1., start_scale])
    return {"wavenumber_factor": factor, "theta": theta, "measured_difference": measured,
            "homogeneous_prediction": predicted,
            "normalized_condition_number": float(np.linalg.cond(normalized_transfer))}


def independent_longer_mode():
    factor = WAVENUMBER_FACTORS[0]
    _, rhs, transfer, scale, end, _, _ = configuration(factor)
    samples = {"history": [], "fresh": []}
    for theta in CALIBRATION:
        target = np.array([math.cos(theta), scale*math.sin(theta)])
        earlier = np.linalg.solve(transfer, target)
        carried = integrate(rhs, (EARLY, MATCH), np.r_[earlier, np.zeros(12)], "LSODA").y[:, -1]
        np.testing.assert_allclose(carried[:2]/[1.,scale], target/[1.,scale],
                                   rtol=8e-8, atol=8e-8)
        for mode, state in (("history", carried[2:]), ("fresh", np.zeros(12))):
            final = integrate(rhs, (MATCH,end), np.r_[target,state], "LSODA").y[:, -1]
            samples[mode].append(float(curvature(final)[0]))
    original = json.loads((ROOT/"cubic-phase-history.json").read_text())[0]
    results = {}
    for mode, values in samples.items():
        basis = fit_basis(values)
        previous = original["results"][mode]
        np.testing.assert_allclose(basis, previous["coefficients"], rtol=5e-6, atol=5e-5)
        angles = zeros_in_half_turn(basis)
        np.testing.assert_allclose(angles, [row["theta"] for row in previous["half_turn_roots"]],
                                   rtol=0., atol=2e-6)
        results[mode] = {"coefficients": basis.tolist(), "half_turn_roots": angles}
    return {"wavenumber_factor": factor, "method": "LSODA", "results": results}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--check-memory", action="store_true")
    modes.add_argument("--check-longer-mode", action="store_true")
    args = parser.parse_args()
    if args.check_longer_mode:
        result = independent_longer_mode()
    else:
        for_case = check_memory if args.check_memory else scan
        with ProcessPoolExecutor(max_workers=3) as pool:
            result = list(pool.map(for_case, WAVENUMBER_FACTORS))
    print(json.dumps(result, indent=2, allow_nan=False))
