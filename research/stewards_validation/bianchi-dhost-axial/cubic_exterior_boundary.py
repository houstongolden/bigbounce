"""Separate the start data and forcing in a shared linear trajectory."""
from concurrent.futures import ProcessPoolExecutor
import json
import math

import numpy as np

from cubic_incoming_cutoff import CALIBRATION, MATCH, exit_coefficient, integrate, reduced_rhs, wave_configuration
from cubic_window_attribution import four_coordinate_operator
from second_harmonic_response import auxiliary_sources

CLOCKS = (-6.5,-8.)
FACTORS = (.8,.82)
PHASES = (*CALIBRATION,1.88)
NAMES = ("full_forcing","ramp_correction","scalar_amplitude","scalar_momentum",
         "tensor_amplitude","tensor_momentum")
WIDTH = .16


def scan(case):
    clock,factor,theta=case
    material,wave,end,k,unit=wave_configuration(theta,beginning=clock,factor=factor)
    linear=wave(clock)
    _,_,V,t,_,_=material(clock)
    D,C,B,delta,_,_,axis_inverse_sq,_=t
    k2=k*k*axis_inverse_sq
    u=unit/V
    A,P=linear
    v=u*P
    energy=v*v+k2*A*A
    seed=np.array([D*A*v/(8*C),(k2*A*A-v*v-delta*A*v)/(8*D*u),
                   energy*A/(64*C),-3*energy*v/(64*C*u)])
    momentum_multiplier = 2*(v*v-k2*A*A)/(v*v-k2*A*A+delta*A*v)
    initial=np.c_[np.zeros((4,2)),np.diag(seed)]

    def exterior(phi,state):
        A,P=state[:2]
        Z,Ptilde,a3,p3=state[2:].reshape(4,6)
        _,y,V,t,_,_=material(phi)
        D,C,B,delta,F,G,axis_inverse_sq,_=t
        assert F==G==1.
        k2=k*k*axis_inverse_sq
        u=unit/V
        v=u*P
        ell=B-D
        J=ell*delta+4*k2
        r=min(max((phi-clock)/WIDTH,0.),1.)
        correction= -(1-r)**3*(1+r*(3+6*r))
        w=np.array([1.,correction,0.,0.,0.,0.])
        hz,ha,hxi=np.array(auxiliary_sources(A,v,math.sqrt(k2),1.,1.))[:,None]*w
        lapse=(D*u*Ptilde+ha-ell*hxi)/C
        dZ=delta*Z+D*lapse+hxi
        shift=u*Ptilde+(J/D+delta)*Z-ell*lapse+hxi
        dP=(-(C/D**2)*(4*k2+delta**2)*Z-(delta+J/D)*hxi-hz)/u-delta*Ptilde
        da=v*(lapse-2*Z)/2+A*shift/4
        dp=(-9*k2*a3-3*(2*Z+lapse)*k2*A/2+3*v*shift/4)/u
        return np.r_[v,-k2*A/u,np.stack([dZ,dP,u*p3+da,dp]).ravel()]/y

    carried=integrate(exterior,(clock,MATCH),np.r_[linear,initial.ravel()],"DOP853").y[:,-1]
    _,_,V,t,_,_=material(MATCH)
    D,_,B,delta,_,_,axis_inverse_sq,_=t
    matched=carried[2:].reshape(4,6)
    matched[1] += V*((B-D)*delta+4*k*k*axis_inverse_sq)*matched[0]/(unit*D)
    np.testing.assert_allclose(carried[:2],wave(MATCH),rtol=1e-8,atol=1e-8)

    operator=four_coordinate_operator(material,wave,k,unit)
    def homogeneous(phi,data):
        return (operator(phi)[0]@data.reshape(4,6)).ravel()
    exit_states=integrate(homogeneous,(MATCH,end),matched.ravel(),"DOP853").y[:,-1]
    late=integrate(reduced_rhs(material,k,unit),(MATCH,end),
                   np.r_[wave(MATCH),np.zeros(4)],"DOP853").y[:,-1]
    fresh=exit_coefficient(late)
    projection=np.array([2*wave(end)[0],0.,9.,0.])
    values=dict(zip(NAMES,(projection@exit_states.reshape(4,6)).tolist(),strict=True))
    abrupt=fresh+values["full_forcing"]
    return {"clock":clock,"factor":factor,"theta":theta,"late":fresh,"components":values,
            "abrupt":abrupt,"ramp":abrupt+values["ramp_correction"],
            "prepared":abrupt+math.fsum(values[name] for name in NAMES[2:]),
            "scalar_momentum_multiplier":momentum_multiplier,
            "resonant":abrupt+momentum_multiplier*values["scalar_momentum"]}


if __name__=="__main__":
    with ProcessPoolExecutor(max_workers=4) as pool:
        args=[(clock,factor,theta) for theta in PHASES for clock in CLOCKS for factor in FACTORS]
        for row in pool.map(scan,args):
            print(json.dumps(row,allow_nan=False),flush=True)
