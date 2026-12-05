"""Post-readout phase-space test of real mediator production and storage."""

import argparse
import json
from math import atan, exp, log, pi, sqrt
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
from scipy.special import roots_legendre

from vector_portal import (
    Current, DEGREES_U1, FINAL_T, FRIEDMANN, GAMMA_TO_MASS, G_VISIBLE, RADIATION,
    REFERENCE_GEV, TARGET_H, VISIBLE_EXTRA, VisibleEOS, annihilation_kernel,
    exchange_coefficient, narrow_width_kernel,
)
from turnover import delta_neff

POLE_WIDTHS = 80


def storage(case, *, nodes, stationary, widths=POLE_WIDTHS, samples=401):
    mass = case["mass_GeV"]
    r_initial = case["hidden_to_visible_at_readout"]
    initial_scale = case["late"]["visible_start_temperature"]
    rho_end = FRIEDMANN*TARGET_H**2
    rho_final = RADIATION*(G_VISIBLE+DEGREES_U1)*FINAL_T**4
    momentum_nodes, weights = roots_legendre(nodes)
    q = 24*(momentum_nodes+1)
    weights = 24*weights*q*q*3/(2*pi*pi)
    eos = VisibleEOS(VISIBLE_EXTRA, 96, 3073)
    current = Current(mass, samples, excluded_widths=widths)
    coefficient = exchange_coefficient(G_VISIBLE+VISIBLE_EXTRA)
    partial_width = mass*GAMMA_TO_MASS*atan(widths)/pi

    def occupation(energy, temperature):
        return np.exp(-energy/temperature)

    def momentum_state(n, distribution):
        unit = initial_scale*exp(-n)
        p = unit*q
        energy = np.sqrt(mass**2+p*p)
        factor = unit**3
        density = factor*(weights*energy) @ distribution
        pressure = factor*(weights*p*p/(3*energy)) @ distribution
        return energy, factor, density, pressure

    def initial_distribution(tv):
        energy = np.sqrt(mass**2+(initial_scale*q)**2)
        if not stationary:
            return np.zeros(nodes)
        return .5*(occupation(energy,tv)+occupation(energy,r_initial*tv))

    def initial_state(tv):
        distribution = initial_distribution(tv)
        rho_v = exp(eos.log_rho(log(tv)))
        rho_h = RADIATION*DEGREES_U1*(r_initial*tv)**4
        _, _, rho_vec, _ = momentum_state(0, distribution)
        return rho_v, rho_h, rho_vec, distribution

    tv0 = brentq(
        lambda tv: sum(initial_state(tv)[:3])-rho_end,
        initial_scale*.85, initial_scale*1.02,
    )
    rv0, rh0, rvec0, f0 = initial_state(tv0)

    def rhs(n, y):
        rv, rh = np.exp(y[:2])
        tv = exp(eos.log_temp_from_rho(y[0]))
        th = (rh/(RADIATION*DEGREES_U1))**.25
        f = y[3:]
        energy, factor, mediator, pressure = momentum_state(n, f)
        total = rv+rh+mediator
        h = sqrt(total/FRIEDMANN)
        v_diff = occupation(energy, tv)-f
        h_diff = occupation(energy, th)-f
        coupling = mass*partial_width/h
        v_to_vector = coupling*factor*(weights @ v_diff)
        h_to_vector = coupling*factor*(weights @ h_diff)
        v_to_h = coefficient*current(tv/REFERENCE_GEV, th/REFERENCE_GEV)/h
        p_v = exp(eos.log_p(log(tv)))
        return np.r_[
            -3*(1+p_v/rv)-(v_to_h+v_to_vector)/rv,
            -4+(v_to_h-h_to_vector)/rh,
            -3*(1+(p_v+rh/3+pressure)/total),
            coupling*(v_diff+h_diff)/energy,
        ]

    def jacobian(n, y):
        rv, rh = np.exp(y[:2])
        f = y[3:]
        energy, factor, mediator, pressure = momentum_state(n, f)
        total = rv+rh+mediator
        density_weights = factor*weights*energy
        pressure_weights = factor*weights*(energy-mass**2/energy)/3
        dlog_coupling = -.5*density_weights/total
        transfer_weights = mass*partial_width/sqrt(total/FRIEDMANN)*factor*weights
        p_v = exp(eos.log_p(eos.log_temp_from_rho(y[0])))
        p_total = p_v+rh/3+pressure
        rate = rhs(n, y)
        matrix = np.zeros((len(y), len(y)))
        for index in (0, 1):
            shift = np.zeros_like(y)
            shift[index] = 2e-5
            matrix[:, index] = (rhs(n,y+shift)-rhs(n,y-shift))/(4e-5)
        matrix[0, 3:] = (rate[0]+3*(1+p_v/rv))*dlog_coupling+transfer_weights/rv
        matrix[1, 3:] = (rate[1]+4)*dlog_coupling+transfer_weights/rh
        matrix[2, 3:] = -3*(pressure_weights-p_total*density_weights/total)/total
        matrix[3:, 3:] = np.outer(rate[3:], dlog_coupling)
        matrix[3:, 3:] -= np.diag(2*mass*partial_width/(sqrt(total/FRIEDMANN)*energy))
        return matrix

    def stop(n, y):
        _, _, rvec, _ = momentum_state(n, y[3:])
        return log((np.exp(y[:2]).sum()+rvec)/rho_final)

    stop.direction = -1
    stop.terminal = True
    solution = solve_ivp(rhs, (0., 12.), np.r_[log(rv0), log(rh0), log(rho_end), f0],
                         events=stop, method="Radau", jac=jacobian, rtol=5e-8, atol=2e-11,
                         dense_output=True)
    assert solution.success and len(solution.t_events[0]) == 1, solution.message
    n = float(solution.t_events[0][0])
    state = solution.y_events[0][0]
    rv, rh = np.exp(state[:2])
    tv = exp(eos.log_temp_from_rho(state[0]))
    th = (rh/(RADIATION*DEGREES_U1))**.25
    log_rho_error = []
    for n_audit in np.linspace(0,n,101):
        stamp = solution.sol(n_audit)
        _, _, mediator, _ = momentum_state(n_audit, stamp[3:])
        total = np.exp(stamp[:2]).sum()+mediator
        log_rho_error.append(abs(log(total)-stamp[2]))
    assert max(log_rho_error) < 5e-6
    _, _, mediator, _ = momentum_state(n, state[3:])
    assert abs(mediator/rho_final) < 1e-8
    return dict(
        mass_GeV=mass, momentum_nodes=nodes, stationary_initial=stationary,
        pole_half_widths=widths, delta_N_eff=delta_neff(G_VISIBLE, th/tv),
        initial_mediator_fraction=rvec0/rho_end, max_log_energy_audit_error=max(log_rho_error),
        final_vector_fraction=mediator/rho_final, final_hidden_to_visible_temperature=th/tv,
        elapsed_expansion=n,
    )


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
