"""Homogeneous lapse contribution and axial-scale source of a DHOST tensor pair."""
from decimal import Decimal, localcontext
import json
import math

import numpy as np
from scipy.integrate import quad, solve_ivp
from scipy.optimize import brentq

from axial_dhost import BETA, GAMMA, COEFFICIENTS, density, integrate, matter
from regular_axial import RATIOS, background


def covector_pair(u, v):
    """Contract through the inverse homogeneous kinetic matrix."""
    return (u[1]*v[1]-u[0]*v[1]-u[1]*v[0])/2


def coefficients(sol, phi):
    h,y,s,_,_ = sol(phi)
    x = y*y/2
    g,_,potential,_ = matter(phi)
    p,l,b = h-s,h+2*s,GAMMA*y**3
    f2,f3 = COEFFICIENTS["x3"]
    f = 1+f2*x*x+f3*x**3
    grad = 1-3*f2*x*x-5*f3*x**3
    c = (1-g)*x+6*BETA*x*x+3*h*b+.75*b*b
    return p,l,b,x,g,potential,f,grad,c


def analytically(p,l,b,f,grad,c,T,Q):
    r = (-2*(p+l)+2*b/3,-2*p+b/3)
    direction = (p-b/2,l-b/2)
    n_eta = -(r[0]*direction[0]+r[1]*direction[1])/(2*c)
    source = T+grad*Q
    return source, source**2/(4*c), -T-f*Q+source*n_eta


def replay(point,T,Q):
    """Compare the quartic coefficient to an exact lapse-eliminated density."""
    with localcontext() as ctx:
        ctx.prec = 85
        p,l,b,x,g,V,F,G,C = [Decimal(str(v)) for v in point]
        T,Q = Decimal(str(T)),Decimal(str(Q))
        beta = Decimal(str(BETA))
        f2,f3 = [Decimal(str(v)) for v in COEFFICIENTS["x3"]]
        B = (2*b/3,b/3)
        r0 = (-2*(p+l)+B[0],-2*p+B[1])
        bb = covector_pair(B,B)
        pressure_x = (1-g)*x
        beta_x = beta*x*x
        nf2,nf3 = f2*x*x,f3*x**3

        def exact_lapse(N, r):
            rr, rb = covector_pair(r,r), covector_pair(r,B)
            value = N*rr/2 - rb/N**2 + bb/(2*N**5)-pressure_x/N-beta_x/N**3+N*V
            slope = rr/2 + 2*rb/N**3 - 5*bb/(2*N**6)+pressure_x/N**2+3*beta_x/N**4+V
            curvature = -6*rb/N**4+15*bb/N**7-2*pressure_x/N**3-12*beta_x/N**5
            return value,slope,curvature

        one = Decimal(1)
        h_origin, residual, curvature = exact_lapse(one,r0)

        def reduced(eta, stress_scale):
            volume = eta.exp()
            r = tuple(v/volume for v in r0)
            N = one
            for _ in range(14):
                h, first, second = exact_lapse(N,r)
                first -= residual
                gradient = 1-3*nf2/N**4-5*nf3/N**6
                dgradient = 12*nf2/N**5+30*nf3/N**7
                change = ((first*volume+(T+gradient*Q)*stress_scale/volume) /
                          (second*volume+dgradient*Q*stress_scale/volume))
                N -= change
                if abs(change) < Decimal("1e-78"):
                    break
            else:
                raise RuntimeError("Lapse Newton solve did not converge")
            h = exact_lapse(N,r)[0] - residual*(N-one)
            wave = N*T+(N+nf2/N**3+nf3/N**5)*Q
            return volume*h + stress_scale*wave/volume, N

        stress = Decimal("1e-22")
        shift = Decimal("1e-15")
        value,N = reduced(Decimal(0),stress)
        exact_f = 1+nf2+nf3
        numeric = (value-h_origin-stress*(T+exact_f*Q))/stress**2
        numeric_lapse = (N-1)/stress
        positive = reduced(shift,stress)[0]-reduced(shift,Decimal(0))[0]
        negative = reduced(-shift,stress)[0]-reduced(-shift,Decimal(0))[0]
        numeric_eta = (positive-negative)/(2*shift*stress)
        a,b,c = analytically(p,l,b,F,G,C,T,Q)
        return {
            "scaled_hessian_error":float(abs(curvature+2*C)/(2*C)),
            "contact_error_over_1_over_C":float(abs(numeric-b)*C),
            "source_error":float(abs(numeric_eta-c)),
            "lapse_response_error_scaled_by_C":float(abs(numeric_lapse-a/(2*C))*C),
            "absolute_background_lapse_residual":float(abs(residual)),
        }


