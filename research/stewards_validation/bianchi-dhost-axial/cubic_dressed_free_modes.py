"""Measure fixed-phase response to four independently specifiable incoming coordinates."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from functools import partial
import json
import math
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp

from cubic_incoming_cutoff import MATCH, integrate, wave_configuration
from cubic_window_attribution import four_coordinate_operator

CLOCKS = (-6.5, -8., -8.25)
PHASE = 1.88
FACTOR = 0.8
NAMES = ("scalar_amplitude", "scalar_momentum", "tensor_amplitude", "tensor_momentum")


def propagate_columns(material, wave, k, unit, columns, start, finish, rtol):
    """Carry four homogeneous perturbations through the canonical exterior."""
    def exterior(phi, state):
        a, p = state[:2]
        z, p_shifted, a3, p3 = state[2:].reshape(4, 4)
        _, y, volume, terms, _, _ = material(phi)
        d, c, b, delta, f, g, ai2, _ = terms
        assert f == g == 1.
        k2 = k*k*ai2
        u = unit / volume
        v = u*p
        ell = b - d
        j = ell*delta + 4*k2
        lapse = d*u*p_shifted/c
        shift = u*p_shifted + (j/d + delta)*z - ell*lapse
        z_dot = delta*z + d*lapse
        shifted_dot = -(c/d**2)*(4*k2 + delta**2)*z/u - delta*p_shifted
        a3_dot = u*p3 + v*(lapse - 2*z)/2 + a*shift/4
        p3_dot = (-9*k2*a3 - 3*(2*z + lapse)*k2*a/2 + 3*v*shift/4)/u
        return np.r_[v, -k2*a/u, np.stack((z_dot, shifted_dot, a3_dot, p3_dot)).ravel()]/y

    state = np.r_[wave(start), columns.ravel()]
    checkpoints = (-8., -7.75, -7.5, -7., -6.5, -6., -5.5)
    bounds = sorted((start, finish))
    stops = [start, *sorted((stop for stop in checkpoints if bounds[0] < stop < bounds[1]),
                            reverse=finish < start), finish]
    for left, right in zip(stops, stops[1:]):
        result = solve_ivp(exterior, (left, right), state, method="DOP853", rtol=rtol, atol=rtol/100, t_eval=[right])
        if not result.success:
            raise RuntimeError(result.message)
        state = result.y[:, -1]
    np.testing.assert_allclose(state[:2], wave(finish), rtol=1e-6, atol=1e-6)
    return state[2:].reshape(4, 4)


def project_exit(material, wave, end, k, unit, shifted_columns):
    carried = shifted_columns.copy()
    _, _, volume, terms, _, _ = material(MATCH)
    d_match, _, b_match, delta_match, _, _, ai2_match, _ = terms
    carried[1] += volume*((b_match-d_match)*delta_match + 4*k*k*ai2_match)*carried[0]/(unit*d_match)
    operator = four_coordinate_operator(material, wave, k, unit)

    def late(phi, state):
        return (operator(phi)[0] @ state.reshape(4, 4)).ravel()

    final = integrate(late, (MATCH, end), carried.ravel(), "DOP853").y[:, -1].reshape(4,4)
    return np.array([2*wave(end)[0], 0., 9., 0.]) @ final


def response(clock, reference, rtol):
    material, wave, end, k, unit = wave_configuration(PHASE, beginning=clock, factor=FACTOR)
    a0, p0 = wave(clock)
    _, _, volume, terms, _, _ = material(clock)
    d, c, _, delta, _, _, ai2, _ = terms
    u = unit / volume
    physical_k = k * math.sqrt(ai2)
    v0 = u*p0
    energy = v0**2 + (physical_k*a0)**2
    wave_scale = math.sqrt(energy)/(2*physical_k)
    scalar_scale, tensor_scale = wave_scale**2, wave_scale**3
    b = d*d*u/c
    # State columns in (Z, shifted canonical momentum, a3, canonical p3).
    columns = np.array([[scalar_scale, 0., 0., 0.],
                        [-delta*scalar_scale/b, 2*physical_k*scalar_scale/b, 0., 0.],
                        [0., 0., tensor_scale, 0.],
                        [0., 0., 0., 3*physical_k*tensor_scale/u]])

    carried = propagate_columns(material, wave, k, unit, columns, clock, MATCH, rtol)
    sensitivity = project_exit(material, wave, end, k, unit, carried)
    total_norm = float(np.linalg.norm(sensitivity))
    archive_error = None
    if reference:
        d, c, _, delta, _, _, _, _ = material(clock)[3]
        old_seed = np.array([d*a0*v0/(8*c), ((physical_k*a0)**2-v0*v0-delta*a0*v0)/(8*d*u),
                             energy*a0/(64*c), -3*energy*v0/(64*c*u)])
        reconstructed = sensitivity @ np.linalg.solve(columns, np.diag(old_seed))
        expected = np.array([reference["components"][name] for name in NAMES])
        archive_error = float(np.max(np.abs(reconstructed-expected)))
        np.testing.assert_allclose(reconstructed, expected, rtol=2e-6, atol=.03)
    return {"clock": clock, "factor": FACTOR, "theta": PHASE, "rtol": rtol,
            "wave_scale": wave_scale, "sensitivity": sensitivity.tolist(),
            "scalar_norm": float(np.linalg.norm(sensitivity[:2])),
            "tensor_norm": float(np.linalg.norm(sensitivity[2:])), "combined_norm": total_norm,
            "archive_absolute_error": archive_error}


def run(clock, archive, rtol):
    reference = next((row for row in archive["rows"] if
                      (row["clock"], row["factor"], row["theta"]) == (clock, FACTOR, PHASE)), None)
    return response(clock, reference, rtol)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--clock", type=float, action="append", choices=CLOCKS)
    parser.add_argument("--rtol", type=float, default=3e-11)
    args = parser.parse_args()
    archive = json.loads(args.archive.read_text())
    clocks = args.clock or CLOCKS
    with ProcessPoolExecutor(max_workers=len(clocks)) as pool:
        for result in pool.map(partial(run, archive=archive, rtol=args.rtol), clocks):
            print(json.dumps(result, allow_nan=False), flush=True)
