"""Response of the measured development-mock multipoles to an injected selection wave."""
import json
from pathlib import Path
import time

import numpy as np
from pypower import CatalogFFTPower


def diagnose(sample, cap, side, reference, data, weights, randoms, random_weights, edges):
    if sample != "mock1":
        raise ValueError("this calibration is restricted to designated development mock 1")
    start = time.monotonic()
    epsilon = 0.03
    cosine = np.cos(0.002 * data[:, 0])
    mean = np.average(cosine, weights=weights)
    wave = cosine - mean
    measurements = {}
    fixed = {}
    native = {}
    for multiplier in (-2, -1, 0, 1, 2):
        amplitude = multiplier * epsilon
        perturbed = weights * (1 + amplitude * wave)
        np.testing.assert_allclose(perturbed.sum(), weights.sum(), rtol=2e-14)
        pole = reference
        if multiplier:
            pole = CatalogFFTPower(
                data_positions1=data, data_weights1=perturbed,
                randoms_positions1=randoms, randoms_weights1=random_weights,
                edges=edges, ells=(0, 2), nmesh=96, boxsize=9000, boxcenter=np.zeros(3),
                los="firstpoint", position_type="pos", interlacing=2, resampler="tsc",
            ).poles
        np.testing.assert_array_equal(pole.nmodes, reference.nmodes)
        np.testing.assert_allclose(pole.k, reference.k, rtol=0, atol=1e-14)
        native[multiplier] = pole.power.real
        fixed[multiplier] = native[multiplier] * (pole.wnorm / reference.wnorm)
        measurements[multiplier] = dict(
            amplitude=amplitude, wnorm=float(pole.wnorm),
            shotnoise_nonorm=float(pole.shotnoise_nonorm),
            native_power=native[multiplier].tolist(), fixed_power=fixed[multiplier].tolist(),
        )
    # The weighted FKP field is affine in amplitude. With a fixed denominator
    # its shot-subtracted auto spectrum is quadratic (including the self pairs).
    linear = (fixed[1] - fixed[-1]) / 2
    quadratic = (fixed[1] + fixed[-1]) / 2 - fixed[0]
    residual = []
    for factor in (-2, 2):
        predicted = fixed[0] + factor * linear + factor**2 * quadratic
        residual.append(float(np.max(np.abs(fixed[factor] - predicted))))
        np.testing.assert_allclose(fixed[factor], predicted, rtol=1e-9, atol=1e-5)
    base = Path(__file__).parent
    record = dict(sample=sample, cap=cap, side=side, direction="ICRS Cartesian x",
                  k_h_Mpc=0.002, weighted_cosine_mean=float(mean), epsilon=epsilon,
                  k=reference.k.tolist(), nmodes=reference.nmodes.tolist(),
                  n_data=len(data), n_random=len(randoms), unit="(Mpc/h)^3",
                  measurements=measurements, max_quadratic_closure_error=residual,
                  seconds_excluding_catalog_and_reference=time.monotonic()-start)
    (base/f"injection-{cap}-{side}.json").write_text(json.dumps(record, indent=2)+"\n")
    return dict(cap=cap,side=side,max_abs_closure=max(residual))
