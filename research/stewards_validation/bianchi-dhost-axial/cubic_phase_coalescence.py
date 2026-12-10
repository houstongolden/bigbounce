"""Track mergers of classical phase zeros as inherited higher orders are scaled."""
import json
import math

import numpy as np
from numpy.polynomial import Polynomial

from cubic_phase_history import ROOT, EARLY, MATCH, configuration, integrate, curvature
from cubic_phase_map import angular_value, zeros_in_half_turn


def lineage(row):
    fresh, carried = (np.array(row["results"][mode]["coefficients"]) for mode in ("fresh", "history"))
    return fresh, carried-fresh


def discriminant_path(fresh, difference):
    a, b, c, d = [Polynomial([x,y]) for x,y in zip(fresh, difference, strict=True)]
    return b*b*c*c-4*a*c**3-4*b**3*d-27*a*a*d*d+18*a*b*c*d


def direct_at(factor, weight, theta, model):
    _, rhs, transfer, scale, end, _, _ = configuration(factor)
    target = np.array([math.cos(theta), scale*math.sin(theta)])
    earlier = np.linalg.solve(transfer, target)
    transported = integrate(rhs, (EARLY,MATCH), np.r_[earlier, np.zeros(12)], "DOP853").y[:, -1]
    np.testing.assert_allclose(transported[:2]/[1.,scale], target/[1.,scale],
                               rtol=8e-9, atol=8e-9)
    state = np.r_[target, weight*transported[2:]]
    final = integrate(rhs, (MATCH,end), state, "DOP853").y[:, -1]
    measured = float(curvature(final)[0])
    np.testing.assert_allclose(measured, model, rtol=4e-7, atol=3e-5)
    return {"weight": weight, "theta": theta, "direct": measured, "cubic": model}


def characterize(row, directly):
    fresh, delta = lineage(row)
    # A linear vertical-axis coefficient with equal nonzero signs at both
    # endpoints never crosses the tangent chart pole in the selected range.
    assert fresh[-1]*(fresh+delta)[-1] > 0
    disc = discriminant_path(fresh, delta)
    weights = [float(root.real) for root in disc.roots() if abs(root.imag)<1e-10 and 0<root.real<1]
    transitions = []
    for weight in sorted(weights):
        coefficients = fresh + weight*delta
        poly = Polynomial(coefficients)
        real_stationary = [float(x.real) for x in poly.deriv().roots() if abs(x.imag)<1e-10]
        tangent = min(real_stationary, key=lambda root: abs(poly(root)))
        theta = math.atan(tangent) % math.pi
        scale = max(abs(coefficients))
        np.testing.assert_allclose(angular_value(coefficients,theta), 0., atol=2e-10*scale)
        angular_curvature = float(poly.deriv(2)(tangent)/math.cos(theta))
        weight_slope = angular_value(delta,theta)
        assert abs(angular_curvature) > 1e-6*scale and abs(weight_slope) > 1e-6*scale
        assert disc.deriv()(weight) != 0
        split = -2*weight_slope/angular_curvature
        splits = []
        for step in (1e-2, 1e-3, 1e-4, 1e-5):
            side = math.copysign(step,split)
            roots = zeros_in_half_turn(fresh+(weight+side)*delta)
            pair = sorted(sorted(roots, key=lambda angle: abs(angle-theta))[:2])
            assert len(roots) == 3
            assert len(zeros_in_half_turn(fresh+(weight-side)*delta)) == 1
            half_separation = (pair[1]-pair[0])/2
            splits.append({"offset": side, "left_theta": pair[0], "right_theta": pair[1],
                           "half_separation_over_sqrt_offset": half_separation/math.sqrt(step)})
        np.testing.assert_allclose(splits[-1]["half_separation_over_sqrt_offset"], math.sqrt(abs(split)), rtol=4e-4)
        probes = [
            direct_at(row["wavenumber_factor"], weight+offset, theta,
                      angular_value(fresh+(weight+offset)*delta, theta))
            for offset in (-.001, 0., .001)
        ] if directly else []
        if directly:
            assert probes[0]["direct"]*probes[-1]["direct"] < 0
        transitions.append({"weight": weight, "theta": theta,
                            "angular_curvature": angular_curvature,
                            "weight_slope": weight_slope,
                            "predicted_splitting_coefficient": math.sqrt(abs(split)),
                            "splits": splits, "direct_probes": probes})
    return {"wavenumber_factor": row["wavenumber_factor"], "transitions": transitions}


if __name__ == "__main__":
    data = json.loads((ROOT/"cubic-phase-history.json").read_text())
    primary = [characterize(row, True) for row in data]
    independent = json.loads((ROOT/"cubic-phase-history-lsoda.json").read_text())
    check = characterize(independent, False)["transitions"][0]
    reference = primary[0]["transitions"][0]
    np.testing.assert_allclose([check["weight"],check["theta"]],
                               [reference["weight"],reference["theta"]], rtol=0., atol=3e-7)
    print(json.dumps({"DOP853": primary, "independent_longer_mode": check}, indent=2, allow_nan=False))
