"""Propagate selected classical axial preparations through a smooth ADM bridge."""
import json
import math
from functools import lru_cache
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp

from axial_dhost import COEFFICIENTS
from canonical_exterior_screen import RESCALED_CUT
from homogeneous_metric_response import exact_direction_check, force
from second_harmonic_response import auxiliary_sources, direct_average, independent_scalar, regular_scalar
from smooth_exterior_bridge import axial_log_scale, legs, make_bridge, switch
from tensor_feedback import exact_fourier_derivative, feedback_equations_for_material, tensor_sources
from tensor_intrinsic_ricci import curvature_amplitudes

ROOT = Path(__file__).resolve().parent
FOURIER_MODES = (1, 1, 3)
SECTOR_0 = (0., 0., 0.)


def curvature(state):
    coefficients, _ = curvature_amplitudes(
        state[0], state[8]+state[10], state[12], state[3], state[6],
    )
    return coefficients[1], 9*state[12], 2*state[0]*state[6]


def prepare(method, width, early, end):
    seed, exterior, interior, axis = legs(method, early=early)
    left, right = RESCALED_CUT-width, RESCALED_CUT+width
    background, _ = make_bridge(seed, exterior, interior, left, right, method)
    material = bridge_material(background, axis(right), right, early, end, method)
    return material, left, right


def bridge_material(background, anchor_axis, right, early, end, method):
    axis_log = axial_log_scale(background, anchor_axis, right, early, end, method)

    @lru_cache(maxsize=128)
    def material(phi):
        state = background(phi)
        h, y, shear, braid = (state[k] for k in ("H", "y", "shear", "b"))
        x = y*y/2
        a, beta, potential = (state[k] for k in ("A", "B", "U"))
        f, g, kinetic = (state[k] for k in ("F", "G", "scalar_kinetic"))
        p, ell = h-shear, h+2*shear
        volume = math.exp(3*state["alpha"])
        terms = (p-braid/2, kinetic, p+ell-braid, ell-p, f, g, math.exp(-2*axis_log(phi)), volume)
        point = (p, ell, braid, x, 1-a, potential, f, g, kinetic)
        return h, y, volume, terms, point, beta

    return material


def checks(phi, state, local, material, left, right, h_unit, momentum_unit, *, switch_profile=switch):
    volume, y, k_phys, f, g, wave, velocity, mean, second, flow0, flow2, dpz = local(phi, state)
    h, _, _, terms, point, beta = material(phi)
    polynomial = (0., COEFFICIENTS["x3"][1]*switch_profile(phi,left,right)[0])
    source = auxiliary_sources(wave, velocity, k_phys, f, g)
    source_direct = direct_average(wave, velocity, k_phys, f, g)
    scalar = independent_scalar(state[6], state[7]*momentum_unit/volume, (*terms[:6], 4*k_phys*k_phys), source)
    homogeneous_direction = (state[2], state[3], state[4]*h_unit, state[5]*h_unit)
    kinetic, gradient = velocity**2/2, (k_phys*wave)**2/2
    homogeneous_exact = exact_direction_check(point, h, homogeneous_direction, kinetic, gradient,
                                              beta=beta, curvature=polynomial)
    homogeneous_reduced, lapse = force(point, h, homogeneous_direction, kinetic, gradient, beta=beta)
    np.testing.assert_allclose(homogeneous_exact, (*homogeneous_reduced, lapse), rtol=3e-8, atol=3e-10)
    np.testing.assert_allclose(scalar[:4], (flow2, dpz, second[1], second[2]), rtol=3e-8, atol=3e-10)
    np.testing.assert_allclose(source_direct, source, rtol=3e-10, atol=3e-13)
    for mode, sectors, numerator in zip(
        FOURIER_MODES, ((mean, SECTOR_0), (SECTOR_0, second), (SECTOR_0, second)),
        tensor_sources(wave, velocity, k_phys, f, g, mean, second), strict=True,
    ):
        exact = exact_fourier_derivative(wave, velocity, k_phys, y*y/2, *sectors, mode,
                                         curvature=polynomial)
        np.testing.assert_allclose(exact, numerator, rtol=3e-9, atol=3e-11)


def simulate(material, left, right, early, end, k, h_unit, momentum_unit, method, initial_pair):
    rhs, local = feedback_equations_for_material(material, h_unit, momentum_unit, k)

    def evolve(start, finish, state):
        result = solve_ivp(rhs, (start,finish), state, method=method,
                           rtol=3e-10, atol=2e-12, dense_output=True)
        assert result.success
        return result

    initial = np.r_[initial_pair, np.zeros(12)]
    full = evolve(early, end, initial)
    carried = full.sol(right)
    resumed = evolve(right, end, carried)
    reset = evolve(right, end, np.r_[carried[:2], np.zeros(12)])
    direct_exit, continued_exit, reset_exit = (run.y[:, -1] for run in (full, resumed, reset))
    direct, tensor, scalar = curvature(direct_exit)
    continued, *_ = curvature(continued_exit)
    restarted, *_ = curvature(reset_exit)
    np.testing.assert_allclose(direct_exit, continued_exit, rtol=1e-7, atol=1e-8)
    np.testing.assert_allclose(direct_exit[:2], reset_exit[:2], rtol=1e-8, atol=1e-9)
    for clock in (early, left, RESCALED_CUT, right, 0., end):
        checks(clock, full.sol(clock), local, material, left, right, h_unit, momentum_unit)
    sample = full.sol(np.r_[np.linspace(early, left, 501), np.linspace(left, end, 1501)])
    return {
        "outgoing_linear_tensor": direct_exit[0],
        "outgoing_third_harmonic": direct,
        "outgoing_tensor_term": tensor,
        "outgoing_scalar_geometry_term": scalar,
        "restart_full_state_curvature": continued,
        "reset_higher_orders_curvature": restarted,
        "maximum_second_order_metric_coefficient": float(np.max(abs(sample[[2, 3, 6]]))),
        "maximum_cubic_tensor_coefficient": float(np.max(abs(sample[[8, 10, 12]]))),
    }


def scan():
    receipt = json.loads((ROOT/"smooth-exterior-bridge.json").read_text())
    early, end, k, momentum_unit = (receipt[key] for key in (
        "tensor_input_phi", "tensor_output_phi", "fixed_comoving_k", "canonical_momentum_unit",
    ))
    h_unit = json.loads((ROOT/"tensor-state-transport.json").read_text())["fixed_hubble_unit"]
    outputs = {}
    for method in ("DOP853", "Radau"):
        rows = []
        for width in (.01, .02):
            material, left, right = prepare(method, width, early, end)
            _, _, volume, terms, _, _ = material(early)
            _, _, _, _, f, _, inverse_axis_sq, _ = terms
            unit_phase_momentum = volume*k*math.sqrt(f*inverse_axis_sq)/momentum_unit
            for phase, pair in (("displacement", (1., 0.)), ("velocity", (0., unit_phase_momentum))):
                result = simulate(material,left,right,early,end,k,h_unit,momentum_unit,method,pair)
                rows.append({"half_width":width,"phase":phase,"initial_pair":pair,**result})
        outputs[method] = rows
    for first, second in zip(*outputs.values(), strict=True):
        for column in ("outgoing_linear_tensor","outgoing_third_harmonic","reset_higher_orders_curvature"):
            assert math.isclose(first[column], second[column], rel_tol=3e-5, abs_tol=1e-7), (
                column, first[column], second[column],
            )
    return {"input_phi":early,"output_phi":end,"fixed_k":k,"results":outputs}


if __name__ == "__main__":
    print(json.dumps(scan(),indent=2,allow_nan=False))
