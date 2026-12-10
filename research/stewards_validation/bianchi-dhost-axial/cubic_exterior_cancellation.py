"""Verify combined and split exterior third-harmonic forcing."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import json
import math

import numpy as np

from axial_dhost import matter
from cubic_exterior_switch import scan as ramp_scan
from cubic_incoming_cutoff import MATCH, exit_coefficient, integrate, reduced_rhs, wave_configuration
from cubic_window_attribution import four_coordinate_operator
from second_harmonic_response import auxiliary_sources

WIDTH = .16
PHASE = 1.88
FACTORS = (.78, .8, .82)
CLOCKS = (-6.5, -8.)

def split_probe(case):
    clock,theta,factor=case
    ramp_widths=(.16,.16)
    scalar_on=np.array([1.,0.])
    direct_tensor_on=1.-scalar_on
    material, wave, end, k, unit = wave_configuration(theta, beginning=clock,factor=factor)
    width = ramp_widths[0]

    def exterior(phi, state):
        A,P = state[:2]
        Z, shifted_p, a3, p3 = state[2:].reshape(len(ramp_widths),4).T
        _, y, volume, terms, _, _ = material(phi)
        D,C,B,delta,_,_,ai2,_ = terms
        K = k*math.sqrt(ai2)
        J = (B-D)*delta+4*K*K
        u = unit/volume
        v = u*P
        r = min(max((phi-clock)/width,0.),1.)
        envelope = r**3*(10+r*(-15+6*r))
        hz,ha,hxi = envelope*np.asarray(auxiliary_sources(A,v,K,1.,1.))
        lapse_response = (ha-(B-D)*hxi)/C
        lapse_from_scalar = D*u*shifted_p/C
        dz_from_scalar = delta*Z+D*lapse_from_scalar
        dZ = dz_from_scalar+scalar_on*(D*lapse_response+hxi)
        dshifted = (-(C/D**2)*(4*K*K+delta**2)*Z-scalar_on*((delta+J/D)*hxi+hz))/u-delta*shifted_p
        lapse = lapse_from_scalar+direct_tensor_on*lapse_response
        shift = (u*shifted_p+J*Z/D+dz_from_scalar-B*lapse_from_scalar
                 +direct_tensor_on*((D-B)*lapse_response+hxi))
        da = v*(lapse-2*Z)/2+shift*A/4
        dp = -3*(2*Z+lapse)*K*K*A/2+3*shift*v/4
        higher = np.stack((dZ,dshifted,u*p3+da,(-9*K*K*a3+dp)/u),axis=1)
        return np.r_[v,-K*K*A/u,higher.ravel()]/y

    carried = integrate(exterior,(clock,MATCH),np.r_[wave(clock),np.zeros(4*len(ramp_widths))],"DOP853").y[:, -1]
    _,_,volume,terms,_,_ = material(MATCH)
    D,_,B,delta,_,_,ai2,_ = terms
    J = (B-D)*delta+4*k*k*ai2
    states = carried[2:].reshape(len(ramp_widths),4)
    states[:,1] += volume*J*states[:,0]/(unit*D)
    np.testing.assert_allclose(carried[:2],wave(MATCH),rtol=1e-8,atol=1e-8)

    operator=four_coordinate_operator(material,wave,k,unit)
    def homogeneous(phi, stack):
        return (operator(phi)[0]@stack.reshape(4,2)).ravel()
    out = integrate(homogeneous,(MATCH,end),states.T.ravel(),"DOP853").y[:,-1]
    exit_wave=wave(end)
    projection=np.array([2*exit_wave[0],0.,9.,0.])
    values=projection@out.reshape(4,2)
    return {"factor":factor,"clock":clock,"phase":theta,"scalar_forcing":float(values[0]),
            "direct_tensor_forcing":float(values[1]),"sum":float(np.sum(values))}


def contact(phi, A, P, material, k, unit):
    H,y,V,t,point,_ = material(phi)
    D,C,B,delta,F,G,ai2,_ = t
    assert F == G == 1. and D != 0.
    ell = B-D
    K2 = k*k*ai2
    u = unit/V
    v = u*P
    av = A*v
    difference = v*v-K2*A*A
    energy = v*v+K2*A*A
    vdot = -K2*A-3*H*v
    avdot = v*v+A*vdot
    delta_dot = -3*H*delta
    Ddot = -C+delta*D
    _,_,potential,gradient = matter(phi)
    Cdot = -6*H*C-y*point[5]*gradient/potential
    zc = D*av/(8*C)
    numerator = -difference-delta*av
    pc = numerator/(8*D*u)
    zc_dot = ((Ddot-D*Cdot/C)*av+D*avdot)/(8*C)
    numerator_dot = -2*ell*K2*A*A+2*K2*av-2*v*vdot-delta_dot*av-delta*avdot
    pc_dot = (numerator_dot+(3*H-Ddot/D)*numerator)/(8*D*u)
    return (K2,u,v,zc,pc,zc_dot,pc_dot,difference,energy)


def compensated_probe(case):
    clock,theta,factor = case
    material,wave,end,k,unit = wave_configuration(theta,beginning=clock,factor=factor)

    def exterior(phi,state):
        A,P,Zr,Pr,a3,p3 = state
        _,y,_,t,_,_ = material(phi)
        D,C,B,delta,_,_,_,_ = t
        ell = B-D
        K2,u,v,zc,pc,dzc,dpc,difference,energy = contact(phi,A,P,material,k,unit)
        r = min(max((phi-clock)/WIDTH,0.),1.)
        w = r**3*(10+r*(-15+6*r))
        wdot = 30*r*r*(1-r)**2*y/WIDTH
        Z = Zr+w*zc
        shifted_p = Pr+w*pc
        K = math.sqrt(K2)
        hz,_,hxi = auxiliary_sources(A,v,K,1.,1.)
        J = ell*delta+4*K2
        lapse_low = D*u*Pr/C+w*(D+ell)*A*v/(8*C)
        lapse = lapse_low+w*difference/(8*C)
        dZ = delta*Z+D*lapse+w*hxi
        dshifted = (-(C/D**2)*(4*K2+delta**2)*Z-w*((delta+J/D)*hxi+hz))/u-delta*shifted_p
        shift_low = (u*Pr+(J/D+delta)*Zr-ell*lapse_low
                     +w*(u*pc+(ell*delta/D+delta)*zc-ell*difference/(8*C)+hxi))
        # Combine leading lapse and shift terms algebraically before evaluation.
        da = w*v*energy/(16*C)+v*(lapse_low-2*Z)/2+A*shift_low/4
        dp = w*3*K2*A*energy/(16*C)-3*K2*A*(2*Z+lapse_low)/2+3*v*shift_low/4
        return np.array([v,-K2*A/u,dZ-w*dzc-wdot*zc,dshifted-w*dpc-wdot*pc,
                         u*p3+da,(-9*K2*a3+dp)/u])/y

    final = integrate(exterior,(clock,MATCH),np.r_[wave(clock),np.zeros(4)],"DOP853").y[:, -1]
    np.testing.assert_allclose(final[:2],wave(MATCH),rtol=1e-8,atol=1e-8)
    _,_,volume,t,_,_ = material(MATCH)
    D,_,B,delta,_,_,_,_ = t
    K2,_,_,zc,pc,*_ = contact(MATCH,*final[:2],material,k,unit)
    final[2:4] += [zc,pc]
    final[3] += volume*((B-D)*delta+4*K2)*final[2]/(unit*D)
    rhs = reduced_rhs(material,k,unit)
    outgoing = integrate(rhs,(MATCH,end),np.r_[wave(MATCH),final[2:]],"DOP853").y[:, -1]
    return {"factor":factor,"clock":clock,"theta":theta,"total":exit_coefficient(outgoing),
            "matched_higher":final[2:].tolist()}


def joint_probe(case):
    clock, theta, factor = case
    values = ramp_scan((clock,theta,(0.,WIDTH)),factor=factor)["values"]
    material,wave,end,k,unit = wave_configuration(theta,beginning=MATCH,factor=factor)
    rhs = reduced_rhs(material,k,unit)
    fresh = integrate(rhs,(MATCH,end),np.r_[wave(MATCH),np.zeros(4)],"DOP853").y[:, -1]
    return {"factor":factor,"clock":clock,"theta":theta,"total":values[-1],"fresh":exit_coefficient(fresh)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("split", "joint", "compensated"))
    args = parser.parse_args()
    modes = {"split":split_probe,"joint":joint_probe,"compensated":compensated_probe}
    cases = [(-8.,PHASE,factor) for factor in (.8,.82)] if args.mode == "compensated" else [
        (clock,PHASE,factor) for clock in CLOCKS for factor in FACTORS]
    with ProcessPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(modes[args.mode],cases))
    print(json.dumps(results,indent=2,allow_nan=False))
