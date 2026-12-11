"""Check the exact kinetic scalar slaving and the leading tensor dressings."""
from fractions import Fraction as Q
import itertools
import json
import math

import numpy as np

from cubic_incoming_cutoff import CLOCKS, HALF_WIDTH, ROOT, prepare
from second_harmonic_response import auxiliary_sources
from tensor_feedback import tensor_sources


def linear_rate(d, k):
    return 1j*k - d + 1j*d*d/(2*k) + d**3/k**2


def kinetic_scalar_momentum(amplitude, velocity, d, ell, k, u):
    return ((k*amplitude)**2 - velocity**2 + (d + ell)*amplitude*velocity) / (4*d) / u


def kinetic_boundary(amplitude, velocity, d, ell, k, u):
    """Particular seed with zero independently specified scalar and tensor modes."""
    rate = linear_rate(d, k)
    z = (amplitude + 1j*(rate.real*amplitude - velocity)/rate.imag) / 2
    z_bar = z.conjugate()
    q_plus = z**3/24 - z_bar**3/48
    q_plus += abs(z)**2 * ((1j*k/(16*d) + 1/32)*z_bar + 5*z/32)
    return (0., kinetic_scalar_momentum(amplitude, velocity, d, ell, k, u),
            2*q_plus.real, -6*k*q_plus.imag/u)


def scalar_identity(d, ell, k, amplitude, velocity):
    """Substitute the candidate into the original shifted scalar equations."""
    c = d * (d + 2*ell)
    delta = ell - d
    three_h = 2*d + ell
    j = ell*delta + 4*k*k
    m = ((k*amplitude)**2 - velocity**2 + (d + ell)*amplitude*velocity) / (4*d)
    hz, ha, hxi = auxiliary_sources(amplitude, velocity, k, Q(1), Q(1))
    lapse = (d*m + ha - ell*hxi)/c
    assert d*lapse + hxi == 0
    shift = m - ell*lapse + hxi
    assert lapse == amplitude*velocity / (4*d)
    assert shift == ((k*amplitude)**2 - velocity**2) / (4*d)
    d_dot, ell_dot, k_dot = -three_h*d, -three_h*ell, -ell*k
    v_dot = -three_h*velocity - k*k*amplitude
    derivative = (2*k*k_dot*amplitude**2 + 2*k*k*amplitude*velocity - 2*velocity*v_dot
                  + (d_dot + ell_dot)*amplitude*velocity
                  + (d + ell)*(velocity**2 + amplitude*v_dot)) / (4*d) - d_dot*m/d
    direct = -(delta + three_h)*m - (delta + j/d)*hxi - hz
    assert derivative == direct
    da, dm = tensor_sources(amplitude, velocity, k, Q(1), Q(1), (0, 0, 0), (0, lapse, shift))[-1]
    energy = velocity**2 + (k*amplitude)**2
    assert da == amplitude*energy/(16*d) and dm == -3*velocity*energy/(16*d)


def spectrum(d, k):
    # Evaluate a local WKB phase family, rather than integrating the truncated seed.
    phase = np.exp(2j * math.pi * np.arange(32) / 32)
    rate = linear_rate(d, k)
    amplitude = 2*phase.real
    velocity = 2*(rate*phase).real
    energy = velocity**2 + (k*amplitude)**2
    normalized_velocity = velocity/(1j*k)
    plus = energy * (amplitude - normalized_velocity) / (32*d)
    minus = energy * (amplitude + normalized_velocity) / (32*d)
    plus_third = np.mean(plus*phase.conj()**3)
    minus_third = np.mean(minus*phase.conj()**3)
    plus_negative_first = np.mean(plus*phase)
    minus_negative_first = np.mean(minus*phase)
    plus_seed, minus_seed = 1/24, -1/48
    plus_defect = 3*rate*plus_seed - (3j*k - d)*plus_seed - d*minus_seed - plus_third
    minus_defect = 3*rate*minus_seed - (-3j*k - d)*minus_seed - d*plus_seed - minus_third
    mixed_rate = rate + 2*rate.conjugate()
    mixed_plus, mixed_minus = 1j*k/(16*d) + 1/32, 5/32
    mixed_plus_defect = (mixed_rate - 3j*k + d)*mixed_plus + 1j*k/8
    mixed_plus_defect -= d*mixed_minus + plus_negative_first
    mixed_minus_defect = (mixed_rate + 3j*k + d)*mixed_minus - d*mixed_plus - minus_negative_first
    return {
        "k_over_abs_d": k/abs(d),
        "instantaneous_positive_third_error": float(abs(plus_third/(-d/16) - 1)),
        "negative_branch_positive_third_error": float(abs(minus_third/(-1j*k/8) - 1)),
        "mixed_negative_fundamental_error": float(abs(plus_negative_first/(k*k/(4*d)) - 1)),
        "positive_third_seed_defect_over_abs_d": float(abs(plus_defect/d)),
        "negative_branch_seed_defect_over_k": float(abs(minus_defect/k)),
        "mixed_positive_branch_defect_over_k": float(abs(mixed_plus_defect/k)),
        "mixed_negative_branch_defect_over_k": float(abs(mixed_minus_defect/k)),
    }


def main():
    samples = list(itertools.product((Q(-1), Q(-7, 13)), (Q(-1, 4), Q(-11, 7)),
                                     (Q(3), Q(23, 5)), (Q(-2), Q(0), Q(7, 3)),
                                     (Q(-8, 7), Q(0), Q(9, 2), Q(4))))
    for case in samples:
        scalar_identity(*case)
    exact_scaling = [spectrum(-1., k) for k in (100., 200., 400., 800.)]
    for before, after in zip(exact_scaling, exact_scaling[1:]):
        for key in before.keys() - {"k_over_abs_d"}:
            assert after[key] < 0.52*before[key], (key, before, after)
    ref = json.loads((ROOT / "smooth-exterior-bridge.json").read_text())
    material, _, _ = prepare("DOP853", HALF_WIDTH, min(CLOCKS), ref["tensor_output_phi"])
    finite = []
    for clock in CLOCKS:
        _, _, volume, terms, _, _ = material(clock)
        d, c, b, _, f, g, ai2, _ = terms
        assert f == g == 1.
        ell = b - d
        for factor in (0.8, 0.82):
            k = factor * ref["fixed_comoving_k"] * math.sqrt(ai2)
            finite.append({"clock": clock, "factor": factor,
                           "kinetic_constraint_fractional_defect": abs(c/(d*(d + 2*ell)) - 1),
                           "v_times_d": volume*d, **spectrum(d, k)})
    print(json.dumps({"exact_rational_cases": len(samples), "exact_scaling": exact_scaling,
                      "kinetic_formula_at_modeled_slices": finite}, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
