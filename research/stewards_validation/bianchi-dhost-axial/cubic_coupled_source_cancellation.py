"""Check the leading coupled scalar cancellation in the third tensor harmonic."""
import json
import math
from typing import NamedTuple

import numpy as np

from axial_dhost import matter
from cubic_incoming_cutoff import CLOCKS, HALF_WIDTH, ROOT, prepare
from second_harmonic_response import auxiliary_sources
from tensor_feedback import tensor_sources


class Exterior(NamedTuple):
    d: float
    ell: float
    c: float
    c_dot: float
    k: float


def projected_source(frame, amplitude, velocity, curvature, momentum):
    d, ell, c, _, k = frame
    delta = ell - d
    j = ell * delta + 4 * k**2
    _, ha, hxi = auxiliary_sources(amplitude, velocity, k, 1., 1.)
    lapse = (d * momentum + ha - ell * hxi) / c
    shift = momentum + (j / d + delta) * curvature - ell * lapse + hxi
    da, dm = tensor_sources(amplitude, velocity, k, 1., 1., (0., 0., 0.), (curvature, lapse, shift))[-1]
    return (da + dm / (3j * k)) / 2


def check(frame, curvature_coefficient):
    d, ell, c, c_dot, k = frame
    delta = ell - d
    three_h = 2*d + ell
    j = ell*delta + 4*k**2
    d_dot = -c + delta*d
    ell_dot = -c - delta*(d + ell)
    k_dot = -ell*k
    v = 1j*k - d
    b = (3 + ell/d) / 4 + 2*c*curvature_coefficient/d**2
    b_dot = (ell_dot - ell*d_dot/d) / (4*d)
    b_dot += 2 * curvature_coefficient * (c_dot - 2*c*d_dot/d) / d**2
    momentum = k**2/(2*d) + 1j*k*b
    momentum_dot = k*k_dot/d - k**2*d_dot/(2*d**2) + 1j*(k_dot*b + k*b_dot)
    momentum_dot += 2*v*momentum
    hz, ha, hxi = auxiliary_sources(1., v, k, 1., 1.)
    lapse = (d*momentum + ha - ell*hxi) / c
    z_dot_rhs = delta*curvature_coefficient + d*lapse + hxi
    m_dot_rhs = -(c/d**2)*(4*k**2 + delta**2)*curvature_coefficient
    m_dot_rhs -= (delta + three_h)*momentum + (delta + j/d)*hxi + hz

    leading = k**2 * (1/d - ell/c) / 8
    source = projected_source(frame, 1., v, curvature_coefficient, momentum)
    frozen = projected_source(frame, 1., v, 0., (k**2 - v**2)/(4*d))
    phases = np.exp(2j * math.pi * np.arange(32) / 32)
    real_source = projected_source(frame, 2*phases.real, 2*(v*phases).real,
                                   2*(curvature_coefficient*phases**2).real,
                                   2*(momentum*phases**2).real)
    fourier_error = abs(np.mean(real_source * phases.conj()**3) - source) / abs(leading)
    assert fourier_error < 3e-12
    return {
        "curvature_coefficient": curvature_coefficient,
        "k_over_abs_d": k / abs(d),
        "scalar_curvature_defect_over_k": float(abs(z_dot_rhs - 2*v*curvature_coefficient) / k),
        "scalar_momentum_defect_over_k_squared": float(abs(m_dot_rhs - momentum_dot) / k**2),
        "prescribed_boundary_source_over_previous_leading": float(abs(frozen / leading)),
        "coupled_source_over_previous_leading": float(abs(source / leading)),
        "fourier_error_over_previous_leading": float(fourier_error),
    }


