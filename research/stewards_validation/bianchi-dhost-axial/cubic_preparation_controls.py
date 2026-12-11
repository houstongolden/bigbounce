"""Distinguish changing the incoming linear wave from deleting higher orders."""
import argparse
import json
import math

import numpy as np
from scipy.integrate import solve_ivp

from cubic_exterior_transfer import ROOT, curvature, prepare
from tensor_feedback import feedback_equations_for_material

START = -5.5
CHECKPOINTS = (-5.1, -4.7)
HALF_WIDTH = .02
TOLERANCE = {"DOP853": 1e-13, "LSODA": 5e-14, "Radau": 2e-11}


def integrate(rhs, span, initial, method, *, dense=False, sample=None):
    rtol = TOLERANCE[method]
    if method == "LSODA" and sample is None:
        sample = [span[-1]]
    run = solve_ivp(rhs, span, initial, method=method, rtol=rtol, atol=rtol/100,
                    dense_output=dense, t_eval=sample)
    if not run.success:
        raise RuntimeError(run.message)
    return run


def momentum_scale(material, clock, k, unit):
    _, _, volume, terms, _, _ = material(clock)
    _, _, _, _, f, _, inverse_axis_squared, _ = terms
    return volume*k*math.sqrt(f*inverse_axis_squared)/unit


def controls(carry, unit_pair, scale):
    retained_linear, retained_higher = carry[:2], carry[2:]
    zero = np.zeros_like(retained_higher)
    radius = math.hypot(retained_linear[0], retained_linear[1]/scale)
    return radius, {
        "full_carry": carry,
        "clear_higher": np.r_[retained_linear, zero],
        "replace_linear": np.r_[unit_pair, retained_higher],
        "fresh": np.r_[unit_pair, zero],
        "unit_radius_carried_phase": np.r_[retained_linear/radius, zero],
        "carried_radius_fresh_phase": np.r_[unit_pair*radius, zero],
    }


def scan(method):
    reference = json.loads((ROOT/"smooth-exterior-bridge.json").read_text())
    sensitivity = json.loads((ROOT/"cubic-sensitivity.json").read_text())
    end, k, unit = (reference[key] for key in (
        "tensor_output_phi", "fixed_comoving_k", "canonical_momentum_unit",
    ))
    h_unit = json.loads((ROOT/"tensor-state-transport.json").read_text())["fixed_hubble_unit"]
    material, _, _ = prepare("DOP853", HALF_WIDTH, START, end)
    rhs, _ = feedback_equations_for_material(material, h_unit, unit, k)
    rows = []
    start_scale = momentum_scale(material, START, k, unit)
    for phase, template in (("displacement", np.array([1., 0.])), ("velocity", np.array([0., 1.]))):
        initial = template * np.array([1., start_scale])
        sample = [*CHECKPOINTS, end] if method == "LSODA" else None
        full = integrate(rhs, (START, end), np.r_[initial, np.zeros(12)], method,
                         dense=sample is None, sample=sample)
        direct, *_ = curvature(full.y[:, -1])
        np.testing.assert_allclose(direct, sensitivity[1]["results"][phase]["total"], rtol=3e-6, atol=1e-7)
        for index, (clock, anchor) in enumerate(zip(CHECKPOINTS, (0, 2), strict=True)):
            carry = full.y[:, index] if sample is not None else full.sol(clock)
            scale = momentum_scale(material, clock, k, unit)
            unit_pair = template * np.array([1., scale])
            radius, inputs = controls(carry, unit_pair, scale)
            outputs = {}
            for label, state in inputs.items():
                outgoing = integrate(rhs, (clock, end), state, method).y[:, -1]
                coefficient, *_ = curvature(outgoing)
                outputs[label] = float(coefficient)
                if label == "full_carry":
                    np.testing.assert_allclose(outgoing, full.y[:, -1], rtol=4e-7, atol=1e-8)
            np.testing.assert_allclose(outputs["fresh"], sensitivity[anchor]["results"][phase]["total"],
                                       rtol=3e-6, atol=1e-7)
            np.testing.assert_allclose(outputs["unit_radius_carried_phase"]*radius**3,
                                       outputs["clear_higher"], rtol=4e-7, atol=1e-7)
            np.testing.assert_allclose(outputs["fresh"]*radius**3,
                                       outputs["carried_radius_fresh_phase"], rtol=4e-7, atol=1e-7)
            rows.append({
                "phase": phase,
                "restart_phi": clock,
                "direct": float(direct),
                "carried_pair": carry[:2].tolist(),
                "local_phase": math.atan2(carry[1]/scale, carry[0]),
                "local_radius": radius,
                "outgoing": outputs,
                "reset_interaction": (outputs["fresh"] - outputs["replace_linear"]
                                      - outputs["clear_higher"] + outputs["full_carry"]),
            })
    for displacement, velocity in zip(rows[:2], rows[2:], strict=True):
        assert displacement["restart_phi"] == velocity["restart_phi"]
        transfer = np.column_stack((displacement["carried_pair"], velocity["carried_pair"]))
        np.testing.assert_allclose(np.linalg.det(transfer)/start_scale, 1., rtol=5e-9, atol=1e-10)
    return {"start_phi": START, "end_phi": end, "fixed_k": k, "half_width": HALF_WIDTH, "results": rows}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--method", choices=TOLERANCE, default="DOP853")
    args = parser.parse_args()
    print(json.dumps({args.method: scan(args.method)}, indent=2, allow_nan=False))
