"""Ilyas et al. Case 1 plus a Bianchi I axial principal-action screen."""
import json
import math

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq, minimize_scalar

BETA, GAMMA = 5., .003
COEFFICIENTS = {"bare": (0., 0.), "x2": (5000., 0.), "x3": (0., 2e6), "mixed": (300., 6e5)}
PHI_RANGE = (-.16, .16)


def profile(phi, c, left, right):
    expansion, contraction = math.exp(left*phi), math.exp(right*phi)
    return c/(expansion+contraction), -c*(left*expansion+right*contraction)/(expansion+contraction)**2


def matter(phi, g_sign=1):
    g, gp = profile(phi, g_sign*2.2, -math.sqrt(200), math.sqrt(200)/2)
    v, vp = profile(phi, -2e-8, -math.sqrt(20), 100*math.sqrt(20))
    return g, gp, v, vp


def rhs(phi, h, y, s, g_sign=1):
    g, gp, v, vp = matter(phi,g_sign)
    ray = (1-g)*y*y/2 + BETA*y**4/4 - v + 3*h*h + 3*s*s
    k = 1-g + 6*GAMMA*h*y + 3*BETA*y*y
    field = (3*(1-g)*h + 9*GAMMA*h*h*y - gp*y/2 + 3*BETA*h*y*y)*y + vp
    dy = (1.5*GAMMA*y*y*ray-field)/(k+1.5*GAMMA**2*y**4)
    dh = (GAMMA*y*y*dy-ray)/2
    return dh, dy, -3*h*s


def integrate(s0, rtol=2e-11):
    g, _, v, _ = matter(0)
    b = (1-g)/2
    a = 3*BETA/4
    discriminant = b*b-4*a*(v+3*s0*s0)
    if discriminant <= 0:
        raise ValueError("bounce constraint has no real field velocity")
    y0 = math.sqrt((-b+math.sqrt(discriminant))/(2*a))
    initial = (0., y0, s0, 0., 0.)

    def flow(phi, state):
        h, y, s, _, _ = state
        if y <= 0:
            raise ValueError("field clock must be monotone")
        return np.array((*rhs(phi,h,y,s), 1., h))/y

    parts = [solve_ivp(flow, (0., end), initial, rtol=rtol,
                       atol=(1e-14,1e-13,1e-15,1e-13,1e-13), dense_output=True,
                       method="DOP853") for end in PHI_RANGE]
    if not all(part.success for part in parts):
        raise RuntimeError("background integration failed")
    return lambda phi: parts[int(phi>=0)].sol(phi)


def density(phi,h,y):
    g, _, v, _ = matter(phi)
    return (1-g)*y*y/2+3*BETA*y**4/4+3*GAMMA*h*y**3+v


def coefficients(phi,state,poly):
    h,y,s,_,_ = state
    hp,hl = h-s,h+2*s
    dh,dy,ds = rhs(phi,h,y,s)
    x = y*y/2
    u,v = poly
    f = u*x*x+v*x**3
    fx = 2*u*x+3*v*x*x
    fxx = 2*u+6*v*x
    ft = 1+f
    b = ft-2*x*fx
    bdot = -(fx+2*x*fxx)*y*dy
    d = 2*hp-GAMMA*y**3
    ddot = 2*(dh-ds)-3*GAMMA*y*y*dy
    g, _, _, _ = matter(phi)
    px = 1-g+2*BETA*x
    sigma = x*px+4*BETA*x*x-(hp*hp+2*hp*hl)+6*GAMMA*h*y**3
    kinetic = -d*d+4*(hp+hl-GAMMA*y**3)*d+4*sigma
    gradient = 2*((2*hp-hl)*b+bdot)*d-2*b*ddot+4*b*(hl-hp)*d-ft*d*d
    b_kgb = GAMMA*y**3
    independent_kinetic = 4*(x*px+4*BETA*x*x+3*h*b_kgb+.75*b_kgb*b_kgb)
    independent_gradient = 2*(hl*b+bdot)*d-2*b*ddot-ft*d*d
    assert math.isclose(kinetic, independent_kinetic, abs_tol=1e-15)
    assert math.isclose(gradient, independent_gradient, abs_tol=1e-15)
    if s == 0:
        pol_kinetic = 3*d*d+2*y*y*px+4*BETA*y**4-12*h*h+24*h*GAMMA*y**3
        pol_gradient = 2*(h*b+bdot)*d-2*b*ddot-ft*d*d
        assert math.isclose(kinetic, pol_kinetic, abs_tol=1e-15)
        assert math.isclose(gradient, pol_gradient, abs_tol=1e-15)
    return d,kinetic,gradient,ft


