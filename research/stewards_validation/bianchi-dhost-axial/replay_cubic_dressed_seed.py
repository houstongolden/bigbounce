"""Two-start local pilot of the exact-kinetic scalar and truncated tensor dressing."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from functools import partial
import json
import math

import numpy as np
from scipy.integrate import solve_ivp

from check_cubic_exterior_boundary import shifted_six_state
from cubic_exact_kinetic_seed import kinetic_boundary
from cubic_incoming_cutoff import MATCH, exit_coefficient, integrate, reduced_rhs, wave_configuration


def probe(clock, factor, theta, rtol, *, shift_at_start=None, boundary=kinetic_boundary):
    material, wave, end, comoving_k, unit = wave_configuration(theta, beginning=clock, factor=factor)
    a, p = wave(clock)
    _, _, volume, terms, _, _ = material(clock)
    d, _, b, _, _, _, inverse_axis_sq, _ = terms
    k, u = comoving_k * math.sqrt(inverse_axis_sq), unit / volume
    seed = np.array(boundary(a, u*p, d, b-d, k, u))
    if shift_at_start is not None:
        seed += shift_at_start(material, wave, comoving_k, unit)
    state = np.r_[a, p, seed]
    exterior = shifted_six_state(material, comoving_k, unit)
    exterior_stops = (-8., -7.75, -7.5, -7., -6.5, -6., -5.5)
    stops = [clock, *[point for point in exterior_stops if clock < point < MATCH], MATCH]
    nfev = 0
    for left, right in zip(stops, stops[1:]):
        result = solve_ivp(exterior, (left, right), state, method="DOP853", rtol=rtol, atol=rtol/100, t_eval=[right])
        if not result.success:
            raise RuntimeError(result.message)
        state = result.y[:, -1]
        nfev += result.nfev
    linear = wave(MATCH)
    np.testing.assert_allclose(state[:2], linear, rtol=1e-6, atol=1e-6)
    _, _, volume, terms, _, _ = material(MATCH)
    d, _, b, delta, _, _, inverse_axis_sq, _ = terms
    state[3] += volume*((b-d)*delta + 4*comoving_k**2*inverse_axis_sq)*state[2]/(unit*d)
    late = integrate(reduced_rhs(material, comoving_k, unit), (MATCH, end), np.r_[linear, state[2:]], "DOP853")
    return {"clock": clock, "factor": factor, "theta": theta, "rtol": rtol, "exterior_nfev": nfev,
            "initial_higher": seed.tolist(), "matched_higher": state[2:].tolist(), "exit": exit_coefficient(late.y[:, -1])}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--factor", type=float, choices=(0.8, 0.82), default=0.8)
    parser.add_argument("--theta", type=float, default=1.88)
    parser.add_argument("--rtol", type=float, default=3e-9)
    parser.add_argument("--clock", action="append", type=float, help="An exterior start clock, repeatable")
    parser.add_argument("--bessel-tensor", action="store_true", help="Use the exact kinetic Bessel tensor seed.")
    args = parser.parse_args()
    clocks = args.clock or (-6.5, -8.)
    if any(not math.isfinite(clock) or clock >= MATCH for clock in clocks):
        parser.error(f"start clocks must be finite and earlier than the match at {MATCH:g}")
    boundary = kinetic_boundary
    if args.bessel_tensor:
        from cubic_exact_kinetic_tensor import kinetic_bessel_boundary
        boundary = kinetic_bessel_boundary
    run = partial(probe, factor=args.factor, theta=args.theta, rtol=args.rtol, boundary=boundary)
    with ProcessPoolExecutor(max_workers=min(2, len(clocks))) as pool:
        for result in pool.map(run, clocks):
            print(json.dumps(result, allow_nan=False), flush=True)
