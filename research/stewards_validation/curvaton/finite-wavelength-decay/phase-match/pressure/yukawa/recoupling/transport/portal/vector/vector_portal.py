"""Breit–Wigner annihilation and t-channel transport for a single massive vector."""

import argparse
import json
from math import atan, exp, log, pi, sqrt, tan
from pathlib import Path
import sys

import numpy as np
from scipy.integrate import quad
from scipy.interpolate import PchipInterpolator
from scipy.optimize import brentq
from scipy.special import kv, roots_laguerre, roots_legendre

PORTAL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PORTAL))
from turnover import (
    DEGREES_U1, FINAL_T, FRIEDMANN, G_VISIBLE, M_GEV, MASS_X, RADIATION,
    REFERENCE_T, TARGET_H, VisibleEOS, entropy_history, evolve, exchange_coefficient,
    source,
)

CHANNELS = 3
VISIBLE_EXTRA = 32
REFERENCE_GEV = REFERENCE_T*M_GEV
COEFFICIENT = exchange_coefficient(G_VISIBLE+VISIBLE_EXTRA)/REFERENCE_GEV**5
G_H_SQUARED = sqrt(6*pi**5*COEFFICIENT)
G_V_SQUARED = G_H_SQUARED/CHANNELS
GAMMA_TO_MASS = 2*G_H_SQUARED/(12*pi)
NODES, WEIGHTS = roots_legendre(32)
ANGLES = (NODES+1)/2
WEIGHTED_NUMERATOR = WEIGHTS/2 * ANGLES * (1+(1-ANGLES)**2)


def annihilation_kernel(z, r=GAMMA_TO_MASS, *, excluded_widths=0):
    """Divide the one-way energy current by its massless high-T asymptote."""
    def integrand(x):
        return x**7*kv(2, x)/((x*x-z*z)**2+r*r*z**4)

    if z > 90:
        area = quad(integrand, 0, 90, epsabs=1e-22, epsrel=2e-9)[0]
    elif excluded_widths:
        d = excluded_widths*r
        assert 0 < d < .10
        lower, upper = z*sqrt(1-d), z*sqrt(1+d)
        area = sum(
            quad(integrand, start, end, epsabs=1e-20, epsrel=3e-8, limit=100)[0]
            for start, end in ((0, .75*z), (.75*z, lower),
                               (upper, 1.25*z), (1.25*z, max(1.25*z+60, 100)))
        )
    else:
        lower, upper = z*.75, z*1.25

        def pole(angle):
            # t=atan((s-M**2)/(M*width)) resolves the narrow pole exactly.
            w = z*sqrt(1+r*tan(angle))
            return w**6*kv(2, w)/(2*r*z*z)

        area = (
            quad(integrand, 0, lower, epsabs=1e-18, epsrel=2e-8)[0]
            + quad(pole, atan((.75**2-1)/r), atan((1.25**2-1)/r),
                   epsabs=1e-18, epsrel=2e-8, limit=150)[0]
            + quad(integrand, upper, max(upper+60, 100), epsabs=1e-18, epsrel=2e-8)[0]
        )
    return area/8


def narrow_width_kernel(z, r=GAMMA_TO_MASS):
    return pi*z**4*kv(2, z)/(16*r)


def elastic_angular(r):
    """Transport weighting for relativistic distinguishable fermions."""
    if r >= .2:
        return float(WEIGHTED_NUMERATOR @ (ANGLES+r)**-2)
    return (3*r*r+4*r+2)*np.log1p(1/r)-1.5-2*r-(r*r+2*r+2)/(1+r)


def elastic_kernel(z):
    """Energy-weighted elastic collision density with both charge signs."""
    return 1.5*quad(
        lambda x: x**3*kv(2, x)*elastic_angular((z/x)**2), 1e-9, 94,
        epsabs=1e-22, epsrel=1e-8,
    )[0]