def summarize(sol):
    grid = np.linspace(*PHI_RANGE, 2401)
    by_phi = {}
    relative_residual = 0.
    for phi in grid:
        state = sol(phi)
        h,y,s,_,_ = state
        rho = density(phi,h,y)
        g, _, potential, _ = matter(phi)
        scale = 3*h*h+abs((1-g)*y*y/2)+3*BETA*y**4/4+abs(3*GAMMA*h*y**3)+abs(potential)+3*s*s
        relative_residual = max(relative_residual, abs(3*h*h-rho-3*s*s)/scale)
        by_phi[phi] = state
    assert relative_residual < 4e-7
    result = {}
    for label, poly in COEFFICIENTS.items():
        v = np.array([coefficients(phi,state,poly) for phi,state in by_phi.items()])
        assert (v[:,1]>0).all()
        speeds = v[:,2]/v[:,1]
        def speed_at(p):
            _, ak, gr, _ = coefficients(p, sol(p), poly)
            return gr/ak
        candidates = [(speeds[0], grid[0]),(speeds[-1],grid[-1])]
        for i in np.flatnonzero((speeds[1:-1] <= speeds[:-2]) & (speeds[1:-1] <= speeds[2:]))+1:
            fit = minimize_scalar(speed_at, bounds=(grid[i-1],grid[i+1]), method="bounded",
                                  options={"xatol":1e-11})
            candidates.append((fit.fun,fit.x))
        c_min, phi_min = min(candidates)

        crosses = [brentq(lambda p: coefficients(p,sol(p),poly)[0], lo,hi)
                   for lo,hi,d0,d1 in zip(grid[:-1],grid[1:],v[:-1,0],v[1:,0],strict=True)
                   if d0*d1<0]
        result[label] = {
            "minimum_A_times_d_squared": float(np.min(v[:,1])),
            "minimum_axis_scalar_speed_squared":float(c_min),
            "phi_at_minimum":float(phi_min),
            "kinetic_and_gradient_numerators_at_pole":[
                list(coefficients(p,sol(p),poly)[1:3]) for p in crosses],
            "plot_axis_scalar_speed_squared":speeds[::12].tolist(),
            "plot_tensor_speed_squared":v[::12,3].tolist(),
            "tensor_speed_squared_min_max":[float(np.min(v[:,3])),float(np.max(v[:,3]))],
            "unitary_constraint_poles_phi": crosses,
        }
    base_gradient = np.array([coefficients(p,state,COEFFICIENTS["bare"])[2]
                              for p,state in by_phi.items()])
    thresholds = {}
    for label, poly in COEFFICIENTS.items():
        if label=="bare":
            continue
        def threshold(p):
            state = sol(p)
            g0 = coefficients(p,state,COEFFICIENTS["bare"])[2]
            return -g0/(coefficients(p,state,poly)[2]-g0)
        gradient = np.array([coefficients(p,state,poly)[2] for p,state in by_phi.items()])
        delta = gradient-base_gradient
        active = (delta>0)&(base_gradient<0)
        assert active.any() and not np.any((delta<=0)&(base_gradient<0))
        lower = np.zeros(len(grid))
        lower[active] = -base_gradient[active]/delta[active]
        idx = int(np.argmax(lower))
        fit = minimize_scalar(lambda p:-threshold(p), bounds=(grid[idx-1],grid[idx+1]),
                              method="bounded",options={"xatol":1e-11})
        damp = (delta<0)&(base_gradient>0)
        upper = float(np.min(-base_gradient[damp]/delta[damp])) if damp.any() else None
        thresholds[label] = {"approximate_lower_multiplier":float(-fit.fun),
                             "sampled_upper_multiplier":upper,"limiting_phi":float(fit.x)}
    return {"relative_friedmann_residual":relative_residual,"candidates":result,
            "estimated_stability_multipliers":thresholds,
            "plot_phi":grid[::12].tolist()}


def main():
    gate = brentq(lambda p:matter(p)[0]-1, -.12, 0.)
    base = integrate(0.)
    def incoming(s0):
        h,y,s,_,_ = integrate(s0)(gate)
        return 3*s*s/density(gate,h,y)
    # The admissible neighborhood of the isotropic higher-velocity root.
    sb = brentq(lambda s: incoming(s)-.01, 0., 1e-5, xtol=5e-17)
    assert abs(incoming(sb)-.01)<1e-9
    sheared = integrate(sb)
    fine = summarize(integrate(sb, rtol=5e-13))
    measures = summarize(sheared)
    for label in COEFFICIENTS:
        key = "minimum_axis_scalar_speed_squared"
        assert abs(fine["candidates"][label][key]-measures["candidates"][label][key]) < 2e-6
    # Eq. (3.2) in the 2020 preprint prints -g; the cited 2012
    # antecedent uses +g. Examine both signs on the declared H=0 slice.
    literal_g, _, v0, _ = matter(0,-1)
    b = (1-literal_g)/2
    y_literal = math.sqrt(-2*v0/(b+math.sqrt(b*b-3*BETA*v0)))
    dh_literal = rhs(0,0,y_literal,0,-1)[0]
    dh_reconstructed = rhs(0,*base(0)[:3])[0]
    assert dh_literal<0<dh_reconstructed
    audit = {"g_at_phi_zero_as_printed":literal_g,
             "literal_sign_Hdot_at_phi_zero_H_zero":dh_literal,
             "positive_sign_Hdot_at_phi_zero_H_zero":dh_reconstructed}
    print(json.dumps({"phi_range": PHI_RANGE,"incoming_phi_at_g_equal_1":gate,
                      "incoming_shear_to_density":incoming(sb),"bounce_shear_amplitude":sb,
                      "sign_convention_control":audit,"isotropic":summarize(base),"axial_at_incoming_one_percent":measures,
                      "refined_axial":fine}, indent=2, allow_nan=False))


if __name__=="__main__":
    main()
