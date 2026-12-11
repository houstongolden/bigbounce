"""Linear retarded homogeneous response to a standing tensor wave at order A²."""
from decimal import Decimal, localcontext
import json
import math

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

from axial_dhost import BETA, COEFFICIENTS, density, integrate
from regular_axial import RATIOS, background
from homogeneous_tensor_contact import coefficients, covector_pair, shape_impulse
from axial_dhost import matter


def scalar_terms(point, beta=BETA):
    p,l,b,x,g,V,F,G,C = point
    r = (-2*(p+l)+2*b/3,-2*p+b/3)
    W = (p-b/2,l-b/2)
    pressure = (1-g)*x+beta*x*x-V
    # This is h0 - r · h0,r at the background point, equivalently -L0/V.
    m = p*p+2*p*l-b*(2*p+l)/3-pressure
    return r,W,m


def force(point,H,state,T,Q, *, beta=BETA):
    w,e,a,d = state
    *_,F,G,C = point
    r,W,m = scalar_terms(point, beta)
    j1,j2 = 2*a-r[0]*w,a+d-r[1]*w
    source = T+G*Q
    alpha = (W[0]*j1+W[1]*j2+source)/(2*C)
    l1,l2 = -j2/2+W[0]*alpha,(j2-j1)/2+W[1]*alpha
    return (2*l1+l2,l2,-3*H*a-m*w+r[0]*l1+r[1]*l2+T-F*Q,
            -3*H*d+2*F*Q), alpha


def exact_direction_check(point,H,direction,kinetic,gradient, *, beta=BETA, curvature=COEFFICIENTS["x3"]):
    """Differentiate the exact homogeneous constrained Hamilton equations."""
    with localcontext() as ctx:
        ctx.prec=85
        p,l,b,x,g,V,F,G,C = [Decimal(str(v)) for v in point]
        H = Decimal(str(H))
        M = Decimal
        B = (2*b/3,b/3)
        r0 = (-2*(p+l)+B[0],-2*p+B[1])
        f2,f3 = [M(str(v)) for v in curvature]
        beta = M(str(beta))
        x2,x3 = f2*x*x,f3*x**3
        bb = covector_pair(B,B)
        a1,a2 = (1-g)*x,beta*x*x

        def scalar(N,r):
            rr,rb = covector_pair(r,r),covector_pair(r,B)
            h = N*rr/2-rb/N**2+bb/(2*N**5)-a1/N-a2/N**3+N*V
            dn = rr/2+2*rb/N**3-5*bb/(2*N**6)+a1/N**2+3*a2/N**4+V
            nn = -6*rb/N**4+15*bb/N**7-2*a1/N**3-12*a2/N**5
            dr = (N*(-r[1]+B[1]/N**3)/2,
                  N*(r[1]-r[0]-(B[1]-B[0])/N**3)/2)
            return h,dn,nn,dr

        origin = scalar(M(1),r0)
        h_bg, residue = origin[:2]
        bg_w = r0[0]*p+r0[1]*l-h_bg
        step=M("1e-11")

        def velocity(scale):
            w,e,a,d = [scale*M(str(value)) for value in direction]
            T,Q = scale*M(str(kinetic)),scale*M(str(gradient))
            volume, gradient_scale = w.exp(),(w-2*e).exp()
            r = ((r0[0]+2*a)/volume,(r0[1]+a+d)/volume)
            n=M(1)
            for _ in range(14):
                _,dn,nn,_ = scalar(n,r)
                F_prime = 1-3*x2/n**4-5*x3/n**6
                F_second = 12*x2/n**5+30*x3/n**7
                step_n = (volume*(dn-residue)+T/volume+F_prime*Q*gradient_scale)/(
                    volume*nn+F_second*Q*gradient_scale)
                n -= step_n
                if abs(step_n)<M("1e-75"):
                    break
            else:
                raise RuntimeError("Exact lapse solve did not converge")
            h,_,_,(v1,v2) = scalar(n,r)
            h -= residue*(n-1)
            wave_gradient=(n+x2/n**3+x3/n**5)*Q*gradient_scale
            return (2*(v1-p)+v2-l,v2-l,
                    volume*(r[0]*v1+r[1]*v2-h)+n*T/volume-wave_gradient-bg_w-3*H*a,
                    2*wave_gradient-3*H*d,n-1)

        plus,minus=velocity(step),velocity(-step)
        return np.array([float((hi-lo)/(2*step)) for hi,lo in zip(plus,minus,strict=True)])


