"""Retarded tensor response at order epsilon^3 from both forced metric sectors."""
import json
import math

import numpy as np
from scipy.integrate import quad, solve_ivp
from scipy.optimize import brentq

from axial_cubic import local_terms
from axial_dhost import BETA, COEFFICIENTS, density, integrate, matter
from homogeneous_metric_response import force
from homogeneous_tensor_contact import coefficients
from regular_axial import RATIOS, background
from second_harmonic_response import auxiliary_sources, regular_scalar


def tensor_sources(A,v,K,F,G,homogeneous,second):
    """Return (amplitude rate, momentum rate per background volume) for each leg."""
    w,e,lapse0 = homogeneous
    Z,lapse2,shift2 = second
    gradient0=F*(w-2*e)+G*lapse0
    gradient2=2*F*Z+G*lapse2
    kinetic2=lapse2-2*Z
    return ((v*(lapse0-w),-gradient0*K*K*A),
            (v*kinetic2/2-shift2*A/4,gradient2*K*K*A/2+shift2*v/4),
            (v*kinetic2/2+shift2*A/4,-3*gradient2*K*K*A/2+3*shift2*v/4))


def exact_fourier_derivative(A,v,K,X,homogeneous,second,r, *, curvature=COEFFICIENTS["x3"]):
    """Complex-step derivative of the exact fixed-metric tensor Hamilton equations."""
    f2,f3=curvature
    step=1e-19j
    z=np.arange(48)*(2*np.pi/48)
    w,e,lapse0=(value*step for value in homogeneous)
    Z,lapse2,shift2=(value*step for value in second)
    Z=Z*np.cos(2*z)
    N=1+lapse0+lapse2*np.cos(2*z)
    shift=shift2*np.sin(2*z)/(2*K)
    adjusted_X=X/N**2
    F=1+f2*adjusted_X**2+f3*adjusted_X**3
    kinetic=N*np.exp(-w-2*Z)
    gradient=N*F*np.exp(w+2*Z-2*e)
    velocity=v*np.cos(z)
    slope=-K*A*np.sin(z)
    dA=2*np.mean((kinetic*velocity+shift*slope)*np.cos(r*z))
    dp=2*r*K*np.mean((gradient*slope+shift*velocity)*np.sin(r*z))
    return np.array([dA.imag,dp.imag])/step.imag


def retarded_split(terms, incoming, outgoing, target, left, right, bounce, *, validate_forward):
    """Attribute a terminal projection to incoming data and signed source windows."""
    adjoint = solve_ivp(
        lambda phi, weight: -terms(phi)[0].T @ weight,
        (right, left), target, method="DOP853", rtol=7e-13, atol=1e-15, dense_output=True,
    )
    assert adjoint.success

    def integrand(phi):
        return float(adjoint.sol(phi) @ terms(phi)[1])

    initial = float(adjoint.sol(left) @ incoming)
    direct = float(target @ outgoing)
    windows = []
    for half_width in (.05, .10, .20):
        bounds = (left, bounce - half_width * (bounce - left),
                  bounce + half_width * (right - bounce), right)
        assert all(a < b for a, b in zip(bounds[:-1], bounds[1:], strict=True))
        intervals = []
        for label, start, stop in zip(("before", "near", "after"), bounds[:-1], bounds[1:], strict=True):
            integral, error = quad(integrand, start, stop, epsabs=2e-19, epsrel=2e-10, limit=200)
            row = {"window": label, "start_phi": start, "end_phi": stop,
                   "weighted_source": integral, "quadrature_error_estimate": error}
            if validate_forward and half_width == .10:
                def forced(phi, state):
                    matrix, source = terms(phi)
                    return matrix @ state + source

                segment = solve_ivp(forced, (start, stop), np.zeros_like(incoming),
                                    method="Radau", rtol=7e-13, atol=1e-23)
                assert segment.success
                final = segment.y[:, -1]
                if stop < right:
                    tail = solve_ivp(lambda phi, state: terms(phi)[0] @ state, (stop, right), final,
                                     method="Radau", rtol=7e-13, atol=1e-23)
                    assert tail.success
                    final = tail.y[:, -1]
                forward = float(target @ final)
                error = abs(forward - integral)
                assert error < 1e-7 * max(abs(integral), 1e-10)
                row["forward_masked_source"] = forward
                row["forward_absolute_error"] = error
            intervals.append(row)
        signed = [row["weighted_source"] for row in intervals]
        residual = abs(initial + math.fsum(signed) - direct)
        scale = max(abs(initial), abs(direct), *map(abs, signed))
        assert residual < 1e-8 * scale, (initial, direct, signed, residual)
        windows.append({"fraction_of_each_clock_leg": half_width, "intervals": intervals,
                        "closure_absolute_error": residual})

    return {"incoming_propagated": initial, "direct": direct, "windows": windows}


