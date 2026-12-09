"""Local frequency hierarchy and isolated P(X) unitarity on the sheared cubic branch."""
import json
import math

import numpy as np
from scipy.optimize import brentq, minimize_scalar

from axial_dhost import BETA, COEFFICIENTS, GAMMA, density, integrate, matter, rhs
from oblique_dhost import directions, frame, material, principal
from regular_axial import background

ANGLES = (0., 15., 30., 45., 60., 75., 90.)
NAMES = ("even_lower", "even_upper", "odd_tensor")


def scalar_coefficients(phi, state):
    _, y, _, *_ = state
    g = matter(phi)[0]
    x = y*y/2
    px = 1-g+2*BETA*x
    kinetic = px+4*BETA*x
    return px, kinetic, x


def frozen_scales(phi, state):
    """Operator masses, plus a true l=2 threshold in the fixed-metric P(X) truncation."""
    _, y, _, *_ = state
    px, z, x = scalar_coefficients(phi, state)
    assert z > 0
    fx = 3*COEFFICIENTS["x3"][1]*x*x
    operator = {
        "P3": math.sqrt(z**1.5/abs(BETA*y)),
        "P4": (4*z*z/BETA)**.25,
        "braiding3_frozen_P_kinetic": (2*z**1.5/abs(GAMMA))**(1/3),
        "explicit_delta_F_tensor_gradient_term": math.sqrt(2*math.sqrt(z)/abs(fx*y)),
    }
    if px > 0:
        speed = math.sqrt(px/z)
        # Identical scalars: rescale the 1/(32 pi) projection by 1/(2 c^3).
        momentum = (30*math.pi*speed**3*z*z/BETA)**.25
        energy = speed*momentum
    else:
        speed, momentum, energy = None, None, None
    return {"P_X":px, "Z":z, "P_X_sector_speed":speed,
            "P_X_sector_l2_momentum_tree_threshold":momentum,
            "P_X_sector_l2_single_particle_energy_tree_threshold":energy,
            "operator_masses":operator}


def curvature_scale(phi, state):
    h, y, shear, *_ = state
    dh, _, ds = rhs(phi, h, y, shear)
    rates = np.array([h-shear, h-shear, h+2*shear])
    rates_dot = np.array([dh-ds, dh-ds, dh+2*ds])
    contractions = sum((rates[i]*rates[j])**2 for i,j in ((0,1),(0,2),(1,2)))
    kretschmann = 4*(sum((rates_dot+rates**2)**2)+contractions)
    return kretschmann**.25


def frequency_squared_matrix(phi, sol, wave):
    state = sol(phi)
    h, y, shear, *_ = state
    n, k2 = wave(phi)
    basis, H, l, v = frame(h, shear, n)
    _, he, hf = np.diag(basis @ H @ basis.T)
    transverse, delta = (he+hf)/2, (he-hf)/2
    dh, dy, ds = rhs(phi, h, y, shear)
    ldot = dh+(3*n[2]**2-1)*ds-2*v*v
    b = GAMMA*y**3
    D = transverse-b/2
    Ddot = (3*dh-ldot-3*GAMMA*y*y*dy)/2
    _, _, scalar, F, G, fx, fxx = material(phi, y, COEFFICIENTS["x3"])
    C = scalar+3*h*b+.75*b*b
    Gdot = -(fx+y*y*fxx)*y*dy
    L = (l*G+Gdot)*D-G*Ddot-F*D*D
    return k2*np.array([[(L+(F-2*G)*delta*delta)/C, (F-G)*delta/math.sqrt(C), 0.],
                        [(F-G)*delta/math.sqrt(C), F, 0.], [0., 0., F]])


def derivative(fun, x, dx):
    return (-fun(x+2*dx)+8*fun(x+dx)-8*fun(x-dx)+fun(x-2*dx))/(12*dx)


def local_screen(sol, axis, entry, exit_, count, step):
    points = np.linspace(entry, exit_, count)
    out = []
    threshold = {}
    for angle in ANGLES:
        wave = directions(sol, axis, entry, 1., math.radians(angle))
        prediction = lambda phi: frequency_squared_matrix(phi, sol, wave)

        def local(phi):
            omega2 = prediction(phi)
            even, eigenvectors = np.linalg.eigh(omega2[:2,:2])
            vectors = np.eye(3)
            vectors[:2,:2] = eigenvectors
            frequencies = np.sqrt(np.r_[even, omega2[2,2]])
            assert np.all(frequencies > 0)
            derivative_matrix = sol(phi)[1]*(vectors.T @ derivative(prediction, phi, step) @ vectors)
            fractional_drift = abs(np.diag(derivative_matrix))/(2*frequencies**3)
            scaled_derivative = derivative_matrix/np.outer(frequencies, frequencies)
            envelope = np.linalg.norm(scaled_derivative,2)/(2*np.min(frequencies))
            curve_ratio = curvature_scale(phi,sol(phi))/min(frequencies)
            return frequencies, fractional_drift, envelope, curve_ratio

        for phi in (entry,(entry+exit_)/2,exit_):
            n,k2 = wave(phi)
            _,_,even,odd = principal(phi,sol(phi),n,COEFFICIENTS["x3"])
            np.testing.assert_allclose(local(phi)[0]**2, k2*np.r_[even,odd],rtol=1e-12)

        entry_omega, entry_drift, _, _ = local(entry)
        exit_omega, exit_drift, _, _ = local(exit_)
        scans = np.array([local(p)[2:] for p in points])
        maxima = []
        for j in (0,1):
            values = scans[:,j]
            peaks = np.flatnonzero((values[1:-1]>=values[:-2])&(values[1:-1]>=values[2:]))+1
            candidates = [(values[0],points[0]),(values[-1],points[-1])]
            for i in peaks:
                fit = minimize_scalar(lambda p:-local(p)[j+2],bounds=(points[i-1],points[i+1]),
                                      method="bounded",options={"xatol":1e-12})
                candidates.append((-fit.fun,fit.x))
            maxima.append(max(candidates))
        (max_drift, drift_at), (max_curve, curve_at) = maxima
        screens = {
            "angle_deg":angle, "entry_omega_at_ratio_half":(entry_omega/2).tolist(),
            "exit_omega_at_ratio_half":(exit_omega/2).tolist(),
            "entry_freq_over_entry_abs_H_at_ratio_half":(entry_omega/(2*abs(sol(entry)[0]))).tolist(),
            "entry_drift_at_ratio_half":(2*entry_drift).tolist(),
            "exit_drift_at_ratio_half":(2*exit_drift).tolist(),
            "peak_drift_envelope_at_ratio_half":float(2*max_drift),
            "peak_drift_phi":float(drift_at),
            "max_curvature_over_frequency_at_ratio_half":float(2*max_curve),
            "peak_curvature_ratio_phi":float(curve_at),
            "entry_ratio_for_drift_envelope_0p1":float(10*max_drift),
            "entry_ratio_for_curvature_over_frequency_0p1":float(10*max_curve),
        }
        threshold[angle] = max(screens["entry_ratio_for_drift_envelope_0p1"],
                               screens["entry_ratio_for_curvature_over_frequency_0p1"])
        out.append(screens)
    return out, threshold


