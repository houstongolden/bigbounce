"""Reproduce the fixed-support scalar gap check with independent controls."""
import json
import math


def integral(fn, tol=2e-13):
    """Integrate on [0,1] by adaptive Simpson refinement."""
    def area(a, b, fa, fm, fb):
        return (b - a) * (fa + 4 * fm + fb) / 6

    def refine(a, b, fa, fm, fb, old, eps, depth):
        m = (a + b) / 2
        fl, fr = fn((a + m) / 2), fn((m + b) / 2)
        left, right = area(a, m, fa, fl, fm), area(m, b, fm, fr, fb)
        delta = left + right - old
        if abs(delta) <= 15 * eps:
            return left + right + delta / 15
        if depth == 0:
            raise RuntimeError("quadrature depth exhausted")
        return (refine(a, m, fa, fl, fm, left, eps / 2, depth - 1)
                + refine(m, b, fm, fr, fb, right, eps / 2, depth - 1))

    fa, fm, fb = fn(0), fn(0.5), fn(1)
    return refine(0, 1, fa, fm, fb, area(0, 1, fa, fm, fb), tol, 38)


def analytic_power(p, y):
    if y == 0:
        return 1 / (p + 1)
    a = 1 + y
    return 1 / (p + 1) - y * (
        a ** p * math.log1p(1 / y)
        - sum(a ** (p - k) / k for k in range(1, p + 1))
    )


def kernel(profile, y):
    return integral(profile if y == 0 else lambda x: profile(x) * x / (x + y))


def attractive_control(profile, coupling):
    if coupling * kernel(profile, 0) <= 1:
        return None
    lo, hi = 0.0, max(1.0, coupling)
    assert coupling * kernel(profile, hi) < 1
    for _ in range(48):
        middle = (lo + hi) / 2
        if coupling * kernel(profile, middle) > 1:
            lo = middle
        else:
            hi = middle
    y = (lo + hi) / 2
    assert abs(coupling * kernel(profile, y) - 1) < 2e-12
    return math.sqrt(y)


def main():
    profiles = {
        f"power_{p}": (lambda x, p=p: (1 - x) ** p) for p in (0, 1, 2)
    }
    profiles["smooth_compact"] = lambda x: math.exp(-x / (1 - x)) if x < 1 else 0
    grid = [0, 0.0001, 0.0005, 0.01, 0.05, 0.25, 1, 10, 25]
    errors = [
        abs(analytic_power(p, y) - kernel(profiles[f"power_{p}"], y))
        for p in (0, 1, 2) for y in grid
    ]
    assert max(errors) < 5e-11
    for profile in profiles.values():
        values = [kernel(profile, y) for y in grid]
        assert all(0 < z <= analytic_power(0, y) + 2e-12 for y, z in zip(grid, values))
        assert all(a > b for a, b in zip(values, values[1:]))
    rows = []
    for name, profile in profiles.items():
        k0 = kernel(profile, 0)
        rows.append({
            "profile": name,
            "k0": k0,
            "critical_G_multiplier_vs_hard": 1 / k0,
            "absolute_scalar_ratios_at_planck_ceiling": {
                str(n): 3 * n * k0 / (4 * math.pi) for n in (1, 3, 9)
            },
            "artificial_attractive_control_M_over_Lambda_n9": attractive_control(
                profile, 27 / (4 * math.pi)
            ),
        })
    print(json.dumps({
        "source_commit": "13ee4a99ed254544d4a3de51124e141c61f0a7c6",
        "cutoff_over_unreduced_planck_mass": 1,
        "analytic_vs_quadrature_cases": len(errors),
        "max_absolute_kernel_difference": max(errors),
        "profiles": rows,
    }, indent=2))


if __name__ == "__main__":
    main()
