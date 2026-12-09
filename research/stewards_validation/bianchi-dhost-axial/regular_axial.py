"""Regular Hamiltonian transfer of axial Case 1 DHOST perturbations."""
import json
import math

import numpy as np
from scipy.integrate import quad, solve_ivp
from scipy.optimize import brentq

from axial_dhost import BETA, GAMMA, COEFFICIENTS, PHI_RANGE, coefficients, density, integrate, matter, rhs

RATIOS = (.05, .1, .25, .5)


def background(s_b, rtol):
    sol = integrate(s_b, rtol=rtol)

    def axis_rate(phi, _axis_log):
        h,y,s,_,_ = sol(phi)
        return [(h+2*s)/y]

    axes = [solve_ivp(axis_rate,(0.,edge),[0.],method="DOP853",
                     rtol=rtol,atol=rtol/50,dense_output=True) for edge in PHI_RANGE]
    assert all(trace.success for trace in axes)
    return sol, lambda phi: float(axes[int(phi>=0)].sol(phi)[0])


def check_background_constraints(sol, left, right):
    scaled_m = 0.
    scaled_n = 0.
    for phi in np.linspace(left,right,1501):
        h,y,s,_,_ = sol(phi)
        dh,dy,ds = rhs(phi,h,y,s)
        p,l = h-s,h+2*s
        g,_,potential,_ = matter(phi)
        x = y*y/2
        braiding = GAMMA*y**3
        pressure = (1-g)*x+BETA*x*x-potential
        c0 = pressure-p*p-2*p*l+braiding*h
        m = -2*(p+l)+2*braiding/3
        dm = -4*dh-2*ds+2*GAMMA*y*y*dy
        terms_m = (2*c0,dm,3*h*m)
        terms_n = (3*h*h,-density(phi,h,y),-3*s*s)
        # The negative and positive terms can nearly cancel at H=0.
        base_scale = abs((1-g)*x)+3*BETA*x*x+abs(potential)+abs(3*h*braiding)
        scaled_m = max(scaled_m,abs(2*c0-dm-3*h*m)/(sum(map(abs,terms_m))+base_scale))
        scaled_n = max(scaled_n,abs(sum(terms_n))/(sum(map(abs,terms_n))+base_scale))
    assert max(scaled_m,scaled_n)<4e-7
    return {"transverse_euler_relative_residual":float(scaled_m),
            "lapse_constraint_relative_residual":float(scaled_n)}


def transfer(sol, axis_log, left, right, wave_ratio, poly, rtol):
    h0,y0,s0,_,logmean0 = sol(left)
    k_b = wave_ratio*abs(h0)*math.exp(axis_log(left))
    volume0 = math.exp(3*logmean0)
    momentum_unit = volume0*abs(h0)
    if not momentum_unit > 0:
        raise ValueError("entry slice requires nonzero H")

    def terms(phi):
        h,y,s,_,logmean = sol(phi)
        p,l = h-s,h+2*s
        b = GAMMA*y**3
        d = p-b/2
        delta = l-p
        z = p+l-b
        x = y*y/2
        g,_,_,_ = matter(phi)
        px = 1-g+2*BETA*x
        kinetic_bare = x*px+4*BETA*x*x-p*p-2*p*l+6*h*b
        c = kinetic_bare+2*z*d-d*d
        f = 1+poly[0]*x*x+poly[1]*x**3
        grad = f-2*x*(2*poly[0]*x+3*poly[1]*x*x)
        k_squared = (k_b*math.exp(-axis_log(phi)))**2
        volume = math.exp(3*logmean)
        assert math.isclose(4*c,coefficients(phi,sol(phi),poly)[1],abs_tol=1e-16)
        return y,d,delta,z,kinetic_bare,c,f,grad,k_squared,volume

    def regular(phi,flat):
        y,d,delta,z,_,c,f,g,k2,vol = terms(phi)
        curvature,p_scaled = flat.reshape(2,2)
        u = p_scaled*(momentum_unit/vol)
        j = (z-d)*delta+g*k2
        alpha = (d*u-j*curvature)/c
        velocity = delta*curvature+d*alpha
        xi = u + velocity-z*alpha
        dp = (f*k2*curvature+g*k2*alpha-delta*xi)*vol/momentum_unit
        return (np.r_[velocity,dp]/y).reshape(-1)

    def reduced(phi,flat):
        y,d,delta,z,sigma,c,f,g,k2,vol = terms(phi)
        a = c/(d*d)
        cross = -2*z*delta/d-2*sigma*delta/(d*d)+2*g*k2/d
        potential = sigma*delta*delta/(d*d)+f*k2-2*g*k2*delta/d
        curvature,p_scaled = flat.reshape(2,2)
        velocity = (p_scaled*momentum_unit/vol-cross*curvature/2)/a
        dp = vol/momentum_unit * (cross*velocity/2+potential*curvature)
        return (np.r_[velocity,dp]/y).reshape(-1)

    pole = brentq(lambda p:terms(p)[1],left,right,xtol=5e-16)
    identity = np.eye(2).ravel()
    crossing = solve_ivp(regular,(left,right),identity,rtol=rtol,atol=1e-16,
                         method="DOP853",dense_output=True)
    assert crossing.success
    matrix = crossing.y[:,-1].reshape(2,2)
    assert abs(np.linalg.det(matrix)-1)<3e-8
    away = []
    for lo,hi in ((left,pole-.001),(pole+.001,right)):
        left_state = crossing.sol(lo)
        known = crossing.sol(hi)
        other = solve_ivp(reduced,(lo,hi),left_state,rtol=rtol,atol=1e-16,method="DOP853")
        assert other.success
        away.append(float(np.max(abs(other.y[:,-1]-known))))
    assert max(away)<2e-7

    y,d,delta,z,_,c,f,g,k2,vol = terms(pole)
    zeta,p_scaled = crossing.sol(pole).reshape(2,2)
    u = p_scaled*momentum_unit/vol
    alpha = (d*u-((z-d)*delta+g*k2)*zeta)/c
    xi = u+delta*zeta+(d-z)*alpha
    return {
        "K_at_bounce":k_b,
        "regular_transfer_matrix":matrix.tolist(),
        "determinant":float(np.linalg.det(matrix)),
        "phi_pole":pole,"A_times_D_squared_at_pole":c,
        "lapse_at_pole_for_input_basis":alpha.tolist(),
        "shift_divergence_at_pole_for_input_basis":xi.tolist(),
        "reduced_replay_max_absolute_delta":max(away),
        "plot_phi":np.linspace(left,right,281).tolist(),
        "plot_zeta_for_unit_initial_curvature":crossing.sol(np.linspace(left,right,281))[0].tolist(),
        "plot_zeta_for_unit_initial_momentum":crossing.sol(np.linspace(left,right,281))[1].tolist(),
    }