def check_partial_wave():
    mu, weight = np.polynomial.legendre.leggauss(12)
    p2 = (3*mu*mu-1)/2
    for c in (.07,.32,.6,1.):
        k, Z = .13, .24
        energy = c*k
        lam = BETA/(4*Z*Z)
        amplitude = 8*lam*((energy*energy+k*k)**2 + (-energy*energy+k*k*mu)**2
                                                    + (-energy*energy-k*k*mu)**2)
        projected = np.sum(p2*weight*amplitude)/(64*math.pi*c**3)
        expected = BETA*k**4/(60*math.pi*c**3*Z**2)
        assert math.isclose(projected, expected, rel_tol=4e-13)
        threshold = (30*math.pi*c**3*Z**2/BETA)**.25
        assert math.isclose(BETA*threshold**4/(60*math.pi*c**3*Z**2), .5, rel_tol=3e-15)


def main():
    entry = brentq(lambda p:matter(p)[0]-1,-.12,0.)
    exit_ = brentq(lambda p:matter(p)[0]-1,0.,.16)
    def incoming(s0):
        h,y,s,*_ = integrate(s0,rtol=5e-13)(entry)
        return 3*s*s/density(entry,h,y)
    shear = brentq(lambda s:incoming(s)-.01,0.,1e-5,xtol=5e-17)
    sol, axis = background(shear,5e-13)
    screen, threshold = local_screen(sol, axis, entry, exit_, 801, 2e-6)
    refined, refined_threshold = local_screen(sol, axis, entry, exit_, 1601, 1e-6)
    drift = max(abs(threshold[a]/refined_threshold[a]-1) for a in ANGLES)
    assert drift < 0.01, drift
    points = np.linspace(entry, exit_, 2201)
    values = np.array([scalar_coefficients(phi, sol(phi))[:2] for phi in points])
    roots = [brentq(lambda p:scalar_coefficients(p,sol(p))[0],lo,hi)
             for lo,hi,a,b in zip(points[:-1],points[1:],values[:-1,0],values[1:,0],strict=True)
             if a*b<0.]
    assert len(roots)==2 and np.min(values[:,1])>0
    scales = [frozen_scales(p,sol(p)) for p in points]
    labels = scales[0]["operator_masses"].keys()
    min_operator = {label:min(s["operator_masses"][label] for s in scales) for label in labels}
    d_phases = []
    for angle in (0.,45.,90.):
        wave = directions(sol,axis,entry,1.,math.radians(angle))
        root = brentq(lambda phi:principal(phi,sol(phi),wave(phi)[0],COEFFICIENTS["x3"])[0],entry,exit_)
        d_phases.append({"angle_deg":angle,"phi":root,**frozen_scales(root,sol(root))})
    peak_curvature = minimize_scalar(lambda p:-curvature_scale(p,sol(p)),bounds=(entry,exit_),method="bounded")
    check_partial_wave()
    summary = {
        "entry_phi":entry,"exit_phi":exit_,"entry_H":float(sol(entry)[0]),"exit_H":float(sol(exit_)[0]),
        "sequence_of_modes":NAMES,"incoming_shear_fraction":incoming(shear),
        "frozen_P_X_gradient_negative_phi_interval":roots,
        "minimum_frozen_Z_sampled":float(np.min(values[:,1])),
        "peak_kretschmann_quarter_power":float(-peak_curvature.fun),
        "entry_frozen_diagnostics":frozen_scales(entry,sol(entry)),
        "volume_bounce_frozen_diagnostics":frozen_scales(0.,sol(0.)),
        "exit_frozen_diagnostics":frozen_scales(exit_,sol(exit_)),
        "sampled_minimum_operator_mass":min_operator,
        "direction_dependent_constraint_zero":d_phases,
        "sampled_quadratic_screen":refined,
        "threshold_resolution_max_relative_change":float(drift),
    }
    print(json.dumps(summary, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
