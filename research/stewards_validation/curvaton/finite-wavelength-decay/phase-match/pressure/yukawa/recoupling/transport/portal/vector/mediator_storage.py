"""Post-readout phase-space test of real mediator production and storage."""

import argparse
import json
from math import atan, exp, log, pi, sqrt, tanh
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
from scipy.special import roots_legendre

from vector_portal import (
    Current, DEGREES_U1, FINAL_T, FRIEDMANN, GAMMA_TO_MASS, G_VISIBLE, M_GEV, RADIATION,
    REFERENCE_GEV, TARGET_H, VISIBLE_EXTRA, VisibleEOS, annihilation_kernel,
    exchange_coefficient, narrow_width_kernel,
)
from turnover import delta_neff
from solve import MASS

POLE_WIDTHS = 80


def storage(case, *, nodes, stationary, widths=POLE_WIDTHS, samples=401, handoff=None,
            eos=None, current=None, tolerance=5e-8, record_history=False, phase=None,
            radial=None, radial_stationary=True):
    if radial is not None and phase is None:
        raise ValueError("The radial mode needs a thermal gauge phase")
    if record_history and handoff is None:
        raise ValueError("The active history needs a curvaton handoff")
    mass = case["mass_GeV"]
    rho_final = RADIATION*(G_VISIBLE+DEGREES_U1)*FINAL_T**4
    if handoff is None:
        r_initial = case["hidden_to_visible_at_readout"]
        initial_scale = case["late"]["visible_start_temperature"]
        rho_start = FRIEDMANN*TARGET_H**2
        initial_condensate = 0.
        max_q = 48
    else:
        r_initial = handoff["fermion_to_visible_temperature"]
        rho_start = FRIEDMANN*(TARGET_H*handoff["H_over_reference"]/.02)**2
        initial_condensate = rho_start*handoff["curvaton_fraction"]
        g_start = G_VISIBLE+VISIBLE_EXTRA+DEGREES_U1*r_initial**4
        initial_scale = ((rho_start-initial_condensate)/(RADIATION*g_start))**.25
        max_q = 112
        y_coupling = handoff["y"]
        vacuum_width_GeV = y_coupling**2/(8*pi)*M_GEV
        moment_nodes, moment_weights = roots_legendre(handoff["angular_points"])
        angle = pi*(moment_nodes+1)/4
        angular_weights = moment_weights*np.sin(angle)**2

    momentum_nodes, weights = roots_legendre(nodes)
    q = max_q/2*(momentum_nodes+1)
    weights = max_q/2*weights*q*q*3/(2*pi*pi)
    if radial is not None:
        q = np.r_[q,q]
        weights = np.r_[weights,weights/3]
    vector = slice(0,nodes)
    scalar = slice(nodes,None)
    if eos is None:
        eos = VisibleEOS(VISIBLE_EXTRA, 96, 3073)
    if current is None:
        current = Current(mass, samples, excluded_widths=widths)
    coefficient = exchange_coefficient(G_VISIBLE+VISIBLE_EXTRA)
    partial_width_ratio = GAMMA_TO_MASS*atan(widths)/pi

    def vector_mass(visible_temperature):
        return (mass**2,0.) if phase is None else phase.mass_squared(visible_temperature)

    def mass_law(visible_temperature):
        vector_squared, vector_derivative = vector_mass(visible_temperature)
        if radial is None:
            return vector_squared, vector_derivative
        radial_squared, radial_derivative = radial.mass_squared(visible_temperature)
        return (
            np.repeat([vector_squared,radial_squared],nodes),
            np.repeat([vector_derivative,radial_derivative],nodes),
        )

    def collision_rates(visible_temperature, hubble, mass_squared, energy):
        if radial is None:
            ratio = mass_squared*partial_width_ratio/(hubble*energy)
            return ratio, ratio
        vector_rate = mass_squared[0]*partial_width_ratio/(hubble*energy[vector])
        visible_rate, hidden_rate, quartic_rate = radial.rates(visible_temperature,mass_squared[nodes])
        return (
            np.r_[vector_rate,(visible_rate/energy[scalar]+quartic_rate)/hubble],
            np.r_[vector_rate,hidden_rate/(hubble*energy[scalar])],
        )

    def occupation(energy, temperature):
        return np.exp(-energy/temperature)

    def momentum_state(n, distribution, mass_squared):
        unit = initial_scale*exp(-n)
        p = unit*q
        energy = np.sqrt(mass_squared+p*p)
        factor = unit**3
        density = factor*(weights*energy) @ distribution
        pressure = factor*(weights*p*p/(3*energy)) @ distribution
        return energy, factor, density, pressure

    def initial_distribution(tv):
        mass_squared, _ = mass_law(tv)
        energy = np.sqrt(mass_squared+(initial_scale*q)**2)
        distribution = np.zeros_like(energy)
        if stationary:
            distribution[vector] = .5*(occupation(energy[vector],tv)+
                                        occupation(energy[vector],r_initial*tv))
        if radial is not None and radial_stationary:
            distribution[scalar] = occupation(energy[scalar],tv)
        return distribution

    def initial_state(tv):
        distribution = initial_distribution(tv)
        rho_v = exp(eos.log_rho(log(tv)))
        rho_h = RADIATION*DEGREES_U1*(r_initial*tv)**4
        mass_squared, _ = mass_law(tv)
        _, _, rho_vec, _ = momentum_state(0, distribution, mass_squared)
        return rho_v, rho_h, rho_vec, distribution

    tv0 = brentq(
        lambda tv: sum(initial_state(tv)[:3])+initial_condensate-rho_start,
        initial_scale*.85, initial_scale*1.02,
    )
    rv0, rh0, _, f0 = initial_state(tv0)

    def species_densities(n, population, temperature):
        mass_squared, _ = mass_law(temperature)
        energy, factor, _, _ = momentum_state(n,population,mass_squared)
        element = factor*weights*energy*population
        return float(element[vector].sum()), float(element[scalar].sum())

    rvec0, rrad0 = species_densities(0,f0,tv0)

    def curvaton(rho, hidden_temperature, hubble):
        if handoff is None:
            return 0.
        amplitude = sqrt(6*rho/FRIEDMANN)/M_GEV
        mass_ratio = 2*y_coupling*amplitude*np.cos(angle)/MASS
        threshold = angular_weights @ np.maximum(0.,1-mass_ratio**2)**1.5
        return vacuum_width_GeV*tanh(M_GEV/(4*hidden_temperature))*threshold/hubble

    def thermal_state(n, y):
        rv, rh = np.exp(y[:2])
        log_tv = eos.log_temp_from_rho(y[0])
        tv = exp(log_tv)
        th = (rh/(RADIATION*DEGREES_U1))**.25
        mass_squared, derivative = mass_law(tv)
        p_v = exp(eos.log_p(log_tv))
        f = y[4:]
        energy, factor, mediator, pressure = momentum_state(n, f, mass_squared)
        cold = initial_condensate*exp(y[2])
        total = rv+rh+mediator+cold
        h = sqrt(total/FRIEDMANN)
        work_gradient = derivative*factor*weights/(2*energy*rv*eos.log_rho.derivative()(log_tv))
        work_factor = 1+work_gradient @ f
        assert work_factor > .95
        return rv, rh, tv, th, p_v, f, energy, factor, pressure, cold, total, h, mass_squared, work_factor, work_gradient

    def rhs(n, y):
        (rv, rh, tv, th, p_v, f, energy, factor, pressure, cold, total,
         h, mass_squared, work_factor, _) = thermal_state(n,y)
        v_diff = occupation(energy, tv)-f
        h_diff = occupation(energy, th)-f
        v_rate, h_rate = collision_rates(tv,h,mass_squared,energy)
        energy_weights = factor*weights*energy
        v_to_particles = energy_weights @ (v_rate*v_diff)
        h_to_particles = energy_weights @ (h_rate*h_diff)
        v_to_h = coefficient*current(tv/REFERENCE_GEV, th/REFERENCE_GEV)/h
        width_over_h = curvaton(cold, th, h)
        return np.r_[
            (-3*(1+p_v/rv)-(v_to_h+v_to_particles)/rv)/work_factor,
            -4+(v_to_h-h_to_particles+width_over_h*cold)/rh,
            -3-width_over_h,
            -3*(1+(p_v+rh/3+pressure)/total),
            v_rate*v_diff+h_rate*h_diff,
        ]

    def jacobian(n, y):
        (rv, rh, tv, _, p_v, f, energy, factor, pressure, _, total,
         h, mass_squared, work_factor, work_gradient) = thermal_state(n,y)
        density_weights = factor*weights*energy
        pressure_weights = factor*weights*(energy-mass_squared/energy)/3
        dlog_coupling = -.5*density_weights/total
        v_rate, h_rate = collision_rates(tv,h,mass_squared,energy)
        visible_transfer_weights = v_rate*density_weights
        hidden_transfer_weights = h_rate*density_weights
        p_total = p_v+rh/3+pressure
        rate = rhs(n, y)
        matrix = np.zeros((len(y), len(y)))
        for index in (0, 1, 2):
            shift = np.zeros_like(y)
            shift[index] = 2e-5
            matrix[:, index] = (rhs(n,y+shift)-rhs(n,y-shift))/(4e-5)
        exchange_gradient = (rate[0]*work_factor+3*(1+p_v/rv))*dlog_coupling+visible_transfer_weights/rv
        matrix[0, 4:] = (exchange_gradient-rate[0]*work_gradient)/work_factor
        matrix[1, 4:] = (rate[1]+4)*dlog_coupling+hidden_transfer_weights/rh
        matrix[2, 4:] = (rate[2]+3)*dlog_coupling
        matrix[3, 4:] = -3*(pressure_weights-p_total*density_weights/total)/total
        matrix[4:, 4:] = np.outer(rate[4:], dlog_coupling)
        matrix[4:, 4:] -= np.diag(v_rate+h_rate)
        return matrix

    def moments(n, y):
        tv = exp(eos.log_temp_from_rho(y[0]))
        mass_squared, _ = mass_law(tv)
        return momentum_state(n,y[4:],mass_squared)

    def total_density(n, y):
        _, _, rvec, _ = moments(n,y)
        return np.exp(y[:2]).sum()+initial_condensate*exp(y[2])+rvec

    def crossing(target, terminal):
        def event(n, y):
            return log(total_density(n, y)/target)
        event.direction = -1
        event.terminal = terminal
        return event

    events = [crossing(rho_final,True)]
    if handoff is not None:
        events += [crossing(FRIEDMANN*TARGET_H**2,False), crossing(FRIEDMANN*(TARGET_H/.02)**2,False)]
    solution = solve_ivp(rhs, (0., 20.), np.r_[log(rv0), log(rh0), 0., log(rho_start), f0],
                         events=events, method="Radau", jac=jacobian, rtol=tolerance,
                         atol=tolerance*4e-4, dense_output=True)
    assert solution.success and all(len(hit) == 1 for hit in solution.t_events), solution.message
    n = float(solution.t_events[0][0])
    state = solution.y_events[0][0]
    rv, rh = np.exp(state[:2])
    tv = exp(eos.log_temp_from_rho(state[0]))
    th = (rh/(RADIATION*DEGREES_U1))**.25
    log_rho_error, mediator_fractions, radial_fractions, momentum_cutoffs, mass_work = [], [], [], [], []
    for n_audit in np.linspace(0,n,151):
        stamp = solution.sol(n_audit)
        total = total_density(n_audit,stamp)
        tv_audit = exp(eos.log_temp_from_rho(stamp[0]))
        mediator, rscalar = species_densities(n_audit,stamp[4:],tv_audit)
        log_rho_error.append(abs(log(total)-stamp[3]))
        mediator_fractions.append(mediator/total)
        radial_fractions.append(rscalar/total)
        hottest = max(tv_audit,
                     (exp(stamp[1])/(RADIATION*DEGREES_U1))**.25)
        momentum_cutoffs.append(initial_scale*max_q*exp(-n_audit)/hottest)
        if phase is not None:
            mass_work.append(abs(thermal_state(n_audit,stamp)[-2]-1))
    assert max(log_rho_error) < 5e-6
    assert min(momentum_cutoffs) > 24
    mediator, rscalar = species_densities(n,state[4:],tv)
    assert max(abs(mediator/rho_final),abs(rscalar/rho_final)) < 1e-8
    result = dict(
        mass_GeV=mass, momentum_nodes=nodes, stationary_initial=stationary,
        pole_half_widths=widths, delta_N_eff=delta_neff(G_VISIBLE, th/tv),
        initial_mediator_fraction=rvec0/rho_start, max_log_energy_audit_error=max(log_rho_error),
        final_vector_fraction=mediator/rho_final, final_hidden_to_visible_temperature=th/tv,
        elapsed_expansion=n,
    )
    if handoff is not None:
        result.update(
            expansion_to_readout=float(solution.t_events[1][0]),
            peak_mediator_fraction=max(mediator_fractions),
            minimum_momentum_cutoff_over_hottest_bath=min(momentum_cutoffs),
            temperature_ratio_at_reference_decay=float(
                (exp(solution.y_events[2][0][1])/(RADIATION*DEGREES_U1))**.25 /
                exp(eos.log_temp_from_rho(solution.y_events[2][0][0]))
            ),
        )
    if phase is not None:
        result["mass_work_max_visible_heat_capacity_fraction"] = max(mass_work)
        result["handoff_vector_mass_GeV"] = sqrt(vector_mass(tv0)[0])
    if radial is not None:
        visible_entropy_ratio = exp(eos.log_s(log(tv))-eos.log_s(log(tv0))+3*n)
        result["radial"] = dict(
            stationary_initial=radial_stationary,
            initial_fraction=rrad0/rho_start, peak_fraction=max(radial_fractions),
            final_fraction=rscalar/rho_final, visible_comoving_entropy_ratio=visible_entropy_ratio,
        )
    if record_history:
        history = []
        history_end = n if radial is not None else solution.t_events[1][0]
        for position in np.linspace(0,history_end,181):
            sample = solution.sol(position)
            tv_sample = exp(eos.log_temp_from_rho(sample[0]))
            mediator, rscalar = species_densities(position,sample[4:],tv_sample)
            total = total_density(position, sample)
            cold = initial_condensate*exp(sample[2])
            history.append(dict(
                H_over_reference=float(.02*sqrt(total/(FRIEDMANN*TARGET_H**2))),
                mediator_fraction=float(mediator/total),
                radial_fraction=float(rscalar/total),
                visible_temperature_GeV=tv_sample,
                vector_mass_GeV=sqrt(vector_mass(tv_sample)[0]),
                curvaton_fraction=float(cold/total),
                cumulative_comoving_curvaton_loss=float(-np.expm1(sample[2]+3*position)),
                hidden_to_visible_temperature=float(
                    (exp(sample[1])/(RADIATION*DEGREES_U1))**.25 /
                    exp(eos.log_temp_from_rho(sample[0]))
                ),
            ))
        result["history"] = history
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("case", type=Path)
    parser.add_argument("--nodes", type=int, default=48)
    parser.add_argument("--window", type=int, default=POLE_WIDTHS)
    parser.add_argument("--empty", action="store_true")
    args = parser.parse_args()
    case = json.loads(args.case.read_text())["result"]
    control_z = 3.
    removed = annihilation_kernel(control_z)-annihilation_kernel(
        control_z, excluded_widths=args.window,
    )
    ratio = removed/narrow_width_kernel(control_z)
    np.testing.assert_allclose(ratio, 2*atan(args.window)/pi, rtol=3e-4, atol=0)
    result = storage(case, nodes=args.nodes, stationary=not args.empty, widths=args.window)
    result["pole_to_inverse_decay_ratio_at_M_over_T_3"] = ratio
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
