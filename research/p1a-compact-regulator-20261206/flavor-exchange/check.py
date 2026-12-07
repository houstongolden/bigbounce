"""Check the flavor-routed Fierz row and scalar Wick trace in Paper 1A."""
from collections import defaultdict
from fractions import Fraction
import json
import math
from itertools import product

import numpy as np


def gamma_matrices(signature):
    pauli = (
        np.array([[0, 1], [1, 0]]),
        np.array([[0, -1j], [1j, 0]]),
        np.diag([1, -1]),
    )
    zero = np.zeros((2, 2))
    gamma = [np.diag([1, 1, -1, -1])] + [
        np.block([[zero, sigma], [-sigma, zero]]) for sigma in pauli
    ]
    if signature == -1:
        gamma = [1j * matrix for matrix in gamma]
    metric = [signature, -signature, -signature, -signature]
    unit = np.eye(4)
    for mu, nu in product(range(4), repeat=2):
        expected = 2 * metric[mu] * unit if mu == nu else np.zeros_like(unit)
        assert np.array_equal(gamma[mu] @ gamma[nu] + gamma[nu] @ gamma[mu], expected)
    gamma5 = 1j * gamma[0] @ gamma[1] @ gamma[2] @ gamma[3]
    axial = [matrix @ gamma5 for matrix in gamma]
    assert np.array_equal(sum(sign * matrix @ matrix for matrix, sign in zip(axial, metric)), -4 * unit)
    return gamma, gamma5, axial, metric


def add_bilinear_product(polynomial, n, flavor, matrices, weight):
    i, j, k, l = flavor
    left, right = matrices
    for a, b in zip(*np.nonzero(left)):
        for c, d in zip(*np.nonzero(right)):
            indices = (4*i+a, 4*n+4*j+b, 4*k+c, 4*n+4*l+d)
            if len(set(indices)) != 4:
                continue
            swaps = sum(indices[x] > indices[y] for x in range(4) for y in range(x+1, 4))
            polynomial[tuple(sorted(indices))] += (-1)**swaps * weight * left[a,b] * right[c,d]


def compact(poly):
    return {key: coefficient for key, coefficient in poly.items() if coefficient != 0}


def polynomials(n, signature):
    gamma, gamma5, axial, metric = gamma_matrices(signature)
    unit = np.eye(4)
    original, exchange = defaultdict(complex), defaultdict(complex)
    scalar, singlet = defaultdict(complex), defaultdict(complex)
    for i, j in product(range(n), repeat=2):
        direct, swapped = (i,i,j,j), (i,j,j,i)
        for vector, axial_vector, sign in zip(gamma, axial, metric):
            add_bilinear_product(original, n, direct, (axial_vector, axial_vector), 2*sign)
            add_bilinear_product(exchange, n, swapped, (vector, vector), sign)
            add_bilinear_product(exchange, n, swapped, (axial_vector, axial_vector), sign)
        add_bilinear_product(exchange, n, swapped, (unit, unit), 2)
        add_bilinear_product(exchange, n, swapped, (gamma5, gamma5), -2)
        add_bilinear_product(scalar, n, swapped, (unit, unit), 2)
        add_bilinear_product(singlet, n, direct, (unit, unit), 2)
    original, exchange = compact(original), compact(exchange)
    assert original == exchange
    assert (compact(scalar) == compact(singlet)) == (n == 1)
    return original


def axial_wick(poly, condensate):
    # The exterior polynomial has all bars first. Pair each bar with a psi.
    n = len(condensate)
    contractions = np.kron(condensate.T, np.eye(4)) / 4
    value = 0j
    for (a,b,c,d), coefficient in poly.items():
        c -= 4*n
        d -= 4*n
        value += coefficient * (contractions[a,d]*contractions[b,c] - contractions[a,c]*contractions[b,d])
    return value / 2  # polynomial was stored at twice the contact coefficient


def main():
    tests = []
    backgrounds = (
        np.array([[1]]),
        np.array([[1, 1+1j], [1-1j, -1]]),
        np.array([[2, 1, 1j], [1, -1, 2], [-1j, 2, 1]]),
    )
    for signature in (1, -1):
        for c in backgrounds:
            n = len(c)
            poly = polynomials(n, signature)
            exchange = np.trace(c @ c)
            singlet = np.trace(c)**2
            assert axial_wick(poly, c) == exchange
            tests.append({
                "metric_time_sign": signature, "internal_dirac_labels": n,
                "nonzero_axial_grassmann_coefficients": len(poly),
                "axial_wick_contraction": float(exchange.real),
                "squared_singlet_condensate": float(singlet.real),
            })

    rows = []
    for n in (1, 3, 9):
        rows.append({
            "internal_dirac_labels": n,
            "flavor_summed_axial_exchange_ratio": 3 / (4*math.pi),
            "separate_scalar_singlet_ratio": 3*n / (4*math.pi),
        })
    print(json.dumps({
        "clifford_and_grassmann_checks": tests,
        "scalar_exchange_weight_relative_to_axial_contact": str(Fraction(1)),
        "contact_over_kappa_in_einstein_cartan_limit": str(Fraction(-3,16)),
        "ceiling_magnitude_comparison": rows,
    }, indent=2))


if __name__ == "__main__":
    main()