def feedback_equations(sol, axis, H0, momentum_unit, k):
    """Use one canonical normalization at every integration or restart slice."""
    def material(phi):
        h,y,_,_,mean=sol(phi)
        return h,y,math.exp(3*mean),local_terms(sol,axis,phi,COEFFICIENTS["x3"]),coefficients(sol,phi),BETA

    return feedback_equations_for_material(material, H0, momentum_unit, k)


def feedback_equations_for_material(material, H0, momentum_unit, k):
    """Use the same ADM vertices with locally evaluated material coefficients."""
    def local(phi,state):
        H,y,volume,terms,homogeneous_point,beta=material(phi)
        D,C,B,delta,F,G,ai2,_=terms
        K=k*math.sqrt(ai2)
        A,P,w,e,pw,pe,Z,Pz=state[:8]
        v=P*momentum_unit/volume
        T,Q=v*v/2,(K*A)**2/2
        q=4*K*K
        flow0,alpha0=force(homogeneous_point,H,(w,e,H0*pw,H0*pe),T,Q,beta=beta)
        flow2,dpz,alpha2,xi2,_=regular_scalar(
            Z,Pz*momentum_unit/volume,(D,C,B,delta,F,G,q),auxiliary_sources(A,v,K,F,G))
        return volume,y,K,F,G,A,v,(w,e,alpha0),(Z,alpha2,xi2),flow0,flow2,dpz

    def rhs(phi,state):
        volume,y,K,F,G,A,v,h0,h2,flow0,flow2,dpz=local(phi,state)
        dw,de,da,dd=flow0
        equations=[v,-volume*F*K*K*A/momentum_unit,dw,de,da/H0,dd/H0,flow2,dpz*volume/momentum_unit]
        for mode,(a,p),(da,dp) in zip((1,1,3),np.reshape(state[8:],(3,2)),
                                      tensor_sources(A,v,K,F,G,h0,h2),strict=True):
            equations.extend((p*momentum_unit/volume+da,volume/momentum_unit*(-mode**2*F*K*K*a+dp)))
        return np.array(equations)/y

    return rhs, local


