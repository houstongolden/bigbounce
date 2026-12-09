"""Regular scalar response at twice the axial standing-wave wavenumber."""
import json
import math

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

from axial_cubic import local_terms
from axial_dhost import COEFFICIENTS, density, integrate, matter
from regular_axial import RATIOS, background


def auxiliary_sources(A, v, K, F, G):
    """Derivatives of the spatially averaged mixed Hamiltonian at fixed modes."""
    gradient = (K*A)**2
    return -(v*v+F*gradient)/2, (v*v-G*gradient)/4, -v*A/4


def regular_scalar(zeta, u, parameters, source):
    """Field-clock-independent canonical forcing, before dividing by phidot."""
    D,C,B,delta,F,G,q = parameters
    hz,ha,hxi = source
    J=(B-D)*delta+G*q
    lapse_linear = (D*u-J*zeta)/C
    lapse_driven = (ha-(B-D)*hxi)/C
    lapse = lapse_linear+lapse_driven
    rate = delta*zeta+D*lapse+hxi
    shift_div = u+rate-B*lapse
    momentum_rate = F*q*zeta+G*q*lapse-delta*shift_div-hz
    contact = (hxi*hxi+C*lapse_driven*lapse_driven)/2
    return rate,momentum_rate,lapse,shift_div,contact


def direct_average(A,v,K,F,G):
    """Extract force by integrating each independent metric source over a period."""
    z = np.arange(48) * (2*np.pi/48)
    c, s = np.cos(2*z), np.sin(2*z)
    velocity = v*np.cos(z)
    gradient = -K*A*np.sin(z)
    return (float(np.mean(-2*c*velocity**2+2*F*c*gradient**2)),
            float(np.mean(c*velocity**2+G*c*gradient**2)),
            float(np.mean(s*velocity*gradient/K)))


def independent_scalar(zeta,u,parameters,source):
    """Solve the original momentum, lapse and shift stationarity equations."""
    D,C,B,delta,F,G,q = parameters
    hz,ha,hxi=source
    sigma=C-2*B*D+D*D
    mat=np.array([[-1.,B,1.],[-B,-sigma,D],[1.,-D,0.]])
    rate,lapse,shift=np.linalg.solve(mat,[u,G*q*zeta-ha,delta*zeta+hxi])
    momentum_rate=F*q*zeta+G*q*lapse-delta*shift-hz
    hessian=-np.array([[B*B+sigma,B-D],[B-D,1.]])
    forcing=np.array([ha,hxi])
    displacement=np.linalg.solve(hessian,-forcing)
    contact=float(displacement@hessian@displacement/2+forcing@displacement)
    return rate,momentum_rate,lapse,shift,contact


def solve(sol,axis,phi_in,phi_out,ratio,method,tolerance):
    H0=abs(sol(phi_in)[0])
    volume0=math.exp(3*sol(phi_in)[4])
    momentum_unit=volume0*H0
    k=ratio*H0*math.exp(axis(phi_in))

    def terms(phi,state):
        D,C,B,delta,F,G,ai2,volume=local_terms(sol,axis,phi,COEFFICIENTS["x3"])
        K=k*math.sqrt(ai2)
        y=sol(phi)[1]
        A,p,zeta,scalar_p=state
        v=p*momentum_unit/volume
        u=scalar_p*momentum_unit/volume
        return (A,v,K,zeta,u,volume,y,(D,C,B,delta,F,G,4*K*K))

    def rhs(phi,state):
        A,v,K,zeta,u,volume,y,parameters=terms(phi,state)
        _,_,_,_,F,G,_=parameters
        rate,dp,_,_,_=regular_scalar(zeta,u,parameters,auxiliary_sources(A,v,K,F,G))
        return (v/y,-volume*F*K*K*A/(momentum_unit*y),rate/y,dp*volume/(momentum_unit*y))

    result=solve_ivp(rhs,(phi_in,phi_out),(1.,0.,0.,0.),method=method,rtol=tolerance,
                     atol=(1e-15,1e-18,1e-23,1e-19),dense_output=True)
    assert result.success
    pole=brentq(lambda phi:local_terms(sol,axis,phi,COEFFICIENTS["x3"])[0],
                phi_in,phi_out,xtol=5e-16)
    edges=np.geomspace(1e-9,3e-3,95)
    grid=np.unique(np.r_[np.linspace(phi_in,phi_out,301),phi_in+edges,phi_out-edges,pole])
    values=[]
    for phi,state in zip(grid,result.sol(grid).T,strict=True):
        A,v,K,zeta,u,volume,_,parameters=terms(phi,state)
        D,C,B,delta,F,G,q=parameters
        assert C>0
        rate,dp,lapse,shift,contact=regular_scalar(zeta,u,parameters,auxiliary_sources(A,v,K,F,G))
        average_linear=(((v*v+G*(K*A)**2)/2)**2)/(4*C)
        values.append([float(phi),float(zeta),float(state[3]),float(lapse),float(shift),
                       float(contact),float(average_linear)])
    audit=[]
    for phi in (phi_in,pole-1e-6,pole,pole+1e-6,phi_out):
        state=result.sol(phi)
        A,v,K,zeta,u,volume,_,parameters=terms(phi,state)
        F,G=parameters[4:6]
        sources=auxiliary_sources(A,v,K,F,G)
        other_sources=direct_average(A,v,K,F,G)
        independent=independent_scalar(zeta,u,parameters,other_sources)
        calculated=regular_scalar(zeta,u,parameters,sources)
        # Compare absolute errors in units appropriate to the time and density powers.
        diff=abs(np.array(independent)-calculated)/np.array([H0,H0**2,1.,H0,H0**4])
        audit.append(diff)
    return {"ratio":ratio,"phi_crossing":pole,"at_crossing":values[int(np.argwhere(grid==pole)[0,0])],
            "exit":values[-1],"max_scaled_independent_errors":np.max(audit,axis=0).tolist(),
            "track":values}


def main():
    phi_in=brentq(lambda p:matter(p)[0]-1,-.12,0)
    phi_out=brentq(lambda p:matter(p)[0]-1,0,.16)
    def fraction(initial_shear):
        h,y,s,_,_=integrate(initial_shear)(phi_in)
        return 3*s*s/density(phi_in,h,y)
    shear=brentq(lambda s:fraction(s)-.01,0,1e-5,xtol=5e-17)
    sol,axis=background(shear,5e-13)
    cases=[]
    for ratio in RATIOS:
        case=solve(sol,axis,phi_in,phi_out,ratio,"DOP853",2e-12)
        check=solve(sol,axis,phi_in,phi_out,ratio,"Radau",7e-13)
        change=np.max(abs(np.array(case["track"])-check["track"]),axis=0)
        assert max(case["max_scaled_independent_errors"])<5e-5 and max(change)<1e-11
        case["solver_max_absolute_delta"]=change.tolist()
        cases.append(case)
    print(json.dumps({"incoming_shear_fraction":fraction(shear),
                      "columns":["phi","scalar_curvature","scalar_momentum_over_unit","lapse",
                                 "shift_divergence","second_harmonic_aux_contact_per_volume",
                                 "homogeneous_aux_contact_per_volume"],
                      "cases":cases},indent=2,allow_nan=False))


if __name__=="__main__":
    main()
