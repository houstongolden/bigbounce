"""Conditional isolated-bath continuation and dark-radiation consistency test."""

import json
from math import exp, log, log10, pi, sqrt
from pathlib import Path
import sys

import numpy as np
from scipy.integrate import quad, simpson
from scipy.optimize import brentq

TRANSPORT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(TRANSPORT))

from kinetic import A, D, DEGREES_U1, G_VISIBLE
from plasma import M_GEV, RIGHT_HANDED_FRACTION, visible_shear
from solve import evolve

C = 299792458.0
HBAR = 6.582119569e-25  # GeV s
K_B = 8.617333262e-14  # GeV/K
MPC = 3.0856775814913673e22  # m
PLANCK_REDUCED = 2.435e18  # GeV
T_CMB = 2.72548 * K_B
G_S_NOW = 43 / 11
G_S_NEUTRINO_DECOUPLING = 10.75
T_LIMIT = 1e5  # GeV, above the electroweak crossover
T_EW = 160.0  # GeV, secondary endpoint
PIVOT = 0.05  # Mpc^-1
ACT_PLANCK_SIDR_LIMIT = 0.114
ACT_PLANCK_LB_SIDR_LIMIT = 0.134


def source(name):
    return json.loads((TRANSPORT / name).read_text())


def scale_factor(temperature, visible_entropy_count):
    return T_CMB / temperature * (G_S_NOW / visible_entropy_count)**(1 / 3)


def delta_neff(visible_entropy_count, hidden_to_visible=1.0):
    dilution = (G_S_NEUTRINO_DECOUPLING / visible_entropy_count)**(1 / 3)
    return (4 / 7) * DEGREES_U1 * (hidden_to_visible * dilution)**4


def primordial_entropy(fit, large_scale_response):
    def derivative(step, tolerance):
        samples = [
            evolve(
                fit["y"], fit["exchange"], offset=i*step, tol=tolerance,
                fermion_degrees=DEGREES_U1,
            )["final"] for i in (-2, -1, 1, 2)
        ]
        expansion = np.array([row["N"] for row in samples])
        ratio = np.array([row["fermion_to_visible_temperature"] for row in samples])
        hidden = np.array([row["fermion_fraction"] for row in samples])
        visible = 1 - hidden - np.array([row["curvaton_fraction"] for row in samples])
        weights = np.array([1, -8, 8, -1]) / (12 * step)
        entropy = weights @ (3 * np.log(ratio))
        independent = weights @ (.75 * np.log(hidden / visible))
        np.testing.assert_allclose(entropy, independent, rtol=2e-6, atol=1e-9)
        return np.array([weights @ expansion, entropy])

    reference = derivative(2e-5, 3e-11)
    fine = derivative(1e-5, 1e-11)
    np.testing.assert_allclose(reference, fine, rtol=5e-3, atol=1e-7)
    np.testing.assert_allclose(fine[0], large_scale_response, rtol=5e-4, atol=0)
    ratio = fine[1] / fine[0]
    return dict(
        d_zeta_d_initial_entropy=float(fine[0]),
        d_hidden_visible_entropy_d_initial_entropy=float(fine[1]),
        hidden_visible_entropy_per_zeta=float(ratio),
        relative_power_for_one_primordial_source=float(ratio**2),
        coarse_d_hidden_visible_entropy_d_initial_entropy=float(reference[1]),
    )


