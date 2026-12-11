"""Independently integrate the corrected seed in the original shifted equations."""
from concurrent.futures import ProcessPoolExecutor
import json

import numpy as np

from check_cubic_exterior_boundary import shifted_six_state
from cubic_incoming_cutoff import MATCH, exit_coefficient, integrate, reduced_rhs, wave_configuration


def scan(case):
    clock, factor = case
    theta = 1.88
    material, wave, end, k, unit = wave_configuration(theta, beginning=clock, factor=factor)
    A, P = wave(clock)
    _, _, V, terms, _, _ = material(clock)
    D, _, _, _, _, _, ai2, _ = terms
    u = unit / V
    seed = (k*k*ai2*A*A-(u*P)**2)/(4*D*u)
    rhs = shifted_six_state(material, k, unit)
    final = integrate(rhs,(clock,MATCH),np.array([A,P,0.,seed,0.,0.]),"DOP853").y[:, -1]
    _, _, V, terms, _, _ = material(MATCH)
    D, _, B, delta, _, _, ai2, _ = terms
    final[3] += V*((B-D)*delta+4*k*k*ai2)*final[2]/(unit*D)
    outgoing = integrate(reduced_rhs(material,k,unit),(MATCH,end),np.r_[wave(MATCH),final[2:]],"DOP853").y[:, -1]
    return {"clock":clock,"factor":factor,"theta":theta,"total":exit_coefficient(outgoing)}


if __name__=="__main__":
    with ProcessPoolExecutor(max_workers=4) as pool:
        for row in pool.map(scan, [(clock,factor) for clock in (-6.5,-8.) for factor in (.8,.82)]):
            print(json.dumps(row,allow_nan=False),flush=True)