def shape_impulse(sol, axis, left, right):
    h,y,_,_,log_volume_mean = sol(left)
    unit = math.exp(3*log_volume_mean)*abs(h)
    results = []
    for ratio in RATIOS:
        k = ratio*abs(h)*math.exp(axis(left))

        def terms(phi):
            _,clock,_,_,mean = sol(phi)
            f = coefficients(sol,phi)[6]
            volume = math.exp(3*mean)
            return volume,clock,f*(k*math.exp(-axis(phi)))**2

        def rhs(phi,state):
            volume,clock,gradient = terms(phi)
            amplitude,momentum,impulse = state
            return (momentum*unit/(volume*clock),-volume*gradient*amplitude/(unit*clock),
                    volume*gradient*amplitude**2/(unit*clock))

        def check_with(method,tolerance):
            return solve_ivp(rhs,(left,right),(1.,0.,0.),method=method,rtol=tolerance,
                             atol=1e-17,dense_output=True)

        direct = check_with("DOP853",2e-12)
        independent = check_with("Radau",4e-13)
        assert direct.success and independent.success
        end = direct.y[:,-1]
        replay_delta = abs(end[2]-independent.y[2,-1])

        def square_rate(phi):
            volume,clock,_ = terms(phi)
            momentum = direct.sol(phi)[1]
            return unit*momentum**2/(volume*clock)

        quadrature = quad(square_rate,left,right,epsabs=1e-20,epsrel=1e-9)[0]
        identity_delta = abs(end[2]-(-end[0]*end[1]+quadrature))
        assert end[2]>0 and max(replay_delta,identity_delta)<1e-11
        results.append({"entry_K_over_abs_H":ratio,"exit_tensor_amplitude":float(end[0]),
                        "canonical_shape_impulse_over_momentum_unit":float(end[2]),
                        "radau_absolute_change":float(replay_delta),
                        "integration_by_parts_error":float(identity_delta)})
    return results


def main():
    left = brentq(lambda p:matter(p)[0]-1,-.12,0)
    right = brentq(lambda p:matter(p)[0]-1,0,.16)
    def incoming(s0):
        h,y,s,_,_ = integrate(s0)(left)
        return 3*s*s/density(left,h,y)
    shear = brentq(lambda s:incoming(s)-.01,0,1e-5,xtol=5e-17)

    def scan(tolerance, check):
        sol,_ = background(shear,tolerance)
        point = lambda phi: coefficients(sol,phi)
        grid = np.linspace(left,right,401)
        def signed_stress(phi):
            return sum(point(phi)[6:8])
        def constraint(phi):
            p,_,b,*_ = point(phi)
            return p-b/2

        cross = brentq(constraint,left,right,xtol=5e-16)
        zeros = [brentq(signed_stress,a,b,xtol=5e-16)
                 for a,b in zip(grid[:-1],grid[1:]) if signed_stress(a)*signed_stress(b)<0]
        track = []
        for phi in sorted(set((*grid,cross,*zeros))):
            p,l,b,_,_,_,f,grad,c = point(phi)
            source,contact,eta = analytically(p,l,b,f,grad,c,f,1.)
            track.append([float(phi),float(c),float(source),float(contact),float(eta)])
        assert len(zeros)==2 and min(row[1] for row in track)>0
        selected = []
        errors = []
        for phi in (left,zeros[0],cross,zeros[1],right):
            params = point(phi)
            p,l,b,_,_,_,f,grad,c = params
            source,contact,eta = analytically(p,l,b,f,grad,c,f,1.)
            selected.append({"phi":phi,"C":c,"F":f,"G":grad,"lapse_source_over_Q":source,
                             "lapse_contact_over_Q_squared":contact,"axial_scale_derivative_over_Q":eta})
            if check:
                for kinetic,gradient in ((f,1.),(.71,1.32),(1.,0.),(0.,1.)):
                    errors.append(replay(params,kinetic,gradient))
        maxima = {field:max(row[field] for row in errors) for field in errors[0]} if errors else {}
        assert all(value<1e-7 for field,value in maxima.items() if field!="absolute_background_lapse_residual")
        return {"phi_D_zero":cross,"stress_zero_phi":zeros,"sampled_minimum_C":min(row[1] for row in track),
                "selected":selected,"track":track,"exact_lapse_checks":len(errors),"max_replay_errors":maxima}

    primary=scan(2e-11,True)
    tight=scan(5e-13,False)
    root_change=max(abs(a-b) for a,b in zip(primary["stress_zero_phi"],tight["stress_zero_phi"],strict=True))
    assert root_change<1e-9
    solution,axis = background(shear,5e-13)
    print(json.dumps({"incoming_shear_fraction":incoming(shear),"stress_zero_tolerance_delta":root_change,
                      "result":primary,"standing_wave_shape_impulse":shape_impulse(solution,axis,left,right)},
                     indent=2,allow_nan=False))


if __name__ == "__main__":
    main()
