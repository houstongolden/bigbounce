"""Re-fit the two-bath history with a portal turnover and visible entropy release."""

import argparse
import json
from math import exp, log, pi, sqrt
from pathlib import Path
import sys

import numpy as np
from scipy.integrate import solve_ivp
from scipy.interpolate import PchipInterpolator
from scipy.optimize import brentq
from scipy.special import kv

TRANSPORT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TRANSPORT / "projection"))
from late_thermal import (
    ACT_PLANCK_LB_SIDR_LIMIT, ACT_PLANCK_SIDR_LIMIT, DEGREES_U1, G_VISIBLE, M_GEV,
    PLANCK_REDUCED, delta_neff, source,
)
from solve import D, REFERENCE, REFERENCE_T, evolve, portal_kernel

TARGET_H = .02 * D * M_GEV
MASS_X = 1e7  # GeV, common mass of the extra visible bosonic states
FINAL_T = 1e5  # GeV, all extra species gone and all SM species relativistic
FRIEDMANN = 3 * PLANCK_REDUCED**2
RADIATION = pi**2 / 30

CASES = (
    ("massless_portal_control", 0., 0),
    ("turnover_8e8", 8e8, 0),
    ("turnover_1p8e9", 1.8e9, 0),
    ("turnover_plus_16", 8e8, 16),
    ("turnover_plus_24", 8e8, 24),
    ("turnover_plus_32", 8e8, 32),
    ("later_turnover_3e8", 3e8, 0),
    ("later_turnover_plus_16", 3e8, 16),
    ("later_turnover_plus_24", 3e8, 24),
    ("later_turnover_plus_32", 3e8, 32),
)


class VisibleEOS:
    """Equilibrium SM radiation plus a Bose gas at zero chemical potential."""

    def __init__(self, degrees, series, grid, *, maximum_temperature=4e9, masses=None):
        log_t = np.linspace(log(FINAL_T/5), log(maximum_temperature), grid)
        temp = np.exp(log_t)
        terms = np.arange(1, series+1)[:, None]
        if masses is None:
            populations = [(MASS_X, degrees)]
        else:
            if len(masses) != degrees:
                raise ValueError("Expected one mass per real bosonic degree")
            populations = [(mass, 1) for mass in masses]
        p_x, r_x = np.zeros_like(temp), np.zeros_like(temp)
        for mass, count in populations:
            mass_ratio = mass / temp
            argument = terms * mass_ratio
            prefactor = count * mass_ratio**2 / (2*pi*pi)
            partial_pressure = prefactor * np.sum(kv(2, argument)/terms**2, axis=0)
            p_x += partial_pressure
            r_x += (3*partial_pressure +
                    prefactor * mass_ratio * np.sum(kv(1, argument)/terms, axis=0))
        pressure = temp**4 * (RADIATION*G_VISIBLE/3 + p_x)
        density = temp**4 * (RADIATION*G_VISIBLE + r_x)
        ln_s = np.log((density + pressure) / temp)
        self.log_s = PchipInterpolator(log_t, ln_s)
        self.log_temp_from_s = PchipInterpolator(ln_s, log_t)
        self.log_rho = PchipInterpolator(log_t, np.log(density))
        self.log_temp_from_rho = PchipInterpolator(np.log(density), log_t)
        self.log_p = PchipInterpolator(log_t, np.log(pressure))


def exchange_coefficient(visible_degrees):
    hidden_fraction = DEGREES_U1 / (visible_degrees + DEGREES_U1)
    return (
        D * REFERENCE["decay_radiation_density_over_3Mp2m2"]
        * hidden_fraction * (1-hidden_fraction) * .8
        * FRIEDMANN * M_GEV**3
    )


def mixing_over_expansion(temperature, turnover, degrees, eos):
    log_t = log(temperature)
    reference_temp = REFERENCE_T*M_GEV
    g_visible = G_VISIBLE + degrees
    suppression = 1/(1+(turnover/temperature)**4)
    derivative = (
        exchange_coefficient(g_visible) * (temperature/reference_temp)**4
        * suppression * (9-4*suppression)/reference_temp
    )
    rho_v = exp(eos.log_rho(log_t))
    rho_h = RADIATION*DEGREES_U1*temperature**4
    cv = rho_v * eos.log_rho.derivative()(log_t) / temperature
    ch = 4*rho_h / temperature
    return derivative * (1/cv+1/ch) / sqrt((rho_v+rho_h)/FRIEDMANN)


