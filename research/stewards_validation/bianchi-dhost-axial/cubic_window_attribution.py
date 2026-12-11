"""Attribute the exit 3k curvature to finite-clock forcing windows."""
import json
import math

import numpy as np
from scipy.integrate import solve_ivp

from cubic_exterior_transfer import ROOT, prepare, curvature
from second_harmonic_response import auxiliary_sources, regular_scalar
from tensor_feedback import feedback_equations_for_material, tensor_sources

SECTOR = np.array([6, 7, 12, 13])
ZERO = (0., 0., 0.)
WINDOWS = ("before_bridge", "bridge", "after_bridge")


def integrate(rhs, span, initial, dense=False, *, tolerance=8e-13):
    result = solve_ivp(rhs, span, initial, method="DOP853",
                       rtol=tolerance, atol=tolerance/100, dense_output=dense)
    if not result.success:
        raise RuntimeError(result.message)
    return result


def four_coordinate_operator(material, wave, k, unit):
    def coefficients(phi):
        _, y, volume, terms, _, _ = material(phi)
        D, C, B, delta, F, G, inverse_axis_sq, _ = terms
        K = k * math.sqrt(inverse_axis_sq)
        A, P = wave(phi)
        v = P*unit/volume
        inputs = (D, C, B, delta, F, G, 4*K*K)

        def sector(state, sources):
            Z, Pz, a3, p3 = state
            dZ, dPz, lapse, shift, _ = regular_scalar(Z, Pz*unit/volume, inputs, sources)
            da, dp = tensor_sources(A, v, K, F, G, ZERO, (Z, lapse, shift))[-1]
            return np.array([dZ, dPz*volume/unit, p3*unit/volume + da,
                             volume/unit*(-9*F*K*K*a3 + dp)])/y

        # Evaluate the homogeneous columns with the pair forcing explicitly zero.
        # The affine source includes the driven lapse and shift from the pair.
        matrix = np.column_stack([sector(column, ZERO) for column in np.eye(4)])
        source = sector(np.zeros(4), auxiliary_sources(A, v, K, F, G))
        return matrix, source
    return coefficients


def replay_windowed(material, clocks, h_unit, unit, k, initial, windows=WINDOWS, *, tolerance=8e-13):
    start, end = clocks[0], clocks[-1]
    left, right = clocks[-3:-1]
    window_count = len(windows)
    rhs, _ = feedback_equations_for_material(material, h_unit, unit, k)
    full = integrate(rhs, (start, end), np.r_[initial, np.zeros(12)], dense=True,
                     tolerance=tolerance)
    expected, *_ = curvature(full.y[:, -1])
    coefficients = four_coordinate_operator(material, lambda phi: full.sol(phi)[:2], k, unit)
    projection = np.array([2*full.y[0, -1], 0., 9., 0.])
    spans = list(zip(clocks[:-1], clocks[1:], strict=True))

    for phi in np.r_[clocks, (left+right)/2, 0.]:
        matrix, source = coefficients(phi)
        state = full.sol(phi)
        np.testing.assert_allclose(matrix@state[SECTOR]+source, rhs(phi,state)[SECTOR],
                                   rtol=3e-9, atol=3e-9)

    def advance(phi, stacked, active):
        matrix, source = coefficients(phi)
        rates = matrix@stacked.reshape(4, window_count)
        rates[:, active] += source
        return rates.ravel()

    state = np.zeros(4*window_count)
    for index, span in enumerate(spans):
        state = integrate(lambda phi, stack: advance(phi, stack, index), span, state, tolerance=tolerance).y[:, -1]
    separated = state.reshape(4, window_count)
    forward = projection@separated
    np.testing.assert_allclose(separated.sum(axis=1), full.y[SECTOR, -1], rtol=2e-7, atol=2e-8)

    def backward(phi, dual):
        matrix, source = coefficients(phi)
        weight = dual[:4]
        return np.r_[-matrix.T@weight, -weight@source]

    weight = projection
    reverse = []
    for lo, hi in reversed(spans):
        dual = integrate(backward, (hi, lo), np.r_[weight, 0.], tolerance=tolerance).y[:, -1]
        weight = dual[:4]
        reverse.append(float(dual[4]))
    reverse = reverse[::-1]
    np.testing.assert_allclose(forward, reverse, rtol=3e-7, atol=3e-8)
    np.testing.assert_allclose(forward.sum(), expected, rtol=2e-7, atol=2e-8)
    return {
        "total": float(expected),
        "forward": dict(zip(windows, forward.tolist(), strict=True)),
        "adjoint": dict(zip(windows, reverse, strict=True)),
    }


def scan():
    bridge = json.loads((ROOT/"smooth-exterior-bridge.json").read_text())
    reference = json.loads((ROOT/"cubic-exterior-transfer.json").read_text())
    h_unit = json.loads((ROOT/"tensor-state-transport.json").read_text())["fixed_hubble_unit"]
    start, end, k, unit = (bridge[key] for key in (
        "tensor_input_phi", "tensor_output_phi", "fixed_comoving_k", "canonical_momentum_unit",
    ))
    rows = []
    for width in (.01, .02):
        material, left, right = prepare("DOP853", width, start, end)
        for parent in reference["results"]["DOP853"]:
            if parent["half_width"] != width:
                continue
            row = replay_windowed(material, (start,left,right,end), h_unit, unit, k, parent["initial_pair"])
            np.testing.assert_allclose(row["total"], parent["outgoing_third_harmonic"], rtol=3e-5, atol=1e-7)
            np.testing.assert_allclose(row["forward"]["after_bridge"],
                                       parent["reset_higher_orders_curvature"], rtol=3e-5, atol=1e-7)
            rows.append({"half_width": width, "phase": parent["phase"], "windows": [start,left,right,end], **row})
    return {"fixed_k": k, "results": rows}


if __name__ == "__main__":
    print(json.dumps(scan(), indent=2, allow_nan=False))
