"""Project the instantaneous third-harmonic source at corrected scalar data."""
import json
import math

import numpy as np

from cubic_incoming_cutoff import CLOCKS, HALF_WIDTH, ROOT, prepare
from second_harmonic_response import auxiliary_sources
from tensor_feedback import tensor_sources


def projection(clock, factor, material, reference):
    _, _, volume, terms, _, _ = material(clock)
    d, c, b, delta, f, g, ai2, _ = terms
    assert f == g == 1. and d != 0 and c > 0
    ell = b - d
    k = factor * reference["fixed_comoving_k"] * math.sqrt(ai2)
    shift_z = (ell * delta + 4 * k**2) / d + delta
    phases = 2 * math.pi * np.arange(32) / 32
    amplitude = 2 * np.cos(phases)
    velocity = -2 * k * np.sin(phases)
    third = np.exp(-3j * phases)

    def sources(v, zeta=0., momentum_residual=0.):
        _, ha, hxi = auxiliary_sources(amplitude, v, k, f, g)
        scaled_momentum = (k**2 * amplitude**2 - v**2) / (4 * d) + momentum_residual
        lapse = (d * scaled_momentum + ha - ell * hxi) / c
        shift = scaled_momentum + shift_z * zeta - ell * lapse + hxi
        da, dm = tensor_sources(amplitude, v, k, f, g, (0., 0., 0.), (zeta, lapse, shift))[-1]
        return (np.mean((da + dm / (3j * k)) * third) / 2,
                np.mean((da - dm / (3j * k)) * third) / 2)

    plus, minus = sources(velocity)
    wkb_plus, _ = sources(velocity - d * amplitude)
    leading = k**2 * (1 / d - ell / c) / 8
    exact = leading - 1j * k * (1 + ell**2 / c) / 16
    momentum_effect = (sources(velocity, momentum_residual=k * amplitude**2)[0] - plus) / leading
    curvature_effect = (sources(velocity, zeta=amplitude**2)[0] - plus) / leading
    momentum_prediction = k * (1j * k * d / (2 * c) + (1 - ell * d / c) / 4) / leading
    np.testing.assert_allclose(momentum_effect, momentum_prediction, rtol=2e-12, atol=2e-12)
    np.testing.assert_allclose(curvature_effect, shift_z / (4 * leading), rtol=2e-12, atol=2e-12)
    wave_energy = velocity**2 + k**2 * amplitude**2
    seed_a = wave_energy * amplitude / (64 * c)
    seed_m = -3 * wave_energy * velocity / (64 * c)
    archived = (seed_a + seed_m / (3j * k)) / 2
    seed_fundamental = np.mean(archived * np.exp(1j * phases))
    seed_third = abs(np.mean(archived * third)) / abs(seed_fundamental)
    fourier_error = abs((plus - exact) / leading)
    assert fourier_error < 2e-12
    assert abs(minus / leading) < 2e-12
    assert seed_third < 2e-14
    return {
        "clock": clock,
        "factor": factor,
        "positive_source_over_leading": [float((plus / leading).real), float((plus / leading).imag)],
        "closed_form_relative_error": float(fourier_error),
        "relative_error_against_leading": float(abs(plus / leading - 1)),
        "first_wkb_velocity_relative_error_against_leading": float(abs(wkb_plus / leading - 1)),
        "counterrotating_source_over_leading": float(abs(minus / leading)),
        "archived_seed_third_over_its_fundamental": float(seed_third),
        "scalar_momentum_residual_effect_over_leading": float(abs(momentum_effect)),
        "scalar_curvature_residual_effect_over_leading": float(abs(curvature_effect)),
        "volume_times_transverse_rate": volume * d,
    }


def main():
    reference = json.loads((ROOT / "smooth-exterior-bridge.json").read_text())
    material, _, _ = prepare("DOP853", HALF_WIDTH, min(CLOCKS), reference["tensor_output_phi"])
    rows = [projection(clock, factor, material, reference) for factor in (0.8, 0.82) for clock in CLOCKS]
    print(json.dumps(rows, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
