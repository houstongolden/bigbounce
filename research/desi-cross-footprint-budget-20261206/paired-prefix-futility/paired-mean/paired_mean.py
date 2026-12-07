"""Exploratory conditional precision of the difference between nested prefix means."""
import argparse
from fractions import Fraction as F
from hashlib import sha256
import json
from pathlib import Path

import numpy as np


def coefficient_check():
    # Exact weights and a direct covariance sum on two unequal small prefixes.
    w = [[F(int(i < 6 and j < 3), 18) - F(int(i < 4 and j < 4), 16)
          for j in range(4)] for i in range(6)]
    weights = [(i, j, w[i][j]) for i in range(6) for j in range(4)]
    direct = sum(a*b*(2*int(i == k) + 3*int(j == l) + 7*int(i == k and j == l))
                 for i, j, a in weights for k, l, b in weights)
    analytic = F(2)*(F(1, 6)+F(1, 4)-F(2, 6)) + F(3)*(F(1, 3)+F(1, 4)-F(2, 4))
    analytic += F(7)*(F(1, 18)+F(1, 16)-F(2, 24))
    assert direct == analytic

    full = [[F(int(j < 24), 1152) - F(int(i < 32), 1024) for j in range(32)]
            for i in range(48)]
    exact = [sum(sum(row)**2 for row in full), sum(sum(column)**2 for column in zip(*full)),
             sum(x*x for row in full for x in row)]
    assert exact == [F(1, 96), F(1, 96), F(5, 9216)]
    return exact


def analyze(path, coefficients):
    data = json.loads(path.read_text())
    cells = np.array(data["counts_minus_fkp_points"])
    assert cells.shape == (48,32,9) and np.isfinite(cells).all()
    rows, columns = cells.mean(axis=1), cells.mean(axis=0)
    residuals = cells - rows[:, None, :] - columns[None, :, :] + cells.mean(axis=(0,1))
    interaction = (residuals**2).sum(axis=(0,1)) / (47*31)
    qso = rows.var(axis=0,ddof=1) - interaction / 32
    lrg = columns.var(axis=0,ddof=1) - interaction / 48
    estimates = np.stack((qso,lrg,interaction))
    paired = np.asarray(coefficients,dtype=float) @ estimates
    independent = np.array([1/48+1/32, 1/24+1/32, 1/1152+1/1024]) @ estimates
    if not (np.isfinite(paired).all() and np.isfinite(independent).all()):
        raise ValueError("Nonfinite variance")
    defined = (paired > 0) & (independent > 0)
    differences = cells[:, :24].mean(axis=(0,1)) - cells[:32].mean(axis=(0,1))
    return {
        "source_sha256": sha256(path.read_bytes()).hexdigest(),
        "region": data["region"],
        "seed": data["seed"],
        "defined_shells": int(defined.sum()),
        "model_based_paired_to_independent_se": [
            float(np.sqrt(p/i)) if ok else None for p,i,ok in zip(paired,independent,defined)],
        "observed_delta_divided_by_paired_se": [
            float(d/np.sqrt(p)) if ok else None for d,p,ok in zip(differences,paired,defined)],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("banks", nargs="+", type=Path)
    args = parser.parse_args()
    coefficients = coefficient_check()
    print(json.dumps({"exact_difference_coefficients": [str(value) for value in coefficients],
                      "banks": [analyze(path,coefficients) for path in args.banks]}, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
