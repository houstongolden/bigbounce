"""Follow the same phase-correlated free modes from different incoming slices."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from functools import partial
import json
import math
from pathlib import Path

import numpy as np
from scipy.optimize import minimize_scalar

from cubic_dressed_free_modes import project_exit, propagate_columns
from cubic_exact_kinetic_seed import linear_rate
from cubic_incoming_cutoff import CALIBRATION, MATCH, fit_basis, projective_roots, wave_configuration
from summarize_cubic_exterior_boundary import peak, values

ANCHOR = -6.5
EARLY_STARTS = (-8., -8.25)
NAMES = ("scalar_real", "scalar_imaginary", "tensor_real", "tensor_imaginary")


def reference_columns(material, wave, k, unit):
    a, p = wave(ANCHOR)
    _, _, volume, terms, _, _ = material(ANCHOR)
    d, c, _, delta, _, _, ai2, _ = terms
    k_here = k * math.sqrt(ai2)
    u = unit / volume
    rate = linear_rate(d, k_here)
    z = (a + 1j*(rate.real*a - u*p)/rate.imag)/2
    z2, z3 = z**2, z**3
    curvature = np.array([z2.real, z2.imag, 0., 0.])
    curvature_velocity = 2*k_here*np.array([-z2.imag, z2.real, 0., 0.])
    scalar_momentum = (curvature_velocity - delta*curvature)*c/(d*d*u)
    tensor = np.array([0., 0., z3.real, z3.imag])
    tensor_momentum = 3*k_here/u*np.array([0., 0., -z3.imag, z3.real])
    return np.stack((curvature, scalar_momentum, tensor, tensor_momentum))


def probe(theta, *, factor, check_round_trip):
    early = min(EARLY_STARTS) if check_round_trip else ANCHOR
    material, wave, end, k, unit = wave_configuration(theta, beginning=early, factor=factor)
    columns = reference_columns(material, wave, k, unit)
    rtol = 3e-11
    carried = propagate_columns(material, wave, k, unit, columns, ANCHOR, MATCH, rtol)
    reference = project_exit(material, wave, end, k, unit, carried)
    trips = []
    if check_round_trip:
        for start in EARLY_STARTS:
            incoming = propagate_columns(material, wave, k, unit, columns, ANCHOR, start, rtol)
            returned = propagate_columns(material, wave, k, unit, incoming, start, MATCH, rtol)
            exit_values = project_exit(material, wave, end, k, unit, returned)
            np.testing.assert_allclose(exit_values, reference, rtol=2e-6, atol=2e-5)
            trips.append({"start": start, "exit_response": exit_values.tolist(),
                          "max_abs_difference": float(np.max(np.abs(exit_values-reference)))})
    return {"phase": theta, "exit_response": reference.tolist(), "round_trips": trips}


def rows(theta):
    x, y = math.cos(theta), math.sin(theta)
    return np.array([[x**3, x*x*y, x*y*y, y**3],
                     [-3*x*x*y, x**3-2*x*y*y, 2*x*x*y-y**3, 3*x*y*y]])


def repeat_root_estimate(basis, responses):
    """Find the smallest amplitude in the chosen mode basis for a double-zero candidate."""
    def perturbation(theta):
        phase = rows(theta)
        matrix = phase @ responses.T
        delta, _, rank, _ = np.linalg.lstsq(matrix, -phase @ basis, rcond=None)
        assert rank == 2
        return delta

    def norm(theta):
        return np.linalg.norm(perturbation(theta))

    phases = np.linspace(0, math.pi, 8192, endpoint=False)
    distances = np.array([norm(theta) for theta in phases])
    candidates = np.flatnonzero((distances < np.roll(distances, 1)) & (distances <= np.roll(distances, -1)))
    step = phases[1]
    results = [minimize_scalar(norm, bounds=(phases[i]-step, phases[i]+step), method="bounded",
                               options={"xatol": 1e-12}) for i in candidates]
    assert results and all(result.success for result in results)
    best = min(results, key=lambda result: result.fun)
    phase = best.x % math.pi
    delta = perturbation(phase)
    change = delta @ responses
    np.testing.assert_allclose(rows(phase) @ (basis+change), 0., atol=1e-10*peak(basis))
    counts = [len(projective_roots(basis + fraction*change)) for fraction in (.99, 1.01)]
    assert sorted(counts) == [1, 3]
    return {"norm": float(best.fun), "phase": float(phase), "mode_amplitudes": delta.tolist(),
            "roots_at_99_and_101_percent": counts, "phase_grid_points": len(phases)}


def analyze(rows, reference):
    held_out_phase = reference["maps"][0]["held_out_phase"]
    assert tuple(row["phase"] for row in rows) == (*CALIBRATION, held_out_phase)
    response_curves = np.array([fit_basis([sample["exit_response"][i] for sample in rows[:-1]])
                                for i in range(len(NAMES))])
    predictions = np.array([values(basis, held_out_phase) for basis in response_curves])
    expected = np.array(rows[-1]["exit_response"])
    np.testing.assert_allclose(predictions, expected, rtol=2e-6, atol=2e-5)
    for row in reference["maps"]:
        row["root_change_estimate"] = repeat_root_estimate(np.array(row["basis"]), response_curves)
    return {"factor": reference["factor"], "reference_clock": ANCHOR, "modes": list(NAMES), "transport": rows,
            "response_basis": response_curves.tolist(), "held_out_fit_abs_errors": np.abs(predictions-expected).tolist(),
            "root_change_estimates": [{"start": row["clock"], **row["root_change_estimate"]} for row in reference["maps"]]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase_map", type=Path)
    args = parser.parse_args()
    baseline = json.loads(args.phase_map.read_text())
    factor = baseline["factor"]
    held_out_phase = baseline["maps"][0]["held_out_phase"]
    assert baseline["maps"][0]["clock"] == ANCHOR
    assert all(row["held_out_phase"] == held_out_phase for row in baseline["maps"])
    with ProcessPoolExecutor(max_workers=3) as pool:
        calibration = list(pool.map(partial(probe, factor=factor, check_round_trip=False), CALIBRATION))
        held_out = probe(held_out_phase, factor=factor, check_round_trip=True)
    print(json.dumps(analyze([*calibration, held_out], baseline), indent=2, allow_nan=False))