def massless_portal_control(early):
    # Both equations of state are exactly radiation. With r_h/r_v > 1 the hidden
    # fraction approaches equilibrium from above, where F'(f) >= 5/(4*f_eq)
    # for F(f)=(f/f_eq)**(5/4)-((1-f)/(1-f_eq))**(5/4).
    ratio = early["final"]["fermion_to_visible_temperature"]
    assert ratio > 1
    density = FRIEDMANN * TARGET_H**2
    total_degrees = G_VISIBLE + DEGREES_U1
    eq_start = (density / (RADIATION*total_degrees))**.25
    fraction_eq = DEGREES_U1/total_degrees
    vis_start = (density / (RADIATION*(G_VISIBLE+DEGREES_U1*ratio**4)))**.25
    elapsed = log(eq_start/FINAL_T)
    depth = (
        (5/(4*fraction_eq)) * exchange_coefficient(G_VISIBLE)
        * (eq_start/(REFERENCE_T*M_GEV))**5 / (density*TARGET_H)
        * (exp(elapsed)-1)
    )
    assert depth > 1000
    return dict(
        elapsed_expansion=elapsed, hidden_to_visible_temperature=1.,
        delta_N_eff=delta_neff(G_VISIBLE), visible_start_temperature=vis_start,
        entropy_count_start=G_VISIBLE,
        visible_comoving_entropy_change=(eq_start/vis_start)**3-1,
        hidden_comoving_entropy_change=(eq_start/(ratio*vis_start))**3-1,
        analytical_relaxation_depth_lower_bound=depth,
    )


def entropy_history(early, turnover, degrees, eos, tolerance, *, energy_control=False, portal_current=None):
    """Evolve to a common radiation-density slice with independent state choices."""
    if turnover == 0 and degrees == 0 and portal_current is None:
        return massless_portal_control(early)

    g_initial = G_VISIBLE + degrees
    r_initial = early["final"]["fermion_to_visible_temperature"]
    assert early["final"]["curvaton_fraction"] < 1e-18
    reference_temp = REFERENCE_T * M_GEV
    turnover_ratio = turnover / reference_temp
    coefficient = exchange_coefficient(g_initial)
    rho_final = RADIATION * (G_VISIBLE + DEGREES_U1) * FINAL_T**4

    def current(tv, th):
        if portal_current is not None:
            return coefficient * portal_current(tv/reference_temp, th/reference_temp)
        return coefficient * (
            portal_kernel(tv/reference_temp, turnover_ratio)
            - portal_kernel(th/reference_temp, turnover_ratio)
        )

    def density_residual(temp):
        rho_h = RADIATION * DEGREES_U1 * (r_initial * temp)**4
        return exp(eos.log_rho(log(temp))) + rho_h - FRIEDMANN*TARGET_H**2

    temp_ideal = (
        FRIEDMANN*TARGET_H**2 / (RADIATION*(g_initial+DEGREES_U1*r_initial**4))
    )**.25
    tv0 = brentq(density_residual, .97*temp_ideal, 1.03*temp_ideal)
    th0 = r_initial * tv0
    rho_h0 = RADIATION*DEGREES_U1*th0**4
    sv0 = exp(eos.log_s(log(tv0)))
    sh0 = (4/3)*rho_h0/th0
    corrected_entropy_count = sv0 / ((4/3)*RADIATION*tv0**3)

    def thermal_state(n, y):
        if energy_control:
            rv, rh = np.exp(y)
            tv = exp(eos.log_temp_from_rho(y[0]))
            th = (rh/(RADIATION*DEGREES_U1))**.25
            return tv, th, rv, rh
        ln_sv = log(sv0) + y[0] - 3*n
        tv = exp(eos.log_temp_from_s(ln_sv))
        th = th0 * exp(y[1]/3-n)
        return tv, th, exp(eos.log_rho(log(tv))), RADIATION*DEGREES_U1*th**4

    def rhs(n, y):
        tv, th, rv, rh = thermal_state(n, y)
        h = sqrt((rv+rh)/FRIEDMANN)
        transfer = current(tv, th) / h
        if energy_control:
            return [-3*(1+exp(eos.log_p(log(tv)))/rv) - transfer/rv, -4+transfer/rh]
        # Entropy production from this reciprocal energy current is nonnegative.
        sv = sv0 * exp(y[0]-3*n)
        sh = (4/3)*rh/th
        return [-transfer/(tv*sv), transfer/(th*sh)]

    def terminal(n, y):
        _, _, rv, rh = thermal_state(n, y)
        return log((rv+rh)/rho_final)

    terminal.terminal = True
    terminal.direction = -1
    initial = [eos.log_rho(log(tv0)), log(rho_h0)] if energy_control else [0., 0.]
    solution = solve_ivp(
        rhs, (0, 12), initial, events=terminal, method="Radau",
        rtol=tolerance, atol=tolerance*.1, dense_output=True,
    )
    assert solution.success and len(solution.t_events[0]) == 1
    n_end = solution.t_events[0][0]
    tv, th, rv, rh = thermal_state(n_end, solution.y_events[0][0])
    return dict(
        elapsed_expansion=float(n_end), hidden_to_visible_temperature=float(th/tv),
        delta_N_eff=delta_neff(G_VISIBLE, th/tv), visible_start_temperature=tv0,
        entropy_count_start=corrected_entropy_count,
        visible_comoving_entropy_change=float(
            exp(eos.log_s(log(tv))+3*n_end)/sv0 - 1
        ),
        hidden_comoving_entropy_change=float((th/th0)**3 * exp(3*n_end)-1),
    )


