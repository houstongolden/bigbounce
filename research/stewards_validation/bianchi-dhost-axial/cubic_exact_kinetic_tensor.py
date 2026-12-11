"""Exact kinetic tensor seed with the leading free third harmonic removed."""

import argparse
from fractions import Fraction
from itertools import product
import json
import math
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp
from scipy.special import j0, j1, y0, y1

from cubic_exact_kinetic_seed import kinetic_boundary, kinetic_scalar_momentum


def bessel_quadratures(argument):
    return np.array([[j0(argument), y0(argument)], [j1(argument), y1(argument)]])


def kinetic_bessel_boundary(amplitude, velocity, d, ell, k, u):
    """Use the exact scalar state and cancel the leading third frequency as x grows."""
    x = -k/(2*d)
    j, y = np.linalg.solve(bessel_quadratures(x), (amplitude, velocity/k))
    correction = (math.sqrt(3)/(16*math.pi)) * bessel_quadratures(3*x) @ np.array(
        [j*(j*j - 3*y*y), y*(3*j*j - y*y)]
    )
    tensor = -amplitude**2*velocity/(16*d) + correction[0]
    tensor_momentum = -3*amplitude*velocity**2/(16*d) + 3*k*correction[1]
    return 0., kinetic_scalar_momentum(amplitude, velocity, d, ell, k, u), tensor, tensor_momentum/u


def check_polynomial(x, amplitude, derivative):
    envelope = amplitude**2 + derivative**2
    tensor = -x*amplitude**2*derivative/8
    momentum_over_k = 3*x*amplitude*derivative**2/8
    tensor_derivative = x*(amplitude**3 - 2*amplitude*derivative**2)/8
    momentum_derivative = 3*(x*derivative**3 - 2*x*amplitude**2*derivative - amplitude*derivative**2)/8
    assert tensor_derivative == -momentum_over_k + x*amplitude*envelope/8
    assert momentum_derivative == -momentum_over_k/x + 9*tensor + 3*x*derivative*envelope/8


def compare_asymptotic_seeds(x):
    # Sweep linear Bessel phases at a fixed coefficient norm.
    phases = np.linspace(0, 2*math.pi, 64, endpoint=False)
    wave = bessel_quadratures(x) @ np.array([np.cos(phases), np.sin(phases)])
    d = -1/(2*x)
    exact = np.array([kinetic_bessel_boundary(a, v, d, d/3, 1., 1.)[2:] for a, v in wave.T])
    truncated = np.array([kinetic_boundary(a, v, d, d/3, 1., 1.)[2:] for a, v in wave.T])
    errors = math.sqrt(x)*np.linalg.norm((exact - truncated)/[1., 3.], axis=1)
    exact_norms = math.sqrt(x)*np.linalg.norm(exact/[1., 3.], axis=1)
    return {"x": x, "max_normalized_difference": float(max(errors)),
            "max_normalized_exact_norm": float(max(exact_norms))}


def check_exact_transport():
    coefficients = (0.7, -0.4)

    def wave(x):
        return bessel_quadratures(x) @ coefficients

    def boundary(x):
        amplitude, velocity = wave(x)
        d = -1/(2*x)
        return np.array(kinetic_bessel_boundary(amplitude, velocity, d, d/3, 1., 1.)[2:])

    def rhs(x, state):
        tensor, momentum = state
        amplitude, velocity = wave(x)
        envelope = amplitude**2 + velocity**2
        return -momentum + x*amplitude*envelope/8, -momentum/x + 9*tensor - 3*x*velocity*envelope/8

    endpoints = np.array([80., 160., 320., 640.])
    result = solve_ivp(rhs, (40., endpoints[-1]), boundary(40.), method="DOP853",
                       rtol=3e-12, atol=3e-14, t_eval=endpoints)
    assert result.success
    expected = np.asarray([boundary(x) for x in endpoints])
    error = float(np.max(np.abs(result.y.T - expected)))
    assert error < 1e-10
    return {"x_start": 40., "x_end": endpoints[-1], "max_quadrature_absolute_error": error}


def plot_convergence(convergence, output):
    import matplotlib.pyplot as plt

    x = np.array([row["x"] for row in convergence])
    error = np.array([row["max_normalized_difference"] for row in convergence])
    figure, axis = plt.subplots(figsize=(6.2, 4), constrained_layout=True)
    axis.loglog(x, error[0]*(x[0]/x)**2, linestyle="--", color="#6f7987", label=r"$x^{-2}$ reference")
    axis.loglog(x, error, "o", markersize=5, color="#315d99", label="Maximum over 64 phases")
    axis.set_title("Exact kinetic tensor seed versus truncated dressing", loc="left", fontsize=13, weight="bold")
    axis.set_xlabel("Kinetic phase argument $x$")
    axis.set_ylabel(r"$\sqrt{x}$-normalized tensor difference")
    axis.spines[["right", "top"]].set_visible(False)
    axis.grid(axis="y", alpha=.2)
    axis.legend(frameon=False, loc="upper right")
    figure.savefig(output, dpi=180, facecolor="white")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plot", type=Path)
    args = parser.parse_args()
    samples = list(product(map(Fraction, ("1/3", "5", "111/17")),
                           map(Fraction, ("-2", "0", "7/3")),
                           map(Fraction, ("-8/7", "0", "9/2", "4"))))
    for case in samples:
        check_polynomial(*case)
    convergence = [compare_asymptotic_seeds(x) for x in (40, 80, 160, 320, 640, 1280)]
    for left, right in zip(convergence, convergence[1:]):
        assert right["max_normalized_difference"] < .35*left["max_normalized_difference"]
    if args.plot:
        plot_convergence(convergence, args.plot)
    print(json.dumps({"exact_rational_cases": len(samples), "phases_per_argument": 64,
                      "asymptotic_comparison": convergence, "exact_transport": check_exact_transport()},
                     indent=2, allow_nan=False))