class Current:
    """Conserving two-way heat exchange with both kernels tabulated in M/T."""

    def __init__(self, mass, samples, *, elastic=True, excluded_widths=0):
        self.mass = mass
        self.elastic = elastic
        log_z = np.linspace(log(1e-10), log(4e7), samples)
        z = np.exp(log_z)
        self.ann = PchipInterpolator(log_z, np.log([annihilation_kernel(x, excluded_widths=excluded_widths) for x in z]))
        self.scatter = PchipInterpolator(log_z, np.log([elastic_kernel(x) for x in z]))

    def flux(self, temperature, spline):
        return temperature**5*exp(spline(log(self.mass/(REFERENCE_GEV*temperature))))

    def __call__(self, visible, hidden):
        value = self.flux(visible, self.ann) - self.flux(hidden, self.ann)
        if self.elastic:
            mean = sqrt(visible*hidden)
            value += (visible-hidden)/(4*mean)*self.flux(mean, self.scatter)
        return value

    def slope(self, temperature):
        """Derivative of dimensionless heat current with respect to bath split."""
        log_z = log(self.mass/(temperature*REFERENCE_GEV))
        response = (5-self.ann.derivative()(log_z))*exp(self.ann(log_z))
        scatter_response = exp(self.scatter(log_z))/4 if self.elastic else 0.
        return temperature**4*(response+scatter_response)

    def mixing_over_h(self, temperature, eos):
        log_t = log(temperature)
        rho_v = exp(eos.log_rho(log_t))
        rho_h = RADIATION*DEGREES_U1*temperature**4
        heat_v = rho_v*eos.log_rho.derivative()(log_t)/temperature
        heat_h = 4*rho_h/temperature
        derivative = exchange_coefficient(G_VISIBLE+VISIBLE_EXTRA)*self.slope(
            temperature/REFERENCE_GEV
        )/REFERENCE_GEV
        return float(derivative*(1/heat_v+1/heat_h)/sqrt((rho_v+rho_h)/FRIEDMANN))


def direct_elastic_current(visible, hidden, mass):
    # Separate energy variables and the incoming angle, rather than integrating in s.
    energy, weights = roots_laguerre(36)
    v, h = visible*energy[:, None], hidden*energy[None, :]
    s = 4*(v*h)[:, :, None]*ANGLES
    r = (mass**2/s).ravel()
    angular = np.array([elastic_angular(value) for value in r]).reshape(s.shape)
    sigma = G_V_SQUARED*G_H_SQUARED*angular/(4*pi*s)
    collision_angle = (sigma*ANGLES) @ WEIGHTS
    radial = (weights*energy**2)[:, None]*(weights*energy**2)[None, :]
    return (16*CHANNELS/(4*pi**4))*visible**3*hidden**3*np.sum(
        radial*collision_angle*(v-h)/2
    )


def checks():
    direct_angles = [
        quad(lambda a: a*(1+(1-a)**2)/(a+r)**2, 0, 1, epsabs=1e-17)[0]
        for r in (.0001, .2, 1, 100)
    ]
    np.testing.assert_allclose(direct_angles, [elastic_angular(r) for r in (.0001,.2,1,100)],
                               rtol=1e-9, atol=0)
    # Pointwise asymptotic integrals use Gamma factors rather than the collision routine.
    np.testing.assert_allclose(annihilation_kernel(1e-7), 1, rtol=1e-8, atol=0)
    high_z = 2e4
    contact_expected = 384/(high_z**4*(1+GAMMA_TO_MASS**2))
    np.testing.assert_allclose(annihilation_kernel(high_z), contact_expected, rtol=1e-6, atol=0)
    np.testing.assert_allclose(
        elastic_kernel(high_z), 2688/high_z**4, rtol=1e-6, atol=0,
    )
    z = 3.
    narrow_ratio = annihilation_kernel(z)/narrow_width_kernel(z)
    np.testing.assert_allclose(narrow_ratio, 1, rtol=.001, atol=0)
    visible, hidden, mass = 1.4, .8, 1.1
    average = sqrt(visible*hidden)
    elastic_direct = direct_elastic_current(visible, hidden, mass)
    elastic_reduced = (
        COEFFICIENT*average**5*elastic_kernel(mass/average)*(visible-hidden)/(4*average)
    )
    np.testing.assert_allclose(elastic_direct, elastic_reduced, rtol=5e-5, atol=0)
    return dict(
        annihilation_over_inverse_decay_at_M_over_T_3=narrow_ratio,
        elastic_direct_over_reduced=elastic_direct/elastic_reduced,
    )


def mediator_diagnostics(temperatures, splits, mass, eos):
    """Stationary energy and mean lifetime of a populated massive vector."""
    rows = []
    for visible, hidden in zip(temperatures, splits, strict=True):
        def equilibrium_density(temp):
            z = mass/temp
            return 3*temp**4*z*z*(3*kv(2,z)+z*kv(1,z))/(2*pi*pi)

        rho_v = exp(eos.log_rho(log(visible)))
        rho_h = RADIATION*DEGREES_U1*hidden**4
        h = sqrt((rho_v+rho_h)/FRIEDMANN)
        # This is the momentum-integrated stationary distribution with equal widths.
        fraction = .5*(equilibrium_density(visible)+equilibrium_density(hidden))/(rho_v+rho_h)
        hottest = max(visible, hidden)
        z = mass/hottest
        rate = mass*GAMMA_TO_MASS * kv(1,z)/kv(2,z)
        rows.append(dict(visible_temperature_GeV=visible, hidden_temperature_GeV=hidden,
                         mediator_density_over_two_baths=fraction, time_dilated_decay_over_H=rate/h))
    return rows