def integrate_feedback(sol,axis,left,right,ratio,method,rtol,initial_pair=(1.,0.),
                       zero_initial_cubic_velocity=False, *, include_metric_exit=False,
                       include_retarded_budget=False):
    H0=abs(sol(left)[0])
    volume0=math.exp(3*sol(left)[4])
    momentum_unit=volume0*H0
    k=ratio*H0*math.exp(axis(left))

    rhs, local = feedback_equations(sol, axis, H0, momentum_unit, k)

    initial=np.array(tuple(initial_pair)+(0.,)*12)
    if zero_initial_cubic_velocity:
        _,_,K,F,G,A,v,h0,h2,*_=local(left,initial)
        initial[9:14:2]=[-rate/H0 for rate,_ in tensor_sources(A,v,K,F,G,h0,h2)]
        assert max(abs(rhs(left,initial)[8:14:2]))<1e-18
    result=solve_ivp(rhs,(left,right),initial,method=method,rtol=rtol,
                     atol=(1e-15,1e-18,1e-23,1e-23,1e-19,1e-19,1e-23,1e-19)+(1e-24,1e-22)*3,
                     dense_output=True)
    assert result.success
    pole=brentq(lambda phi:local_terms(sol,axis,phi,COEFFICIENTS["x3"])[0],left,right,xtol=5e-16)
    edge=np.geomspace(1e-9,.003,70)
    grid=np.unique(np.r_[np.linspace(left,right,261),left+edge,right-edge,pole])
    states=result.sol(grid).T
    forcing_error=[]
    zeros=(0.,0.,0.)
    for phi in (left,pole-1e-6,pole,pole+1e-6,right):
        _,y,K,F,G,A,v,h0,h2,*_=local(phi,result.sol(phi))
        expected=tensor_sources(A,v,K,F,G,h0,h2)
        exact=(exact_fourier_derivative(A,v,K,y*y/2,h0,zeros,1),
               exact_fourier_derivative(A,v,K,y*y/2,zeros,h2,1),
               exact_fourier_derivative(A,v,K,y*y/2,zeros,h2,3))
        forcing_error.append(np.abs(np.array(expected)-exact)/np.array([H0,H0**2]))
    trace=np.column_stack((grid,states[:,0],states[:,8:14],states[:,8]+states[:,10],
                           states[:,9]+states[:,11]))
    record = {"ratio":ratio,"crossing_phi":pole,"exit":trace[-1].tolist(),
              "trace":trace.tolist(),"max_scaled_source_replay_error":float(np.max(forcing_error))}
    if include_metric_exit:
        record["metric_exit"] = {"axial_log_scale":float(states[-1, 3]),
                                 "scalar_second_harmonic":float(states[-1, 6])}
    if include_retarded_budget:
        def coupled_terms(phi):
            state = result.sol(phi)
            volume,y,K,F,G,A,v,_,_,*_ = local(phi,state)
            D,C,B,delta,*_ = local_terms(sol,axis,phi,COEFFICIENTS["x3"])
            scale = momentum_unit / volume
            parameters = (D,C,B,delta,F,G,4*K*K)
            no_source = (0., 0., 0.)

            def second_to_third(Z, Pz, force2):
                dz, dpz, lapse, shift, _ = regular_scalar(Z, Pz*scale, parameters, force2)
                da, dp = tensor_sources(A,v,K,F,G,no_source,(Z,lapse,shift))[2]
                return np.array((dz, dpz/scale, da, dp/scale)) / y

            matrix = np.column_stack((
                second_to_third(1., 0., no_source), second_to_third(0., 1., no_source),
                np.array((0., 0., 0., -9*F*K*K/scale)) / y,
                np.array((0., 0., scale, 0.)) / y,
            ))
            source = second_to_third(0., 0., auxiliary_sources(A,v,K,F,G))

            # Reconstruct the same ordered subsystem from its actual solution.
            current = state[[6, 7, 12, 13]]
            expected = rhs(phi,state)[[6, 7, 12, 13]]
            assert np.allclose(matrix @ current + source, expected, rtol=2e-11, atol=2e-17)
            return matrix, source

        bounce = brentq(lambda phi: sol(phi)[0], left, right, xtol=5e-16)
        indices = [6, 7, 12, 13]
        target = np.array((2 * states[-1, 0], 0., 9., 0.))
        budget = retarded_split(coupled_terms, initial[indices], states[-1,indices],
                                target, left, right, bounce, validate_forward=method == "DOP853")
        budget["outgoing_geometry"] = float(2 * states[-1, 0] * states[-1, 6])
        budget["direct_curvature"] = budget.pop("direct")
        budget["bounce_phi"] = bounce
        budget["constraint_crossing_phi"] = pole
        record["retarded_budget"] = budget
    return record


def main():
    left=brentq(lambda p:matter(p)[0]-1,-.12,0)
    right=brentq(lambda p:matter(p)[0]-1,0,.16)
    def fraction(initial):
        h,y,s,_,_=integrate(initial)(left)
        return 3*s*s/density(left,h,y)
    shear=brentq(lambda s:fraction(s)-.01,0,1e-5,xtol=5e-17)
    sol,axis=background(shear,5e-13)
    cases=[]
    for ratio in RATIOS:
        run=integrate_feedback(sol,axis,left,right,ratio,"DOP853",2e-12)
        independent=integrate_feedback(sol,axis,left,right,ratio,"Radau",7e-13)
        change=np.max(abs(np.array(run["trace"])-independent["trace"]),axis=0)
        assert run["max_scaled_source_replay_error"]<1e-11 and max(change[2:])<1e-15, (ratio, run["max_scaled_source_replay_error"], change, run["exit"])
        run["solver_max_absolute_change"]=change.tolist()
        cases.append(run)
    print(json.dumps({"incoming_shear_fraction":fraction(shear),
                      "columns":["phi","linear_fundamental_amplitude","fundamental_amplitude_from_0",
                                 "fundamental_momentum_from_0","fundamental_amplitude_from_2k",
                                 "fundamental_momentum_from_2k","third_harmonic_amplitude",
                                 "third_harmonic_momentum","total_fundamental_cubic_amplitude",
                                 "total_fundamental_cubic_momentum"],
                      "cases":cases},indent=2,allow_nan=False))


if __name__=="__main__":
    main()
