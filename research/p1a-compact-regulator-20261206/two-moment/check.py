"""Numerical controls for the twice-matched vacuum scalar kernel."""
from decimal import Decimal as D, localcontext
import json
import math

GAMMA = D("0.5772156649015328606065120900824024310421593359399235988057672348848677267777")


def e1(y):
    term = -y
    series = term
    for n in range(2, 500):
        term *= -y / n
        addition = term / n
        series += addition
        if abs(addition) < D("1e-76"):
            return -GAMMA - y.ln() - series
    raise ArithmeticError("E1 series did not converge")


def kernel_sharp(y):
    return 1 - y * (1 + 1 / y).ln()


def kernel_pt(y):
    return (-y).exp() - y * e1(y)


def kernel_pv(y, a):
    def f(z):
        return z * z.ln()
    return f(y) - 2 * f(y + a) + f(y + 2 * a)


def bisect(f, low, high):
    assert f(low) * f(high) < 0
    sign = f(low) > 0
    for _ in range(190):
        mid = (low + high) / 2
        if (f(mid) > 0) == sign:
            low = mid
        else:
            high = mid
    return (low + high) / 2


def quadrature(f, left, right, intervals=100_000):
    step = (right - left) / intervals
    samples = (f(left + i * step) * (4 if i % 2 else 2) for i in range(1, intervals))
    return (f(left) + f(right) + math.fsum(samples)) * step / 3


def main():
    with localcontext() as ctx:
        ctx.prec = 74
        a = 1 / (2 * D(2).ln())
        l = (2 / a).ln()
        q = (l - 1) / (l - GAMMA)

        def mixed(y):
            return q * kernel_pt(y) + (1 - q) * kernel_pv(y, a)

        def numerator(s, after_jump):
            return ((1 - q) * (1 - (-a * s).exp()) ** 2 + (1 + s) * (-s).exp()
                    - 1 + (q if after_jump else 0))

        crossing = bisect(lambda s: numerator(s, True), D(1), D(10))
        d_difference = q / 2 + (1 - q) * 3 / (4 * a) - 1
        assert D("0.044") < q < D("0.046")
        assert 2 * (1 - q) * a * a < 1
        assert d_difference > 0

        for i in range(1, 61):
            y = D(10) ** (D(i) / 10 - 6)
            assert 0 < kernel_pt(y) < mixed(y) < kernel_sharp(y) < kernel_pv(y, a)

        rows = []
        for delta in map(D, ("0.00000001", "0.0001", "0.05", "0.25", "1.1485917317405879", "3")):
            g = 1 + delta
            masses = {name: bisect(lambda y: g * f(y) - 1, D("1e-20"), D(4)).sqrt()
                      for name, f in (("proper_time", kernel_pt), ("twice_matched", mixed),
                                      ("sharp", kernel_sharp), ("pauli_villars", lambda y: kernel_pv(y, a)))}
            assert list(masses.values()) == sorted(set(masses.values()))
            rows.append({"g": str(g), **{name: format(mass, ".18g") for name, mass in masses.items()}})

        y = D("1e-9")
        assert abs((kernel_sharp(y) - mixed(y)) / y**2 - d_difference) < D("1e-9")
        af, qf = float(a), float(q)

        def density_delta(s, after_jump):
            if s < 0.01:
                h = math.fsum((-s)**k / (math.factorial(k) * (k + 2)) for k in range(7))
            else:
                h = (-math.expm1(-s) - s * math.exp(-s)) / s**2
            v = (math.expm1(-af*s) / s)**2 if s else af**2
            return (1-qf)*v - h + (qf / s**2 if after_jump else 0)

        def integrate(f):
            return (quadrature(lambda s: f(s) * density_delta(s, False), 0, 1)
                    + quadrature(lambda s: f(s) * density_delta(s, True), 1, 60))

        independent = [integrate(lambda s:s**i) for i in (0, 1)]
        assert max(map(abs, independent)) < 5e-13
        errors = [abs(integrate(lambda s:math.exp(-float(y) * s)) - float(mixed(y) - kernel_sharp(y)))
                  for y in map(D, ("0.0001", "0.01", "0.1", "1", "5"))]
        assert max(errors) < 5e-13
        print(json.dumps({
            "proper_time_weight": format(q, ".18g"), "second_density_crossing": format(crossing, ".18g"),
            "sharp_minus_mixture_y_squared_coefficient": format(d_difference, ".18g"),
            "signed_moment_quadrature_residuals": independent, "max_independent_kernel_difference": max(errors),
            "positive_mass_magnitudes": rows,
        }, indent=2))


if __name__ == "__main__":
    main()
