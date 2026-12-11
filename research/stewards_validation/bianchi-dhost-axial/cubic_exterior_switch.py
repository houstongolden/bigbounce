"""Compare smooth and abrupt forcing starts on a common linear trajectory."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import json
import math

import numpy as np
from scipy.integrate import quad, solve_ivp
from scipy.optimize import brentq

from cubic_incoming_cutoff import CALIBRATION, FACTOR, MATCH, exit_coefficient, fit_basis, integrate, projective_roots, reduced_rhs, wave_configuration
from second_harmonic_response import auxiliary_sources

CLOCKS = (-7.5, -8.)
WIDTHS = (0., .05, .16)


def switch_integrate(rhs, span, initial, method):
    if method == "DOP853":
        return integrate(rhs,span,initial,method)
    result = solve_ivp(rhs,span,initial,method="RK45",rtol=2e-10,atol=2e-12)
    if not result.success:
        raise RuntimeError(result.message)
    return result


def scan(case, method="DOP853", *, factor=FACTOR):
    clock, theta, ramp_widths = case
    material, wave, end, k, unit = wave_configuration(theta, beginning=clock, factor=factor)
    widths = np.array(ramp_widths[1:])

    def exterior(phi, state):
        A,P = state[:2]
        Z, shifted_p, a3, p3 = state[2:].reshape(len(ramp_widths),4).T
        _, y, volume, terms, _, _ = material(phi)
        D,C,B,delta,_,_,ai2,_ = terms
        K = k*math.sqrt(ai2)
        J = (B-D)*delta+4*K*K
        u = unit/volume
        v = u*P
        r = np.clip((phi-clock)/widths,0.,1.)
        envelope = np.r_[1.,r**3*(10+r*(-15+6*r))]
        hz,ha,hxi = np.asarray(auxiliary_sources(A,v,K,1.,1.))[:,None]*envelope
        lapse = D*u*shifted_p/C+(ha-(B-D)*hxi)/C
        dZ = delta*Z+D*lapse+hxi
        shift = u*shifted_p+J*Z/D+dZ-B*lapse
        dshifted = (-(C/D**2)*(4*K*K+delta**2)*Z-(delta+J/D)*hxi-hz)/u-delta*shifted_p
        da = v*(lapse-2*Z)/2+shift*A/4
        dp = -3*(2*Z+lapse)*K*K*A/2+3*shift*v/4
        higher = np.stack((dZ,dshifted,u*p3+da,(-9*K*K*a3+dp)/u),axis=1)
        return np.r_[v,-K*K*A/u,higher.ravel()]/y

    carried = switch_integrate(exterior,(clock,MATCH),np.r_[wave(clock),np.zeros(4*len(ramp_widths))],method).y[:, -1]
    _,_,volume,terms,_,_ = material(MATCH)
    D,_,B,delta,_,_,ai2,_ = terms
    J = (B-D)*delta+4*k*k*ai2
    states = carried[2:].reshape(len(ramp_widths),4)
    states[:,1] += volume*J*states[:,0]/(unit*D)
    np.testing.assert_allclose(carried[:2],wave(MATCH),rtol=1e-8,atol=1e-8)

    rhs = reduced_rhs(material,k,unit)
    values = []
    for state in states:
        final=switch_integrate(rhs,(MATCH,end),np.r_[wave(MATCH),state],method).y[:, -1]
        values.append(exit_coefficient(final))
    cycles = [quad(lambda phi: k*material(phi)[3][6]**.5/material(phi)[1],clock,clock+width)[0]/(2*math.pi)
              for width in ramp_widths]
    return {"clock":clock,"theta":theta,"values":values,"ramp_cycles":cycles}


def equal_cycle_widths():
    material, _, _, k, _ = wave_configuration(0.,beginning=MATCH)
    def frequency(phi):
        _, velocity, _, terms, _, _ = material(phi)
        return k*math.sqrt(terms[6])/velocity

    shallow, deep = CLOCKS
    widths = [0.]
    for width in WIDTHS[1:]:
        phase = quad(frequency,shallow,shallow+width)[0]
        widths.append(brentq(lambda candidate: quad(frequency,deep,deep+candidate)[0]-phase,0.,width))
    return tuple(widths)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--match-cycles", action="store_true", help="Match the two ramp phase lengths")
    mode.add_argument("--amplitude-ladder", action="store_true", help="Add the −6.5 and −7 exterior starts")
    mode.add_argument("--rk45-probe", action="store_true", help="Recheck the earliest start at phase π/4")
    args = parser.parse_args()
    if args.rk45_probe:
        print(json.dumps(scan((-8.,math.pi/4,WIDTHS),method="RK45"),indent=2,allow_nan=False))
        raise SystemExit
    if args.match_cycles:
        lanes = [(CLOCKS[-1],equal_cycle_widths())]
    elif args.amplitude_ladder:
        lanes = [(clock,(0.,WIDTHS[-1])) for clock in (-6.5,-7.)]
    else:
        lanes = [(clock,WIDTHS) for clock in CLOCKS]
    with ProcessPoolExecutor(max_workers=4) as pool:
        raw = list(pool.map(scan,[(clock,theta,widths) for clock,widths in lanes for theta in CALIBRATION]))
    maps = []
    for clock,widths in lanes:
        values = [row["values"] for row in raw if row["clock"]==clock]
        for width,column in zip(widths,np.asarray(values).T,strict=True):
            basis=fit_basis(column)
            maps.append({"clock":clock,"ramp_width":width,"basis":basis.tolist(),"roots":projective_roots(basis)})
    print(json.dumps({"phase_samples":raw,"maps":maps},indent=2,allow_nan=False))
