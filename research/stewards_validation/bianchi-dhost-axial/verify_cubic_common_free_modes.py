"""Cross-check repeated-root perturbations by stationary points in tangent charts."""
import argparse
from itertools import combinations
import json
from pathlib import Path

import numpy as np
from numpy.polynomial import Polynomial


def interior_roots(polynomial):
    return [float(root.real) for root in polynomial.roots() if abs(root.imag) < 1e-8 and abs(root.real) < 1.]


def chart_minimum(baseline, responses):
    f = Polynomial(baseline)
    modes = [Polynomial(row) for row in responses]
    slopes = [mode.deriv() for mode in modes]
    # Squared constrained minimum via the Gram determinant in sum-of-squares form.
    numerators = [f*slope - f.deriv()*mode for mode, slope in zip(modes, slopes, strict=True)]
    minors = [modes[i]*slopes[j] - modes[j]*slopes[i] for i, j in combinations(range(len(modes)), 2)]
    numerator = sum(term**2 for term in numerators)
    denominator = sum(term**2 for term in minors)
    gram_points = [-1., 1., *interior_roots(denominator.deriv())]
    gram_scale = [sum(term(t)**2 for term in minors) for t in gram_points]
    assert min(gram_scale) > 1e-12*max(gram_scale), "mode matrix loses rank in tangent chart"
    numerator /= max(abs(numerator.coef))
    denominator /= max(abs(denominator.coef))
    stationarity = numerator.deriv()*denominator - numerator*denominator.deriv()
    candidates = [-1., 0., 1., *interior_roots(stationarity)]

    def perturbation(t):
        matrix = np.array([[mode(t) for mode in modes], [slope(t) for slope in slopes]])
        return np.linalg.lstsq(matrix, -np.array([f(t), f.deriv()(t)]), rcond=None)[0]

    minimum = min(candidates, key=lambda t: np.linalg.norm(perturbation(t)))
    mode_amplitudes = perturbation(minimum)
    curve = f + sum(weight*mode for weight, mode in zip(mode_amplitudes, modes, strict=True))
    assert abs(curve.deriv(2)(minimum)) > 1e-6*max(abs(curve.coef)), "repeated root is not double"
    return {"norm": float(np.linalg.norm(mode_amplitudes)), "tangent": minimum,
            "relative_gram_floor": min(gram_scale)/max(gram_scale), "candidates_checked": len(candidates)}


def verify(analysis, baseline):
    responses = np.asarray(analysis["response_basis"])
    result = []
    for fitted, old in zip(baseline["maps"], analysis["root_change_estimates"], strict=True):
        f = fitted["basis"]
        charts = [chart_minimum(f, responses), chart_minimum(f[::-1], responses[:, ::-1])]
        norm = min(chart["norm"] for chart in charts)
        np.testing.assert_allclose(norm, old["norm"], rtol=5e-7)
        result.append({"start": fitted["clock"], "minimum_in_two_charts": norm, "charts": charts})
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("analysis", type=Path)
    parser.add_argument("baseline", type=Path)
    args = parser.parse_args()
    print(json.dumps(verify(json.loads(args.analysis.read_text()), json.loads(args.baseline.read_text())),
                     indent=2, allow_nan=False))
