"""Directed-rounding check of the frozen paired DESI calibration scenarios."""
from concurrent.futures import ProcessPoolExecutor
from decimal import Context, Decimal, ROUND_CEILING, ROUND_FLOOR
import heapq
import json
from fractions import Fraction
from math import isqrt, sqrt
from pathlib import Path

DOWN = Context(prec=45, rounding=ROUND_FLOOR)
UP = Context(prec=45, rounding=ROUND_CEILING)
ZERO = Decimal(0)
ONE = Decimal(1)
CEILING = Decimal("0.049")
SPLIT_LIMIT = 2000


def ceilings(n, margin, cutoff):
    m, c = int(100 * margin), int(100 * cutoff)
    levels = []
    for d in range(n + 1):
        square = c * c * max(d, 1)
        floor = isqrt(square)
        root_ceiling = floor + (floor * floor != square)
        levels.append((100 * d + n * m - root_ceiling) // 200)
    return levels


def powers(base, n, context):
    ratio = context.divide(Decimal(base.numerator), Decimal(base.denominator))
    values = [ONE]
    for _ in range(n):
        values.append(context.multiply(values[-1], ratio))
    return values


def probability_powers(p, n):
    return [(powers(p, n, ctx), powers(1 - p, n, ctx)) for ctx in (DOWN, UP)]


def mass(d, k, choose, table, ctx):
    positive, negative = table
    return ctx.multiply(Decimal(choose), ctx.multiply(positive[k], negative[d-k]))


def conditional_upper(n, theta, limits):
    tables = probability_powers(theta, n)
    lower, upper, previous = ZERO, ZERO, -1
    choose_previous = 0
    for d, k in enumerate(limits):
        if k < 0:
            lower = upper = ZERO
            choose_previous = 0
        elif k >= d:
            lower = upper = ONE
            choose_previous = 1
        elif 0 <= previous < d - 1 and k in (previous, previous + 1):
            if k == previous:
                lower_tail = mass(d-1, previous, choose_previous, tables[0], DOWN)
                upper_tail = mass(d-1, previous, choose_previous, tables[1], UP)
                p_lo, p_hi = tables[0][0][1], tables[1][0][1]
                lower = max(ZERO, DOWN.subtract(lower, UP.multiply(p_hi, upper_tail)))
                upper = min(ONE, UP.subtract(upper, DOWN.multiply(p_lo, lower_tail)))
                choose_previous = choose_previous * d // (d-k)
            else:
                choose_current = choose_previous * (d-k) // k
                lower_tail = mass(d-1, k, choose_current, tables[0], DOWN)
                upper_tail = mass(d-1, k, choose_current, tables[1], UP)
                q_lo, q_hi = tables[0][1][1], tables[1][1][1]
                lower = max(ZERO, DOWN.add(lower, DOWN.multiply(q_lo, lower_tail)))
                upper = min(ONE, UP.add(upper, UP.multiply(q_hi, upper_tail)))
                choose_previous = choose_previous * d // k
        else:
            lower = upper = ZERO
            choose_previous = 1
            for x in range(k + 1):
                lower = DOWN.add(lower, mass(d, x, choose_previous, tables[0], DOWN))
                upper = UP.add(upper, mass(d, x, choose_previous, tables[1], UP))
                if x < k:
                    choose_previous = choose_previous * (d-x) // (x+1)
            upper = min(ONE, upper)
        previous = k
        yield upper


def certify(case):
    n, margin_text, cutoff_text = case
    margin, cutoff = Fraction(margin_text), Fraction(cutoff_text)
    limits = ceilings(n, margin, cutoff)
    # Check that the integer event matches the archived floating-point rule.
    from math import floor
    archived_limits = [floor((d + float(n * margin) + float(cutoff) * sqrt(max(d, 1))) / 2 + 1e-10)
                       for d in range(n + 1)]
    if limits != archived_limits:
        raise AssertionError("Directed check must use the archived test's integer event")
    active = [d for d, k in enumerate(limits) if k >= 0]
    choose = [1]
    for d in range(n):
        choose.append(choose[-1] * (n-d) // (d+1))
    mode_bounds = {d: (powers(Fraction(d, n), 1, UP)[1], powers(Fraction(n-d, n), 1, UP)[1]) for d in active}

    def upper(a, b):
        conditional = list(conditional_upper(n, (1 + margin/b)/2, limits))
        left = (powers(a, n, UP), powers(1-a, n, UP))
        right = (powers(b, n, UP), powers(1-b, n, UP))
        bound = ZERO
        for d in active:
            if d * a.denominator < a.numerator * n:
                peak = mass(n, d, choose[d], left, UP)
            elif d * b.denominator > b.numerator * n:
                peak = mass(n, d, choose[d], right, UP)
            else:
                p, q = mode_bounds[d]
                peak = UP.multiply(Decimal(choose[d]), UP.multiply(upper_power(p, d), upper_power(q, n-d)))
            bound = UP.add(bound, UP.multiply(peak, conditional[d]))
        return bound

    partition = [(upper(margin, Fraction(1)).copy_negate(), margin, Fraction(1))]
    splits = 0
    while partition[0][0].copy_negate() >= CEILING:
        if splits == SPLIT_LIMIT:
            raise RuntimeError("Interval budget exhausted")
        _, a, b = heapq.heappop(partition)
        mid = (a+b)/2
        for left, right in ((a, mid), (mid, b)):
            heapq.heappush(partition, (upper(left, right).copy_negate(), left, right))
        splits += 1
    return dict(n=n, margin=margin_text, cutoff=cutoff_text, upper=str(partition[0][0].copy_negate()),
                splits=splits)


def upper_power(base, exponent):
    # Decimal power with integral exponent is correctly rounded for the
    # Python implementation, but repeated directed multiplication also makes
    # every operation in the proof explicit, including 0 raised to 0 here.
    value = ONE
    while exponent:
        if exponent & 1:
            value = UP.multiply(value, base)
        exponent >>= 1
        if exponent:
            base = UP.multiply(base, base)
    return value


def validate_cdf():
    """Cross-check both degenerate boundaries and every changing tail threshold."""
    from math import comb
    for theta in map(Fraction, ("0", "1/3", "1/2", "9/10", "1")):
        for margin in map(Fraction, (".01", ".02")):
            n = 96
            limits = ceilings(n, margin, Fraction("-2.24"))
            for d, (k, bound) in enumerate(zip(limits, conditional_upper(n, theta, limits), strict=True)):
                exact = sum((comb(d,x) * theta**x * (1-theta)**(d-x) for x in range(max(0,min(k,d)+1))), Fraction())
                if Fraction(bound) < exact or Fraction(bound) - exact > Fraction(1, 10**34):
                    raise AssertionError((theta, d, k, bound, exact))


if __name__ == "__main__":
    validate_cdf()
    rows = json.loads(Path(__file__).with_name("result.json").read_text())["results"]
    cases = [(n, margin, str(rows[str(n)][margin]["cutoff"])) for n in (499, 1000, 2000) for margin in ("0.01", "0.02")]
    with ProcessPoolExecutor(max_workers=2) as pool:
        for result in pool.map(certify, cases):
            print(json.dumps(result), flush=True)
