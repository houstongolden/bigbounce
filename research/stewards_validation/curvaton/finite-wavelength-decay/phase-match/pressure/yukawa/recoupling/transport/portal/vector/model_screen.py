"""Leading rate screens for a concrete visible entropy sector."""

import json
from math import pi, sqrt

from vector_portal import DEGREES_U1, G_V_SQUARED, G_VISIBLE, VISIBLE_EXTRA
from turnover import PLANCK_REDUCED
from symmetry import ThermalPhase


def radial_candidate(crossing_temperature=1e10):
    phase = ThermalPhase(3e8, crossing_temperature)
    vev = phase.vacuum_mass/sqrt(G_V_SQUARED)
    quartic = phase.quartic()
    radial_mass = sqrt(2*quartic)*vev
    higgs_portal = 1e-5
    effective_trilinear = higgs_portal*vev
    width = effective_trilinear**2/(8*pi*radial_mass)
    h_mass = sqrt(pi*pi*(G_VISIBLE+VISIBLE_EXTRA+DEGREES_U1)/90)*radial_mass**2/PLANCK_REDUCED
    higgs_thermal = higgs_portal/6
    inherent_thermal = quartic/3+G_V_SQUARED/4
    return dict(
        temperature_curvature_zero_without_Higgs_portal_GeV=crossing_temperature,
        symmetry_breaking_quartic=quartic, radial_scalar_vacuum_mass_GeV=radial_mass,
        radial_to_two_on_shell_vectors_open=radial_mass>2*phase.vacuum_mass,
        benchmark_Higgs_portal_quartic=higgs_portal,
        radial_vacuum_width_to_Higgs_GeV=width, radiation_H_at_radial_mass_GeV=h_mass,
        vacuum_width_over_H_at_radial_mass=width/h_mass,
        relative_addition_to_thermal_curvature=higgs_thermal/inherent_thermal,
    )


def screen():
    mass_min, mass_max = 8e6, 12e6
    quartic = .1
    trilinear_GeV = 1e3
    degrees = G_VISIBLE + VISIBLE_EXTRA + DEGREES_U1
    hubble_coefficient = sqrt(pi*pi*degrees/90)/PLANCK_REDUCED
    # Four Higgs real components, identical initial and final pairs, MB statistics.
    # Gamma_chemical = 4 gamma_equilibrium / n_S for pair equilibration.
    chemical_coeff = quartic**2/(32*pi**3)
    gamma_vacuum = lambda mass: trilinear_GeV**2/(8*pi*mass)
    masses = (mass_min, mass_max)
    vector_mass = 3e8
    symmetry_vev = vector_mass/sqrt(G_V_SQUARED)
    # One charge-one equilibrium complex scalar, the leading high-T mass.
    # The quartic part of its thermal coefficient is lambda_phi/3.
    return dict(
        assumptions=dict(
            visible_singlets=VISIBLE_EXTRA, mass_min_GeV=mass_min, mass_max_GeV=mass_max,
            higgs_quartic=quartic, higgs_trilinear_GeV=trilinear_GeV,
        ),
        chemical_equilibration_GeV_MB_highT=chemical_coeff/hubble_coefficient,
        chemical_rate_over_H_at_1e11_GeV=chemical_coeff/(hubble_coefficient*1e11),
        singlet_vacuum_widths_GeV=[gamma_vacuum(mass) for mass in masses],
        vacuum_decay_over_H_at_own_mass=[
            gamma_vacuum(mass)/(hubble_coefficient*mass**2) for mass in masses
        ],
        minimum_level_spacing_GeV=(mass_max-mass_min)/(VISIBLE_EXTRA-1),
        equilibrium_charge_one_breaking_vev_GeV=symmetry_vev,
        leading_highT_scalar_mass_curvature_zero_upper_GeV=sqrt(3)*symmetry_vev,
    )


if __name__ == "__main__":
    print(json.dumps({**screen(), "radial_candidate":radial_candidate()}, indent=2, allow_nan=False))
