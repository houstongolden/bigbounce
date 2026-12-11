"""Carry the exact-versus-truncated tensor seed difference across each phase map."""

import argparse
import json
import math
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp

from cubic_exact_kinetic_seed import kinetic_boundary
from cubic_exact_kinetic_tensor import kinetic_bessel_boundary
from cubic_incoming_cutoff import CALIBRATION, CLOCKS, HALF_WIDTH, MATCH, ROOT, fit_basis, prepare, projective_roots
from cubic_preparation_controls import momentum_scale
from summarize_cubic_exterior_boundary import peak, values


def analyze(baseline, direct_replays):
    factor = baseline["factor"]
    bridge = json.loads((ROOT/"smooth-exterior-bridge.json").read_text())
    end = bridge["tensor_output_phi"]
    k = factor * bridge["fixed_comoving_k"]
    unit = bridge["canonical_momentum_unit"]
    material, _, _ = prepare("DOP853", HALF_WIDTH, min(CLOCKS), end)
    scale = momentum_scale(material, MATCH, k, unit)

    def rates(phi):
        _, velocity, volume, terms, _, _ = material(phi)
        drift = unit*scale/volume
        restoring = terms[4]*k*k*terms[6]/drift
        return drift/velocity, restoring/velocity

    def linear_rhs(phi, stacked):
        drift, restoring = rates(phi)
        amplitude, momentum = stacked.reshape(2, 2)
        return np.r_[drift*momentum, -restoring*amplitude]

    def tensor_adjoint(phi, weight):
        drift, restoring = rates(phi)
        return 9*restoring*weight[1], -drift*weight[0]

    clocks = [row["clock"] for row in baseline["maps"]]
    linear = solve_ivp(linear_rhs, (MATCH, min(clocks)), np.eye(2).ravel(),
                       method="DOP853", rtol=3e-11, atol=3e-13, t_eval=clocks)
    adjoint = solve_ivp(tensor_adjoint, (end, min(clocks)), [9., 0.],
                        method="DOP853", rtol=3e-11, atol=3e-13, t_eval=clocks)
    assert linear.success and adjoint.success
    maps = []
    corrections = []
    for fitted, linear_map, weights in zip(baseline["maps"], linear.y.T, adjoint.y.T, strict=True):
        clock = fitted["clock"]
        _, _, volume, terms, _, _ = material(clock)
        d, _, b, _, _, _, inverse_axis_sq, _ = terms
        physical_k = k*math.sqrt(inverse_axis_sq)
        u = unit/volume
        transfer = linear_map.reshape(2, 2)
        np.testing.assert_allclose(np.linalg.det(transfer), 1., atol=1e-6)

        def correction(theta):
            amplitude, momentum = transfer @ [math.cos(theta), math.sin(theta)]
            args = (amplitude, u*scale*momentum, d, b-d, physical_k, u)
            difference = np.array(kinetic_bessel_boundary(*args)[2:]) - kinetic_boundary(*args)[2:]
            return float(weights @ (difference/[1., scale]))

        basis_shift = fit_basis([correction(theta) for theta in CALIBRATION])
        corrections.append(basis_shift)
        phase = fitted["held_out_phase"]
        replay = next(row for row in direct_replays if row["clock"] == clock)
        assert replay["factor"] == factor and replay["theta"] == phase and replay["rtol"] == fitted["held_out_rtol"]
        direct_difference = replay["exit"] - fitted["held_out_direct"]
        predicted = float(values(basis_shift, phase))
        np.testing.assert_allclose(predicted, correction(phase), atol=1e-10, rtol=0.)
        np.testing.assert_allclose(predicted, direct_difference, atol=2e-5, rtol=0.)
        exact_basis = fitted["basis"] + basis_shift
        maps.append({
            "clock": clock,
            "exact_seed_basis": exact_basis.tolist(),
            "maximum_seed_replacement_shift": peak(basis_shift),
            "truncated_seed_roots": fitted["roots"],
            "exact_seed_roots": projective_roots(exact_basis),
            "held_out_phase": phase,
            "held_out_predicted_shift": predicted,
            "held_out_direct_shift": direct_difference,
        })
    old_gap = baseline["maximum_between_start_change"]
    return {"factor": factor, "maps": maps, "truncated_seed_between_start_gap": old_gap,
            "exact_seed_between_start_gap": peak(np.array(maps[1]["exact_seed_basis"]) - maps[0]["exact_seed_basis"])}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("direct_replays", type=Path)
    args = parser.parse_args()
    report = analyze(json.loads(args.baseline.read_text()),
                     [json.loads(line) for line in args.direct_replays.read_text().splitlines()])
    print(json.dumps(report, indent=2, allow_nan=False))
