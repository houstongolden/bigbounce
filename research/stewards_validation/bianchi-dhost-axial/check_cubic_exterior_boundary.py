"""Independently integrate the corrected seed in the original shifted equations."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from functools import partial
import json
import math

import numpy as np
from scipy.integrate import solve_ivp

from cubic_incoming_cutoff import MATCH, exit_coefficient, integrate, reduced_rhs, wave_configuration

from second_harmonic_response import auxiliary_sources
from tensor_feedback import tensor_sources


def shifted_six_state(material, k, unit):
    def rhs(phi, state):
        A,P,Z,shifted_P,a3,p3 = state
        _, y,V,terms,_,_ = material(phi)
        D,C,B,delta,F,G,ai2,_ = terms
        K = k*math.sqrt(ai2)
        q = 4*K*K
        J = (B-D)*delta+q
        u = unit/V
        v = u*P
        hz,ha,hxi = auxiliary_sources(A,v,K,F,G)
        driven_lapse = (ha-(B-D)*hxi)/C
        lapse = D*u*shifted_P/C+driven_lapse
        dZ = delta*Z+D*lapse+hxi
        physical_scalar_momentum = u*shifted_P+J*Z/D
        shift = physical_scalar_momentum+dZ-B*lapse
        dtildeP = (-(C/D**2)*(q+delta**2)*Z-(delta+J/D)*hxi-hz)/u-delta*shifted_P
        da,dp = tensor_sources(A,v,K,F,G,(0.,0.,0.),(Z,lapse,shift))[-1]
        return np.array([v,-K*K*A/u,dZ,dtildeP,u*p3+da,(-9*K*K*a3+dp)/u])/y
    return rhs


def scan(case, *, rtol, checkpoints):
    clock, factor = case
    theta = 1.88
    material, wave, end, k, unit = wave_configuration(theta, beginning=clock, factor=factor)
    A, P = wave(clock)
    _, _, V, terms, _, _ = material(clock)
    D, _, _, _, _, _, ai2, _ = terms
    u = unit / V
    seed = (k*k*ai2*A*A-(u*P)**2)/(4*D*u)
    rhs = shifted_six_state(material, k, unit)
    final = np.array([A, P, 0., seed, 0., 0.])
    stops = [clock, *checkpoints, MATCH]
    calls = 0
    for left, right in zip(stops[:-1], stops[1:], strict=True):
        exterior = solve_ivp(rhs, (left, right), final, method="DOP853",
                             rtol=rtol, atol=rtol/100, t_eval=[right])
        if not exterior.success:
            raise RuntimeError(exterior.message)
        final = exterior.y[:, -1]
        calls += exterior.nfev
    wave_error = float(np.linalg.norm(final[:2] - wave(MATCH)))
    _, _, V, terms, _, _ = material(MATCH)
    D, _, B, delta, _, _, ai2, _ = terms
    final[3] += V*((B-D)*delta+4*k*k*ai2)*final[2]/(unit*D)
    outgoing = integrate(reduced_rhs(material,k,unit),(MATCH,end),np.r_[wave(MATCH),final[2:]],"DOP853").y[:, -1]
    return {"clock": clock, "factor": factor, "theta": theta, "rtol": rtol,
            "total": exit_coefficient(outgoing), "wave_error": wave_error, "nfev": calls}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--clock", type=float, choices=(-6.5, -8.0), default=-8.0)
    parser.add_argument("--rtol", type=float, default=1e-9)
    args = parser.parse_args()
    # The archived earlier-start replay included a short round trip from -5 to MATCH.
    checkpoints = (-7.75, -7.5, -7.0, -6.0, -5.0) if args.clock == -8.0 else ()
    check = partial(scan, rtol=args.rtol, checkpoints=checkpoints)
    with ProcessPoolExecutor(max_workers=2) as pool:
        for row in pool.map(check, [(args.clock, factor) for factor in (.8, .82)]):
            print(json.dumps(row, allow_nan=False), flush=True)
