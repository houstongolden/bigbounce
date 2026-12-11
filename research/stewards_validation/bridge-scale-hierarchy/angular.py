"""Compute spin-zero and spin-two thresholds in the isolated fixed-metric scalar."""
import itertools
import json
import math
from pathlib import Path

import numpy as np
from scipy.optimize import brentq
from numpy.polynomial.legendre import leggauss

from audit import bridge_background, curvature_scale, isolate_scalar, parse_archive


def full_tree_amplitude(x, mu):
    """Return the tree amplitude divided by 2 B K^4/Z^2 for K=B=Z=1."""
    energy = math.sqrt(x)
    a = np.array([0., 0., 1.])
    b = np.array([math.sqrt(1 - mu * mu), 0., mu])
    legs = [(energy, a), (energy, -a), (-energy, -b), (-energy, b)]
    coupling = math.sqrt((1 - x) / 2)
    channels = [(0, 1, 2, 3), (0, 2, 1, 3), (0, 3, 1, 2)]

    def contraction(u, v):
        return u[0] * v[0] - u[1] @ v[1]

    def vertex(*momenta):
        frequencies = [a[0] for a in momenta]
        mixed = sum(momenta[i][0] * (momenta[j][1] @ momenta[k][1])
                    for i, j, k in [(0, 1, 2), (1, 0, 2), (2, 0, 1)])
        return -2 * coupling * (3 * math.prod(frequencies) - mixed)

    contact = sum(2 * contraction(legs[i], legs[j]) * contraction(legs[k], legs[l])
                  for i, j, k, l in channels)
    exchange = []
    for i, j, k, l in channels:
        omega = legs[i][0] + legs[j][0]
        p = legs[i][1] + legs[j][1]
        denominator = omega**2 - x * (p @ p)
        exchange.append(vertex(legs[i], legs[j], (-omega, -p))
                        * vertex(legs[k], legs[l], (omega, p)) / denominator)
    assert max(abs(exchange[i]) for i in (1, 2)) < 1e-12
    return (contact + sum(exchange)) / 2


def ratio_02(x):
    return (5 / 4) * (3 * x - 1)**2 * (3 * x + 2)


def verify_projection():
    angles, weights = leggauss(24)
    for x in (.000001, .001, .03, .1, 1/3, .6, 1.):
        values = np.array([full_tree_amplitude(x, angle) for angle in angles])
        expected = 2 * angles**2 - 3 * x + 9 * x**3
        assert np.max(np.abs(values - expected)) < 1e-12
        projected = weights * values
        assert math.isclose(float(sum(projected)), float(sum(projected * (3*angles**2-1)/2)) * ratio_02(x),
                            rel_tol=1e-10, abs_tol=1e-12)
        assert abs(float(sum(projected * (35*angles**4-30*angles**2+3)/8))) < 1e-12


def find_limits(source, method, width, published):
    sample, axis, _, _, _, _, k = bridge_background(source, method, width)
    results = []
    for boundary in published["fixed_metric_scalar_boundaries"]:
        zero = boundary["phi_px_zero"]
        sign = boundary["positive_side"]
        recorded = boundary["curvature_scale_crossing"]
        def scales(phi):
            state = sample(phi)
            R = curvature_scale(state["H"], state["shear"], state["dH"], state["ds"])
            estimate = isolate_scalar(state, k * math.exp(-axis(phi)), R)
            if estimate["status"] != "isolated tree estimate":
                return 0., 0., None
            x = (estimate["threshold_energy"] / estimate["threshold_momentum"])**2
            ratio = ratio_02(x)
            E2 = estimate["threshold_energy_over_curvature"]
            return E2, E2 / ratio**.25 if ratio else math.inf, ratio

        far = zero + sign*.001
        interval = sorted((zero + sign*1e-9, far))
        phi_0 = brentq(lambda phi: scales(phi)[1] - 1, *interval, xtol=1e-14)
        phi_2 = brentq(lambda phi: scales(phi)[0] - 1, *interval, xtol=1e-14)
        assert abs(phi_2 - recorded["phi"]) <= 1e-12
        results.append({"boundary":zero, "phi_spin_0":phi_0, "phi_spin_2":phi_2,
                        "spin_0_distance_factor":abs((phi_0-zero) / (phi_2-zero)),
                        "absolute_a0_over_a2_at_phi_spin_0":scales(phi_0)[2],
                        "E0_over_curvature_at_phi_spin_2":scales(phi_2)[1]})
    return {"solver":method, "width":width, "crossings":results}


if __name__ == "__main__":
    verify_projection()
    source = parse_archive(__doc__)
    archived = json.loads(Path(__file__).with_name("receipt.json").read_text())
    print(json.dumps([find_limits(source, method, width, next(
        row for row in archived if row["method"] == method and row["width"] == width
    )) for method, width in itertools.product(("DOP853", "Radau"), (.01, .02))], indent=2))
