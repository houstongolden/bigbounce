"""Scalar gap comparison with a common massless loop normalization."""
import json
import math
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from evaluate import analytic_power, integral

a = 1 / (2 * math.log(2))


def sharp(y):
    return analytic_power(0, y)


def proper_time(y):
    if y == 0:
        return 1.0
    return integral(lambda t: math.exp(-y / t) if t else 0.0)


def pauli_villars(y):
    def contract(z):
        return z * math.log(z) if z else 0.0

    return contract(y) - 2 * contract(y + a) + contract(y + 2 * a)


def pv_integral(y):
    def integrand(u):
        if u == 0:
            return a * a
        if u == 1:
            return 1.0 if y == 0 else 0.0
        s = u / (1 - u)
        return math.exp(-y * s) * (math.expm1(-a * s) / u) ** 2

    return integral(integrand)


def root(kernel, gain):
    if gain <= 1:
        return None
    lo, hi = 0.0, max(1.0, gain)
    while gain * kernel(hi) >= 1:
        hi *= 2
    for _ in range(48):
        mid = (lo + hi) / 2
        if gain * kernel(mid) > 1:
            lo = mid
        else:
            hi = mid
    y = (lo + hi) / 2
    residual = abs(gain * kernel(y) - 1)
    assert residual < 2e-11
    return {"mass_over_reference": math.sqrt(y), "gap_residual": residual}


def main():
    kernels = {"proper_time": proper_time, "sharp": sharp, "pauli_villars": pauli_villars}
    norms = {name: kernel(0) for name, kernel in kernels.items()}
    assert max(abs(value - 1) for value in norms.values()) < 2e-14
    grids = [0, 1e-5, 1e-4, 1e-3, .01, .1, .25, 1, 5, 20]
    max_delta = max(abs(pauli_villars(y) - pv_integral(y)) for y in grids)
    assert max_delta < 4e-11
    for y in grids[1:]:
        assert 0 < proper_time(y) < sharp(y) < pauli_villars(y) < 1
    cases = []
    for gain in (-27 / (4 * math.pi), 1, 1.0001, 1.05, 27 / (4 * math.pi), 4.0):
        roots = {name: root(kernel, gain) for name, kernel in kernels.items()}
        if gain > 1:
            masses = [control["mass_over_reference"] for control in roots.values()]
            assert masses == sorted(set(masses))
        else:
            assert all(value is None for value in roots.values())
        cases.append({"coupling_over_common_critical": gain, "nonzero_roots": roots})
    print(json.dumps({"pv_mass_squared_shift_over_reference_squared": a,
                      "massless_kernels": norms, "pv_momentum_vs_laplace_cases": len(grids),
                      "max_absolute_pv_kernel_difference": max_delta,
                      "cases": cases}, indent=2))


if __name__ == "__main__":
    main()
