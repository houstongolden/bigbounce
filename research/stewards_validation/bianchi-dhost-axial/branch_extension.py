"""Continue the reconstructed Case 1 trajectory back to its turnaround."""
import json
import math

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

from axial_dhost import BETA, COEFFICIENTS, GAMMA, density, integrate, matter, rhs
from cutoff_audit import curvature_scale
from oblique_dhost import directions, principal
from regular_axial import background


def extended(shear, method, tolerance):
    seed = integrate(shear, rtol=5e-13)(0.)
    def flow(phi, state):
        h,y,s,t,mean,axis = state
        if y<=0:
            raise ValueError("Lost the monotonic scalar clock")
        return np.array((*rhs(phi,h,y,s),1.,h,h+2*s))/y
    sol = solve_ivp(flow,(0.,-4.),np.r_[seed,0.],rtol=tolerance,
                    atol=[1e-18,1e-17,1e-19,1e-9,1e-14,1e-14],
                    dense_output=True,method=method)
    assert sol.success
    def background_at(phi):
        return sol.sol(phi)[:5]
    def log_axial_at(phi):
        return float(sol.sol(phi)[5])
    return sol, background_at, log_axial_at


def normalized_friedmann(phi, state):
    h,y,s,*_ = state
    g, _, potential, _ = matter(phi)
    x = y*y/2
    terms = [3*h*h,-(1-g)*x,-3*BETA*x*x,-3*GAMMA*h*y**3,-potential,-3*s*s]
    return abs(sum(terms))/sum(map(abs,terms))


def summarize(sol, axis, entry):
    turn = brentq(lambda p:sol(p)[0],-.5,-.25,xtol=5e-15)
    h,y,s,t,log_a = sol(turn)
    hdot = rhs(turn,h,y,s)[0]
    rho = density(turn,h,y)
    grid = np.linspace(-4.,0.,4001)
    rates = np.array([sol(p)[0] for p in grid])
    roots = [brentq(lambda p:sol(p)[0],lo,hi)
             for lo,hi,a,b in zip(grid[:-1],grid[1:],rates[:-1],rates[1:],strict=True)
             if a*b<0.]
    assert len(roots)==1
    assert sol(turn-.01)[0]>0 and sol(turn+.01)[0]<0 and hdot<0
    diagnostics = []
    for angle in (0.,30.,45.,60.,90.):
        wave = directions(sol,axis,entry,.5,math.radians(angle))
        n, k_squared = wave(turn)
        _, C, even_speeds, odd_speed = principal(turn,sol(turn),n,COEFFICIENTS["x3"])
        curvature = curvature_scale(turn,sol(turn))
        speed_grid = []
        for phi in np.linspace(turn,entry,1001):
            direction,_ = wave(phi)
            _, _, speeds, odd = principal(phi,sol(phi),direction,COEFFICIENTS["x3"])
            speed_grid.append(min(speeds[0],odd))
        diagnostics.append({"entry_angle_deg":angle,"turn_C":C,
                            "turn_physical_K_at_entry_ratio_half":math.sqrt(k_squared),
                            "turn_frequencies_at_entry_ratio_half":np.sqrt(k_squared*np.r_[even_speeds,odd_speed]).tolist(),
                            "turn_frequency_over_curvature_at_entry_ratio_half":(np.sqrt(k_squared*np.r_[even_speeds,odd_speed])/curvature).tolist(),
                            "minimum_speed_squared_turn_to_entry":float(min(speed_grid))})
    return {"phi_turnaround":turn,"Hdot_turnaround":float(hdot),
            "rho_turnaround":float(rho),"shear_contribution_turnaround":float(3*s*s),
            "effective_density_cancellation_residual":float(abs(rho+3*s*s)/(3*s*s)),
            "normalized_friedmann_residual_max_sampled":float(max(normalized_friedmann(p,sol(p)) for p in grid)),
            "contraction_efolds":float(log_a),
            "contraction_efolds_to_internal_g_equals_one":float(log_a-sol(entry)[4]),
            "a_turn_over_a_bounce":math.exp(log_a),
            "turn_proper_time_before_bounce":float(-t),
            "turn_proper_time_before_entry":float(sol(entry)[3]-t),
            "turn_kretschmann_quarter_power":curvature_scale(turn,sol(turn)),
            "H_at_phi_minus_4":float(sol(-4.)[0]),
            "turnaround_linear_checks":diagnostics}


def main():
    entry = brentq(lambda p:matter(p)[0]-1,-.12,0.)
    def fraction(s0):
        h,y,s,*_ = integrate(s0,rtol=5e-13)(entry)
        return 3*s*s/density(entry,h,y)
    s0 = brentq(lambda s:fraction(s)-.01,0.,1e-5,xtol=5e-17)
    _, sol, axis = extended(s0,"DOP853",5e-13)
    _, check, check_axis = extended(s0,"Radau",5e-12)
    result = summarize(sol,axis,entry)
    control = summarize(check,check_axis,entry)
    for key in ("phi_turnaround","contraction_efolds"):
        delta = abs(result[key]-control[key])
        assert delta<2e-8, (key, delta)
        result[key+"_solver_disagreement"] = delta
    base, base_axis = background(s0,5e-13)
    result["earlier_solver_overlap_relative_error"] = float(max(
        np.max(abs(sol(t)[:3]-base(t)[:3])/(np.abs(base(t)[:3])+1e-7))
        for t in np.linspace(-.16,0.,321)))
    result["axis_log_overlap_max_absolute_error"] = float(max(abs(axis(t)-base_axis(t)) for t in np.linspace(-.16,0.,321)))
    result["phi_range"] = [-4.,0.]
    result["entry_phi"] = entry
    result["incoming_shear_fraction"] = fraction(s0)
    result["bounce_shear_amplitude"] = s0
    points = np.linspace(-.49,0.,751)
    result["plot"] = {"phi":points.tolist(),"H":[float(sol(p)[0]) for p in points]}
    print(json.dumps(result,indent=2,allow_nan=False))


if __name__ == "__main__":
    main()