def simulate(mass, samples, *, use_elastic=True):
    current = Current(mass, samples, elastic=use_elastic)
    tolerance = 4e-10 if samples <= 401 else 8e-11
    opts = dict(
        exchange=1., fermion_degrees=DEGREES_U1, visible_degrees=G_VISIBLE+VISIBLE_EXTRA,
        portal_current=current, tol=tolerance,
    )
    base = source("results.json")["gauge_boson_background"]
    ref_y = base["y"]
    desired_n = base["final"]["N"]
    fitted_y = brentq(lambda y: evolve(y, **opts)["final"]["N"]-desired_n,
                     .65*ref_y, 1.70*ref_y, xtol=1e-15)
    central = evolve(fitted_y, **opts)
    assert abs(central["final"]["N"]-desired_n) < 1e-8
    eos = VisibleEOS(VISIBLE_EXTRA, 96, 3073)

    def append(early, energy_control=False):
        return entropy_history(
            early, mass, VISIBLE_EXTRA, eos, tolerance,
            energy_control=energy_control, portal_current=current,
        )

    late = append(central)
    energy = append(central, energy_control=True)
    np.testing.assert_allclose(
        [late["elapsed_expansion"], late["delta_N_eff"]],
        [energy["elapsed_expansion"], energy["delta_N_eff"]], rtol=0, atol=3e-7,
    )
    step = 2e-5 if samples <= 401 else 1e-5
    values = []
    for i in (-2, -1, 1, 2):
        early = evolve(fitted_y, **opts, offset=i*step)
        later = append(early)
        values.append([early["final"]["N"]+later["elapsed_expansion"],
                       3*log(later["hidden_to_visible_temperature"])])
    curvature, iso = np.array([1,-8,8,-1]) @ np.asarray(values) / (12*step)
    phase = source("plasma-results.json")
    visible_at_readout = late["visible_start_temperature"]
    # Zoom into the original decay epoch without extrapolating the added Bose EOS.
    ratio_decay = central["reference_decay"]["fermion_to_visible_temperature"]
    visible_at_decay = (
        FRIEDMANN*(TARGET_H/.02)**2 /
        (RADIATION*(G_VISIBLE+VISIBLE_EXTRA+DEGREES_U1*ratio_decay**4))
    )**.25
    population = mediator_diagnostics(
        [visible_at_decay, visible_at_readout, MASS_X],
        [visible_at_decay*ratio_decay,
         visible_at_readout*central["final"]["fermion_to_visible_temperature"], MASS_X],
        mass, eos,
    )
    validate_t = np.array([mass/12, mass/.61, mass*14])/REFERENCE_GEV
    for t in validate_t:
        exact = annihilation_kernel(mass/(REFERENCE_GEV*t))
        table = current.flux(t, current.ann)/t**5
        np.testing.assert_allclose(table, exact, rtol=.009 if samples <= 401 else .002, atol=0)
    return dict(
        mass_GeV=mass, mass_over_prior_turnover=mass/(3e8),
        include_elastic=use_elastic, refitted_y=fitted_y,
        hidden_to_visible_at_decay=ratio_decay,
        hidden_to_visible_at_readout=central["final"]["fermion_to_visible_temperature"],
        max_thermal_force_ratio=max(
            central["early"]["max_thermal_force_bound"], central["late_max_thermal_force_bound"],
        ),
        mixing_over_H_at_readout=current.mixing_over_h(visible_at_readout, eos),
        mixing_over_H_at_extra_species_mass=current.mixing_over_h(MASS_X, eos),
        late=late, energy_control_delta_N_eff=energy["delta_N_eff"],
        curvature_gradient=curvature, relative_curvature_power=(curvature/phase["large_scale_response"])**2,
        hidden_visible_entropy_per_zeta=iso/curvature,
        conditional_initial_rms_for_As=sqrt(phase["benchmark_flat_large_scale_As"])/abs(curvature),
        stationary_mediator_diagnostics=population,
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mass", type=float)
    parser.add_argument("--samples", type=int, default=401)
    parser.add_argument("--omit-elastic", action="store_true")
    args = parser.parse_args()
    output = dict(
        g_visible=sqrt(G_V_SQUARED), g_hidden=sqrt(G_H_SQUARED),
        gamma_over_mass=GAMMA_TO_MASS, high_temperature_coefficient=COEFFICIENT,
        integration_checks=checks(),
    )
    if args.mass is not None:
        output["result"] = simulate(args.mass, args.samples, use_elastic=not args.omit_elastic)
    print(json.dumps(output, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
