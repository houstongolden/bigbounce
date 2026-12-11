"""Replay the corrected seed using a regrouped full-forcing exterior form."""
from concurrent.futures import ProcessPoolExecutor
import json
import math

import numpy as np

from axial_dhost import matter
from cubic_incoming_cutoff import MATCH, exit_coefficient, integrate, reduced_rhs, wave_configuration
from second_harmonic_response import auxiliary_sources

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


def scan(case):
    clock,theta,factor = case
    material,wave,end,k,unit = wave_configuration(theta,beginning=clock,factor=factor)

    def exterior(phi,state):
        A,P,Zr,Pr,a3,p3 = state
        _,y,_,t,_,_ = material(phi)
        D,C,B,delta,_,_,_,_ = t
        ell = B-D
        K2,u,v,zc,pc,dzc,dpc,difference,energy = contact(phi,A,P,material,k,unit)
        w = 1.
        wdot = 0.
        Z = Zr+w*zc
        shifted_p = Pr+w*pc
        K = math.sqrt(K2)
        hz,ha,hxi = auxiliary_sources(A,v,K,1.,1.)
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

    pair = wave(clock)
    K2,u,v,zc,pc,_,_,difference,_ = contact(clock,*pair,material,k,unit)
    D = material(clock)[3][0]
    physical_scalar_p = -difference/(4*D*u)
    initial = np.r_[pair,-zc,physical_scalar_p-pc,0.,0.]
    final = integrate(exterior,(clock,MATCH),initial,"DOP853").y[:, -1]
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


if __name__=="__main__":
    with ProcessPoolExecutor(max_workers=3) as pool:
        out=list(pool.map(scan,[(start,1.88,factor) for start in (-6.5,-8.) for factor in (.8,.82)]))
    print(json.dumps(out,indent=2,allow_nan=False))
