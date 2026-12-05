"""Construct feasible comparison distributions and lower-bound honest contrast-set size."""
import csv
from decimal import Decimal, localcontext
import json
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares
from scipy.special import ndtr, ndtri

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from nonlinear_coverage import P, coefficients, jacobian, templates, value

GRID = np.arange(-1500, 1501, 10)
TRUTHS = [(2.3, 2.6, 0, 0), (2.3, 2.6, -50, 50), (P, 2.6, -50, 50), (P, P, 0, 0)]
Z95 = ndtri(.95)


def witness(matrix, center, biases, amplitudes):
    def params(b):
        return [b[0], amplitudes[0]/100, b[1], amplitudes[1]/100]

    def residual(b):
        return value(matrix, params(b)) - center

    def derivative(b):
        return jacobian(matrix, params(b))[:, [0, 2]]

    best = np.array(biases)
    distance = np.linalg.norm(residual(best))
    if distance > 1e-9:
        fit = least_squares(residual, best, jac=derivative, bounds=(1.5, 4.5), max_nfev=60)
        candidate = np.linalg.norm(residual(fit.x))
        if candidate < distance:
            best, distance = fit.x, candidate
    return distance, best


def evaluate():
    matrix, windows, operator = templates()
    decimal_matrix = [[Decimal.from_float(float(m)) for m in row] for row in matrix]
    records, summary = [], []
    for case, (bl, bh, fl, fh) in enumerate(TRUTHS):
        center = value(matrix, [bl, fl/100, bh, fh/100])
        low, high = [np.stack([block @ coefficients(b, f/100)[0] for f in GRID])
                     for block, b in [(matrix[:, :6], bl), (matrix[:, 6:], bh)]]
        norms = np.linalg.norm(low[:, None, :] + high[None, :, :] - center, axis=2)
        bounds = []
        for delta in range(-3000, 3001, 10):
            shift = delta//10
            idx = np.arange(max(0, -shift), min(len(GRID), len(GRID)-shift))
            shortlist = idx[np.argsort(norms[idx, idx+shift], kind="stable")[:3]]
            witnesses = []
            for i in shortlist:
                f1, f2 = int(GRID[i]), int(GRID[i+shift])
                d, b = witness(matrix, center, [bl, bh], [f1, f2])
                witnesses.append((d, f1, f2, *b))
            d, f1, f2, b1, b2 = min(witnesses)
            assert f2-f1 == delta and 1.5 <= b1 <= 4.5 and 1.5 <= b2 <= 4.5
            # Independent high-precision reconstruction, including on arm64 macOS.
            def terms(b, f):
                bias = Decimal.from_float(float(b))
                u = Decimal(f)*(bias-Decimal.from_float(float(P)))
                return (bias*bias, bias*u, u*u, bias, u, Decimal(1))
            with localcontext() as context:
                context.prec = 55
                alt = terms(b1, f1) + terms(b2, f2)
                ref = terms(bl, fl) + terms(bh, fh)
                diff = [a-r for a,r in zip(alt, ref)]
                residual = [sum(m*c for m,c in zip(row,diff)) for row in decimal_matrix]
                checked = float(sum(v*v for v in residual).sqrt())
            np.testing.assert_allclose(checked, d, atol=1e-9, rtol=1e-10)
            bound = float(ndtr(Z95 - max(d, checked) - 1e-8))
            bounds.append(bound)
            records.append([case, delta, f1, f2, b1, b2, checked, bound])
        summary.append(dict(truth=[bl,bh,fl,fh],expected_fraction_lower_bound=np.mean(bounds),
                            expected_count_lower_bound=sum(bounds),differences=len(bounds)))
    np.testing.assert_allclose(summary[-1]['expected_fraction_lower_bound'], .95, atol=1e-8)
    assert summary[2]['expected_count_lower_bound'] >= (.95-1e-8)*301
    with (HERE/'witnesses.csv').open('w', newline='') as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(['case','contrast','f_low','f_high','b_low','b_high','distance','inclusion_floor'])
        writer.writerows(records)
    return dict(protocol='59dabde8',window_sha256=windows,operator_sha256=operator,results=summary)


if __name__ == '__main__':
    report = evaluate()
    (HERE/'results.json').write_text(json.dumps(report, indent=2, allow_nan=False)+'\n')
    print(json.dumps(report['results'], indent=2))
