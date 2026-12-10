"""Separate numerical sensitivity from sensitivity to preparation history."""
from concurrent.futures import ProcessPoolExecutor
import json
import math
from pathlib import Path

import numpy as np

from cubic_wavenumber_brackets import (
    CALIBRATION, EARLY, HALF_WIDTH, MATCH, ROOT, discriminant, exit_coefficient,
    fit_basis, integrate, momentum_scale, prepare, projective_roots, reduced_rhs,
)

FACTORS = (0.7992187500000001, 0.7993750000000001, 0.8, 0.80015625)
CONTROLS = (("LSODA", EARLY), ("DOP853", EARLY-.01), ("DOP853", EARLY+.01))


def matching_transfer(rhs, start, method):
    # The linear block of the reduced system is independent of the higher state.
    columns = []
    for initial in np.eye(2):
        state = integrate(rhs, (start, MATCH), np.r_[initial, np.zeros(4)], method).y[:, -1]
        columns.append(state[:2])
    transfer = np.column_stack(columns)
    np.testing.assert_allclose(np.linalg.det(transfer), 1., rtol=8e-9, atol=8e-9)
    return transfer


def check(case):
    method, start = case
    reference = json.loads((ROOT/"smooth-exterior-bridge.json").read_text())
    end, k0, unit = (reference[key] for key in (
        "tensor_output_phi", "fixed_comoving_k", "canonical_momentum_unit",
    ))
    material, _, _ = prepare(method, HALF_WIDTH, min(EARLY,start), end)
    samples = {}

    def sample(factor):
        if factor in samples:
            return samples[factor]["discriminant"]
        k = k0*factor
        rhs = reduced_rhs(material, k, unit)
        scale = momentum_scale(material, MATCH, k, unit)
        transfer = matching_transfer(rhs, start, method)
        values = []
        for theta in CALIBRATION:
            target = np.array([math.cos(theta), scale*math.sin(theta)])
            initial_pair = np.linalg.solve(transfer, target)
            carried = integrate(rhs, (start, MATCH), np.r_[initial_pair, np.zeros(4)], method).y[:, -1]
            np.testing.assert_allclose(carried[:2]/[1.,scale], target/[1.,scale], rtol=8e-9, atol=8e-9)
            final = integrate(rhs, (MATCH, end), np.r_[target, carried[2:]], method).y[:, -1]
            values.append(exit_coefficient(final))
        basis = fit_basis(values)
        value = discriminant(basis)
        roots = projective_roots(basis)
        assert len(roots) == (3 if value > 0 else 1)
        samples[factor] = {"factor":factor, "discriminant":value,
                           "roots":roots, "basis":basis.tolist()}
        return value

    for factor in FACTORS:
        sample(factor)

    brackets = []
    if start != EARLY:
        low = 0.798
        high = 0.802
        mid = FACTORS[0] if start < EARLY else FACTORS[-1]
        if sample(low) > 0 and sample(mid) < 0 and sample(high) > 0:
            for left, right in ((low, mid), (mid, high)):
                left_sign = sample(left)
                while right-left > .0002:
                    midpoint = (left+right)/2
                    if sample(midpoint)*left_sign > 0:
                        left = midpoint
                    else:
                        right = midpoint
                brackets.append([left, right])
    return {"method":method, "start":start, "brackets":brackets, "samples":list(samples.values())}


def check_reset():
    factor = .8
    start = EARLY-.01
    reference = json.loads((ROOT/"smooth-exterior-bridge.json").read_text())
    end, k0, unit = (reference[key] for key in (
        "tensor_output_phi", "fixed_comoving_k", "canonical_momentum_unit",
    ))
    k = k0*factor
    method = "DOP853"
    material, _, _ = prepare(method, HALF_WIDTH, start, end)
    rhs = reduced_rhs(material, k, unit)
    scale = momentum_scale(material, MATCH, k, unit)
    transfer = matching_transfer(rhs, start, method)
    cases = {"carry": [], "reset_higher": []}
    for theta in CALIBRATION:
        target = np.array([math.cos(theta), scale*math.sin(theta)])
        earlier = np.linalg.solve(transfer, target)
        pivot = integrate(rhs, (start,EARLY), np.r_[earlier,np.zeros(4)], method).y[:, -1]
        for label, state in (("carry",pivot), ("reset_higher",np.r_[pivot[:2],np.zeros(4)])):
            matched = integrate(rhs, (EARLY,MATCH), state, method).y[:, -1]
            np.testing.assert_allclose(matched[:2]/[1.,scale],target/[1.,scale],rtol=8e-9,atol=8e-9)
            final = integrate(rhs, (MATCH,end), np.r_[target,matched[2:]], method).y[:, -1]
            cases[label].append(exit_coefficient(final))
    results = {}
    for label, values in cases.items():
        basis = fit_basis(values)
        results[label] = {"discriminant":discriminant(basis), "roots":projective_roots(basis),
                          "basis":basis.tolist()}
    return {"factor":factor, "clocks":[start,EARLY,MATCH], "results":results}


if __name__ == "__main__":
    with ProcessPoolExecutor(max_workers=3) as executor:
        sensitivity = list(executor.map(check, CONTROLS))
    print(json.dumps({"sensitivity": sensitivity, "reset_control": check_reset()},
                     indent=2, allow_nan=False))