def main():
    vin = brentq(lambda p:matter(p)[0]-1,-.12,0)
    vout = brentq(lambda p:matter(p)[0]-1,0,.16)
    def incoming(s_b):
        h,y,s,_,_ = integrate(s_b)(vin)
        return 3*s*s/density(vin,h,y)
    sb = brentq(lambda s:incoming(s)-.01,0,1e-5,xtol=5e-17)
    outputs, equations = {}, {}
    for label,s_shear in (("isotropic",0.),("one_percent_shear",sb)):
        corrections = ("mixed","x3")
        for name in corrections:
            key = label + "_" + name
            sol,axis = background(s_shear,2e-11)
            refined_sol,refined_axis = background(s_shear,5e-13)
            if name=="mixed":
                equations[label] = check_background_constraints(sol,vin,vout)
            rows = []
            for ratio in RATIOS:
                record = transfer(sol,axis,vin,vout,ratio,COEFFICIENTS[name],2e-10)
                fine = transfer(refined_sol,refined_axis,vin,vout,ratio,COEFFICIENTS[name],5e-13)
                discrepancy = float(np.max(abs(np.array(record["regular_transfer_matrix"]) -
                                               fine["regular_transfer_matrix"])))
                assert discrepancy<2e-7
                rows.append({"entry_K_over_abs_H":ratio,"entry_phi":vin,"exit_phi":vout,
                             "max_absolute_delta_at_tighter_tolerances":discrepancy,**record})
            outputs[key] = rows
    iso_sol, iso_axis = background(0.,2e-11)
    limit = transfer(iso_sol,iso_axis,vin,vout,0.,COEFFICIENTS["mixed"],2e-11)
    entry = iso_sol(vin)
    p_unit = math.exp(3*entry[4])*abs(entry[0])
    def isotropic_integrand(phi):
        _, y, _, _, scale = iso_sol(phi)
        d, kinetic, *_ = coefficients(phi,iso_sol(phi),COEFFICIENTS["mixed"])
        return p_unit*d*d/(kinetic*math.exp(3*scale)*y)
    analytical, _ = quad(isotropic_integrand,vin,vout,epsabs=2e-16,epsrel=2e-9)
    limit_error = float(np.max(np.abs(np.array(limit["regular_transfer_matrix"]) -
                                         [[1.,analytical],[0.,1.]])))
    assert limit_error<2e-11
    print(json.dumps({"entry_and_exit_g":1,"incoming_shear_fraction":incoming(sb),
                      "on_shell_checks":equations,"isotropic_zero_wavenumber_limit":{
                      "curvature_from_unit_momentum_quadrature":analytical,"matrix_max_error":limit_error},
                      "results":outputs},indent=2,allow_nan=False))


if __name__=="__main__":
    main()