def analyze(case, *, refine=False):
    name, turnover, degrees = case
    series, grid = (128, 4097) if refine else (64, 2049)
    tolerance = 5e-11 if refine else 3e-10
    settings = dict(
        exchange=1., fermion_degrees=DEGREES_U1, visible_degrees=G_VISIBLE+degrees,
        portal_turnover=turnover/(REFERENCE_T*M_GEV), tol=tolerance,
    )
    original = source("results.json")["gauge_boson_background"]
    reference_n = original["final"]["N"]
    refitted_y = brentq(
        lambda y: evolve(y, **settings)["final"]["N"] - reference_n, .70*original["y"],
        1.65*original["y"], xtol=1e-15,
    )
    main = evolve(refitted_y, **settings)
    eos = VisibleEOS(degrees, series, grid)
    late = entropy_history(main, turnover, degrees, eos, tolerance)
    control_delta = None
    if turnover > 0:
        control = entropy_history(main, turnover, degrees, eos, tolerance, energy_control=True)
        control_delta = control["delta_N_eff"]
        np.testing.assert_allclose(
            [late["elapsed_expansion"], late["delta_N_eff"]],
            [control["elapsed_expansion"], control_delta], rtol=0, atol=2e-7,
        )
    weighted_entropy = (
        late["visible_comoving_entropy_change"]*late["entropy_count_start"]
        + late["hidden_comoving_entropy_change"]*DEGREES_U1
        * main["final"]["fermion_to_visible_temperature"]**3
    )
    assert weighted_entropy >= -2e-8
    assert abs(main["final"]["N"] - reference_n) < 1e-8

    step = 1e-5 if refine else 2e-5
    epochs = []
    for i in (-2, -1, 1, 2):
        early = evolve(refitted_y, **settings, offset=i*step)
        later = entropy_history(early, turnover, degrees, eos, tolerance)
        epochs.append([
            early["final"]["N"] + later["elapsed_expansion"],
            3*log(later["hidden_to_visible_temperature"]),
        ])
    curvature, entropy = np.array([1, -8, 8, -1]) @ np.asarray(epochs) / (12*step)
    plasma = source("plasma-results.json")
    reference_gradient = plasma["large_scale_response"]
    observed_power = plasma["benchmark_flat_large_scale_As"]
    r_initial = main["final"]["fermion_to_visible_temperature"]
    g_at_start = late["entropy_count_start"]
    instantaneous = delta_neff(G_VISIBLE, r_initial*(G_VISIBLE/g_at_start)**(1/3))
    return dict(
        case=name, turnover_GeV=turnover, extra_visible_bosonic_degrees=degrees,
        refitted_y=refitted_y, end_temperature_ratio=r_initial,
        hidden_temperature_ratio_at_reference_decay=main["reference_decay"]["fermion_to_visible_temperature"],
        max_equilibrium_thermal_force_bound=max(
            main["early"]["max_thermal_force_bound"], main["late_max_thermal_force_bound"],
        ),
        final_density_match_error=main["final"]["N"]-reference_n,
        no_residual_exchange_delta_N_eff=instantaneous,
        late=late, energy_control_delta_N_eff=control_delta,
        mixing_over_expansion_at_readout=mixing_over_expansion(
            late["visible_start_temperature"], turnover, degrees, eos,
        ),
        mixing_over_expansion_at_extra_mass=mixing_over_expansion(
            MASS_X, turnover, degrees, eos,
        ),
        curvature_power_ratio_with_fixed_initial_power=(curvature/reference_gradient)**2,
        d_zeta_d_initial_entropy=curvature,
        d_hidden_visible_entropy_d_zeta=entropy/curvature,
        conditional_initial_rms_for_scalar_amplitude=sqrt(observed_power)/abs(curvature),
        below_ACT_Planck_limit=late["delta_N_eff"]<ACT_PLANCK_SIDR_LIMIT,
        below_ACT_Planck_lensing_BAO_limit=late["delta_N_eff"]<ACT_PLANCK_LB_SIDR_LIMIT,
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--case", type=int, choices=range(len(CASES)))
    parser.add_argument("--refine", action="store_true")
    args = parser.parse_args()
    output = analyze(CASES[args.case], refine=args.refine) if args.case is not None else [
        analyze(case, refine=args.refine) for case in CASES
    ]
    print(json.dumps(output, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