def check_next_kinetic_order(frame, g, h_over_d):
    d, ell, c, _, k = frame
    three_h = 2*d + ell
    delta = ell - d
    j = ell * delta + 4*k**2
    a = c/d**2
    d_dot, ell_dot, k_dot = -three_h*d, -three_h*ell, -ell*k
    v = 1j*k - d + 1j*d**2/(2*k)
    g_dot = d*g
    h, h_dot = h_over_d*d, h_over_d*d_dot
    b = (3 + ell/d)/4 + 2*a*g
    b_dot = 2*a*g_dot
    n = -a*ell*g - (d + ell)/4 - 2*a*h
    n_dot = -a*(ell_dot*g + ell*g_dot) - (d_dot + ell_dot)/4 - 2*a*h_dot
    curvature = g + 1j*h/k
    curvature_dot = 2*v*curvature + g_dot + 1j*(h_dot/k - h*k_dot/k**2)
    momentum = k**2/(2*d) + 1j*k*b + n
    momentum_dot = 2*v*momentum + k*k_dot/d - k**2*d_dot/(2*d**2)
    momentum_dot += 1j*(k_dot*b + k*b_dot) + n_dot
    hz, ha, hxi = auxiliary_sources(1., v, k, 1., 1.)
    lapse = (d*momentum + ha - ell*hxi)/c
    z_dot_rhs = delta*curvature + d*lapse + hxi
    m_dot_rhs = -(c/d**2)*(4*k**2 + delta**2)*curvature
    m_dot_rhs -= (delta + three_h)*momentum + (delta + j/d)*hxi + hz
    source = projected_source(frame, 1., v, curvature, momentum)
    return {
        "g": g,
        "h_over_d": h_over_d,
        "k_over_abs_d": k/abs(d),
        "source_over_i_k": [(source/(1j*k)).real, (source/(1j*k)).imag],
        "source_error_over_k": abs(source/(1j*k) - g/2),
        "scalar_curvature_residual_over_abs_d": abs(z_dot_rhs - curvature_dot)/abs(d),
        "scalar_momentum_residual_over_k_d": abs(m_dot_rhs - momentum_dot)/(k*abs(d)),
    }


def main():
    reference = json.loads((ROOT / "smooth-exterior-bridge.json").read_text())
    material, _, _ = prepare("DOP853", HALF_WIDTH, min(CLOCKS), reference["tensor_output_phi"])
    sampled = []
    for clock in CLOCKS:
        h, y, _, terms, point, _ = material(clock)
        d, c, b, _, f, g, ai2, _ = terms
        assert f == g == 1.
        _, _, potential, gradient = matter(clock)
        c_dot = -6*h*c - y*point[5]*gradient/potential
        for factor in (0.8, 0.82):
            k = factor * reference["fixed_comoving_k"] * math.sqrt(ai2)
            frame = Exterior(d, b-d, c, c_dot, k)
            for curvature in (-0.5, 0., 0.5):
                sampled.append({"clock": clock, "factor": factor, **check(frame, curvature)})

    kinetic_scaling = []
    for rate_ratio in (0.1, 1., 3.):
        d, ell = -1., -rate_ratio
        c = d*(d + 2*ell)
        for curvature in (-0.5, 0., 0.5):
            cases = [check(Exterior(d, ell, c, -2*(2*d + ell)*c, k), curvature) for k in (1e3, 2e3)]
            for key in ("scalar_curvature_defect_over_k", "scalar_momentum_defect_over_k_squared",
                        "coupled_source_over_previous_leading"):
                assert cases[1][key] <= 0.52*cases[0][key], (rate_ratio, curvature, key, cases)
            kinetic_scaling.append({"ell_over_d": rate_ratio, "samples": cases})
    next_order = []
    for rate_ratio in (0.1, 1., 3.):
        d, ell = -1., -rate_ratio
        c = d*(d + 2*ell)
        for g in (-0.5, 0., 0.5):
            for h_over_d in (-1/3, 0., 1/3):
                cases = [check_next_kinetic_order(Exterior(d, ell, c, -2*(2*d + ell)*c, k), g, h_over_d)
                         for k in (1e3, 2e3)]
                for key in ("source_error_over_k", "scalar_curvature_residual_over_abs_d",
                            "scalar_momentum_residual_over_k_d"):
                    assert cases[1][key] < 0.53*cases[0][key] + 1e-9, (rate_ratio, g, h_over_d, key, cases)
                next_order.append({"ell_over_d": rate_ratio, "samples": cases})
    print(json.dumps({"modeled_exterior": sampled, "exact_kinetic_scaling": kinetic_scaling,
                      "exact_kinetic_next_order": next_order}, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