def integrate_case(sol,axis,left,right,ratio,method,rtol):
    H0 = abs(sol(left)[0])
    entry_volume = math.exp(3*sol(left)[4])
    k = ratio*H0*math.exp(axis(left))

    # A, P_A/(V_in H_in), w, e, δP_w/(V H_in), δP_e/(V H_in), δτ.
    def quantities(phi,state):
        H,clock,_,_,mean = sol(phi)
        volume = math.exp(3*mean)
        point = coefficients(sol,phi)
        K=k*math.exp(-axis(phi))
        A,P,w,e,a,d,_=state
        rate=P*entry_volume*H0/volume
        T,Q=rate**2/2,(K*A)**2/2
        force_result,lapse=force(point,H,(w,e,H0*a,H0*d),T,Q)
        return volume,clock,T,Q,rate,point[-3],K,force_result,lapse

    def rhs(phi,state):
        volume,clock,_,_,rate,F,K,(dw,de,da,dd),lapse = quantities(phi,state)
        return (rate/clock,-volume*F*K*K*state[0]/(entry_volume*H0*clock),
                dw/clock,de/clock,da/(H0*clock),dd/(H0*clock),lapse/clock)

    # No incoming homogeneous coordinate or canonical-momentum perturbations.
    result = solve_ivp(rhs,(left,right),(1.,0.,0.,0.,0.,0.,0.),method=method,rtol=rtol,
                       atol=(1e-15,1e-18,1e-22,1e-22,1e-19,1e-19,1e-19),dense_output=True)
    assert result.success
    edge = np.geomspace(1e-9, 3e-3, 100)
    grid = np.unique(np.r_[np.linspace(left,right,301),left+edge,right-edge])
    track=[]
    for phi,u in zip(grid,result.sol(grid).T,strict=True):
        V,_,T,Q,_,_,_,_,lapse=quantities(phi,u)
        shape=(3*u[3]-u[2])/2
        track.append([float(phi),float(u[2]),float(shape),float(lapse),
                      float(u[4]*V/entry_volume),float(u[5]*V/entry_volume),float(T),float(Q),float(u[6])])
    return {"ratio":ratio,"exit":track[-1],"background_proper_time_span":float(sol(right)[3]-sol(left)[3]),
            "track":track}


def main():
    left=brentq(lambda p:matter(p)[0]-1,-.12,0)
    right=brentq(lambda p:matter(p)[0]-1,0,.16)
    def incoming(s0):
        h,y,s,_,_ = integrate(s0)(left)
        return 3*s*s/density(left,h,y)
    shear=brentq(lambda s:incoming(s)-.01,0,1e-5,xtol=5e-17)
    sol,axis=background(shear,5e-13)
    H0=abs(sol(left)[0])
    pole=brentq(lambda phi: coefficients(sol,phi)[0]-coefficients(sol,phi)[2]/2,
                left,right,xtol=5e-16)
    errors=[]
    for phi in (left,pole-1e-6,pole,pole+1e-6,right):
        point,H=coefficients(sol,phi),sol(phi)[0]
        for direction,kinetic,gradient in [((.13,-.09,.3*H0,-.21*H0),.2*H0**2,.31*H0**2),
                                            ((-.23,.4,-.6*H0,.51*H0),.37*H0**2,.15*H0**2)]:
            numerical=exact_direction_check(point,H,direction,kinetic,gradient)
            result,alpha=force(point,H,direction,kinetic,gradient)
            errors.append(abs(numerical-np.array((*result,alpha)))/np.array([H0,H0,H0**2,H0**2,1.]))
    max_error=np.max(errors,axis=0)
    assert max(max_error)<1e-6
    previous=shape_impulse(sol,axis,left,right)
    primary,checks=[],[]
    for ratio,old in zip(RATIOS,previous,strict=True):
        run=integrate_case(sol,axis,left,right,ratio,"DOP853",2e-12)
        other=integrate_case(sol,axis,left,right,ratio,"Radau",6e-13)
        error=np.max(abs(np.array(run["track"])-other["track"]),axis=0)
        impulse_error=abs(run["exit"][5]-old["canonical_shape_impulse_over_momentum_unit"])
        assert max(error)<1e-11 and impulse_error<1e-11
        primary.append(run)
        checks.append({"entry_ratio":ratio,"solver_max_abs_each_column":error.tolist(),
                       "shape_impulse_comparison_error":impulse_error})
    print(json.dumps({"incoming_shear_fraction":incoming(shear),"phi_D_zero":pole,
                      "exact_hamiltonian_direction_checks":len(errors),
                      "max_scaled_exact_check_error":max_error.tolist(),
                      "columns":["phi","volume_log","axial_transverse_log_ratio","lapse_perturbation",
                                 "volume_momentum_over_unit","shape_momentum_over_unit","T","Q","proper_time_perturbation"],
                      "cases":primary,"verification":checks},indent=2,allow_nan=False))


if __name__=="__main__":
    main()