def main():
    background = source("results.json")
    plasma = source("plasma-results.json")
    noise = source("active-noise-results.json")
    terminal = background["gauge_boson_background"]["final"]
    diagnostics = [mode["epochs"][-1] for mode in background["gauge_diagnostics"]]
    t_end = plasma["rates"]["epochs"][-1]["visible_temperature_GeV"]
    ratio = terminal["fermion_to_visible_temperature"]
    np.testing.assert_allclose(
        ratio, plasma["rates"]["epochs"][-1]["hidden_temperature_over_m"] * M_GEV / t_end,
        rtol=1e-10, atol=0,
    )
    g_energy = G_VISIBLE + DEGREES_U1 * ratio**4
    expansion = sqrt(pi**2 * g_energy / 90) / PLANCK_REDUCED
    h_end = expansion * t_end**2
    np.testing.assert_allclose(h_end, .02 * D * M_GEV, rtol=1e-8, atol=0)
    portal = np.array([
        row["heat_relaxation_over_acoustic_frequency"] * row["k_over_aH"] / sqrt(3)
        for row in diagnostics
    ])
    np.testing.assert_allclose(portal, portal[0], rtol=1e-11, atol=0)
    a_end = scale_factor(t_end, G_VISIBLE)

    modes = []
    for source_mode, terminal_mode, stochastic, initial_rms in zip(
        plasma["rows"], diagnostics, noise["rows"],
        plasma["phase_averaged_deterministic_visible_X_rms"], strict=True,
    ):
        q = source_mode["q"]
        np.testing.assert_equal(q, stochastic["q"])
        k_end = M_GEV * q * exp(-terminal["N"]) / A
        k_over_t = k_end / t_end
        np.testing.assert_allclose(
            k_over_t, terminal_mode["k_over_aT_visible"], rtol=1e-10, atol=0,
        )
        k_today = a_end * k_end * MPC / (HBAR * C)
        f_today = a_end * k_end / (2 * pi * HBAR)
        np.testing.assert_allclose(f_today, C * k_today / (2 * pi * MPC), rtol=1e-14)
        prefactor = (2 / 3) * k_over_t**2 / expansion

        def depth(temperature):
            integral = quad(
                lambda log_t: visible_shear(exp(log_t) / M_GEV) * exp(-log_t),
                log(temperature), log(t_end), epsabs=1e-19, epsrel=1e-10,
            )[0]
            return prefactor * integral

        # Direct quadrature in u = 1/T is independent of the logarithmic path.
        for cutoff in (T_LIMIT, 1e4, T_EW):
            values = np.linspace(1 / t_end, 1 / cutoff, 16385)
            viscosities = [visible_shear(1 / (value * M_GEV)) for value in values]
            check = prefactor * simpson(viscosities, x=values)
            np.testing.assert_allclose(depth(cutoff), check, rtol=8e-6, atol=0)
        constant = visible_shear(t_end / M_GEV)
        constant_integral = quad(
            lambda log_t: constant * exp(-log_t), log(T_LIMIT), log(t_end),
            epsabs=1e-18,
        )[0]
        np.testing.assert_allclose(
            constant_integral, constant * (1 / T_LIMIT - 1 / t_end), rtol=1e-12,
        )

        unit_t = brentq(lambda t: depth(t) - 1, T_EW, t_end)
        at_limit = depth(T_LIMIT)
        checks = [
            5 * visible_shear(t / M_GEV) * max(k_over_t, expansion * t) / RIGHT_HANDED_FRACTION
            for t in np.geomspace(T_EW, t_end, 101)
        ]
        gross_rms = stochastic["central"]["gross_count"]["visible_rms"]
        modes.append(dict(
            q=q, k_today_Mpc_inverse=k_today, wavelength_today_m=2*pi*MPC/k_today,
            light_equivalent_frequency_Hz=f_today, k_over_aT_visible=k_over_t,
            amplitude_depth_at_1e5_GeV=at_limit, amplitude_depth_at_1e4_GeV=depth(1e4),
            amplitude_depth_at_160_GeV=depth(T_EW),
            minimum_viscosity_bound_depth_at_160_GeV=(
                prefactor * constant * (1 / T_EW - 1 / t_end)
            ),
            coherent_rms_at_readout=initial_rms,
            coherent_log10_rms_at_1e5_GeV=log10(initial_rms) - at_limit / log(10),
            preexisting_gross_count_log10_rms_at_1e5_GeV=(
                log10(gross_rms) - at_limit / log(10)
            ),
            unit_depth_temperature_GeV=unit_t,
            unit_depth_redshift=1 / scale_factor(unit_t, G_VISIBLE) - 1,
            maximum_visible_relaxation_proxy=max(checks),
        ))

    pivot_q = PIVOT * modes[0]["q"] / modes[0]["k_today_Mpc_inverse"]
    hidden_eta = next(
        row["eta_over_s_nll"] for row in plasma["rates"]["hidden"]
        if row["charge"] == background["hidden_reference_charge"]
    )
    hidden_temperature_today = ratio * t_end * a_end
    pivot_gradient_proxy = hidden_eta * PIVOT * HBAR * C / (MPC * hidden_temperature_today)
    early = delta_neff(G_VISIBLE, ratio)
    equilibrium = delta_neff(G_VISIBLE)
    limits = [
        dict(
            limit_95=limit,
            max_temperature_ratio_at_standard_entropy=(limit / equilibrium)**.25,
            max_hidden_degrees_at_equal_temperature=DEGREES_U1 * limit / equilibrium,
            required_visible_entropy_count_at_equal_temperature=G_VISIBLE * (equilibrium / limit)**.75,
        )
        for limit in (ACT_PLANCK_SIDR_LIMIT, ACT_PLANCK_LB_SIDR_LIMIT)
    ]
    return dict(
        endpoint_temperature_GeV=t_end, endpoint_scale_factor=a_end,
        endpoint_hidden_to_visible_temperature=ratio, early_energy_count=g_energy,
        modes=modes, q_at_CMB_pivot=pivot_q,
        dark_radiation=dict(
            degrees=DEGREES_U1,
            pivot_shear_gradient_proxy=float(pivot_gradient_proxy),
            primordial_entropy_at_immediate_cutoff=primordial_entropy(
                background["gauge_boson_background"], plasma["large_scale_response"],
            ),
            immediate_decoupling_delta_N_eff=early,
            early_common_equilibrium_delta_N_eff=equilibrium,
            hidden_entropy_dump_into_two_polarizations=dict(
                energy_density_multiplier=(DEGREES_U1 / 2)**(1 / 3),
                immediate_cutoff_delta_N_eff=early * (DEGREES_U1 / 2)**(1 / 3),
            ),
            common_equilibrium_grid=[
                dict(visible_entropy_count=count, delta_N_eff=delta_neff(count))
                for count in (G_VISIBLE, 86.25, 61.75, 17.25, G_S_NEUTRINO_DECOUPLING)
            ],
            sidr_comparison=limits,
        ),
        portal=dict(
            mixing_over_H_at_readout=float(portal[0]),
            mixing_over_H_at_1e5_GeV_if_massless=float(portal[0] * t_end / T_LIMIT),
            mixing_over_H_at_160_GeV_if_massless=float(portal[0] * t_end / T_EW),
            dim6_rate_example_crossing_GeV=float(t_end / portal[0]**(1 / 3)),
        ),
    )


if __name__ == "__main__":
    print(json.dumps(main(), indent=2, allow_nan=False))
