"""Compare the equilibrium thermal force and on-shell Yukawa decay budget."""
import json
from pathlib import Path
import sys

import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq
from scipy.special import expit

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from evolve import D, early, evolve
from match import R, phase
from benchmark import units

MASS = units["m_tB"] / units["MtB"]
SIGMA = phase["initial"][0]
VACUUM_Y = np.sqrt(8*np.pi*D)


def temperature(rad, g):
    return (90 * rad / (np.pi**2 * g))**.25 / np.sqrt(MASS)


def thermal_derivatives(z):
    def force(x):
        energy = np.hypot(x,z)
        return x*x * expit(-energy) / energy

    def correction(x):
        energy = np.hypot(x,z)
        f = expit(-energy)
        return x*x * (f/energy**3 + f*(1-f)/energy**2)

    reduced_force = 2/np.pi**2 * quad(force,0,60,epsabs=2e-13)[0]
    hessian = reduced_force if z == 0 else reduced_force - (
        2*z*z/np.pi**2 * quad(correction,0,60,epsabs=2e-13)[0]
    )
    return reduced_force, hessian


def free_energy(z):
    def integrand(x):
        return x*x * np.log1p(np.exp(-np.hypot(x,z)))

    return -2/np.pi**2 * quad(integrand,0,60,epsabs=2e-13)[0]


def onset(y, t):
    z = y*SIGMA / (MASS*t)
    force, curvature = thermal_derivatives(z)
    exact = (y*t)**2 * force
    energy_curvature = (y*t)**2 * curvature
    return dict(y=float(y), fermion_mass_over_temperature=float(z),
                fermion_mass_over_vacuum_curvaton_mass=float(y*SIGMA/MASS),
                thermal_force_over_vacuum=float(exact),
                thermal_hessian_over_vacuum=float(energy_curvature),
                hessian_at_zero_over_vacuum=float((y*t)**2/6))


def main():
    sol, _ = early(0., 2e-10)
    run = evolve(0., sol, 200, 1e-9, window=True)
    c, r = np.exp(run.y_events[0][0][:2])
    # In the averaged quadratic solution, c = (peak sigma/M)^2/6.
    peak = np.sqrt(6*c)
    results = []
    np.testing.assert_allclose(thermal_derivatives(0), [1/6,1/6], rtol=1e-12)
    for g in (106.75,10.75,110.25):
        start = temperature(R,g)
        decay = temperature(r,g)
        cold = onset(VACUUM_Y,start)
        pauli = np.tanh(1/(4*decay))
        pauli_y = VACUUM_Y/np.sqrt(pauli)
        z = cold["fermion_mass_over_temperature"]
        eps = 1e-3
        fm2,fm1,f0,fp1,fp2 = [free_energy(z + j*eps) for j in (-2,-1,0,1,2)]
        fd1 = (fm2-8*fm1+8*fp1-fp2)/(12*eps*z)
        fd2 = (-fm2+16*fm1-30*f0+16*fp1-fp2)/(12*eps**2)
        independent_error = np.max(abs(np.array([fd1,fd2])-thermal_derivatives(z)))
        assert independent_error < 2e-8

        # Take the weak-coupling limit connected continuously to y=0.
        budget_y = brentq(lambda y:onset(y,start)["thermal_force_over_vacuum"]-.1,
                          0,VACUUM_Y,xtol=1e-16)
        width_fraction = (budget_y/VACUUM_Y)**2
        # The force kernel decreases with z, while the y² prefactor increases.
        largest_z = pauli_y*SIGMA/(MASS*start)
        force_lower_bound = (VACUUM_Y*start)**2 * thermal_derivatives(largest_z)[0]
        assert force_lower_bound > .1
        # Allow a colder early fermion bath to identify a target for delayed equilibration.
        cool_ratio = brentq(lambda theta:onset(pauli_y,start*theta)["thermal_force_over_vacuum"]-.1,
                            .01,1.,xtol=1e-13)
        decay_fermion_to_mass = pauli_y*peak/MASS
        finite_mass_suppression = max(0,1-4*decay_fermion_to_mass**2)**1.5
        results.append(dict(g_rho=g,T_over_m_onset=float(start),T_over_m_decay=float(decay),
            vacuum_width_coupling=cold,pauli_matched_coupling=onset(pauli_y,start),
            force_lower_bound_on_vacuum_to_pauli_matched_interval=float(force_lower_bound),
            max_early_fermion_temperature_over_reference_at_pauli_matched_y=cool_ratio,
            pauli_width_fraction_at_decay=float(pauli),
            decay_fermion_mass_over_m_at_oscillation_peak=float(decay_fermion_to_mass),
            decay_width_phase_space_at_peak=float(finite_mass_suppression),
            weak_onset_budget_y=budget_y,vacuum_width_fraction_at_budget=float(width_fraction),
            pauli_width_fraction_at_budget=float(width_fraction*pauli),
            free_energy_derivative_absolute_discrepancy=float(independent_error)))
    print(json.dumps(dict(m_over_reduced_planck=MASS,reference_width_over_m=D,
                          initial_sigma_over_reduced_planck=SIGMA,
                          decay_radiation_density_over_3Mp2m2=float(r),
                          decay_peak_sigma_over_reduced_planck=float(peak),
                          diagnostics=results),indent=2,allow_nan=False))


if __name__ == "__main__":
    main()
