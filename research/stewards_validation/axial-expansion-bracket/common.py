"""Moving-exit certificate for the two expansion brackets (positive shear)."""
from certify import (B, Series, ENTRY, EXIT, boundary, bounce, coefficients,
                     entry, evolve, field, field_models, step)

WIDTH = B('.001')
EARLY = EXIT-WIDTH
BAND = B('.10').union(B('.26'))
CASES = [(model, kinetic, B(center)**2)
         for model, center in zip(field_models, ('.455771615', '.380749060'), strict=True)
         for kinetic in (False, True)]


def flow(scale):
    def rhs(p, state):
        H, y, s, q0 = state[:4]
        rates, C = field(p, H, y, s)
        rates.append(-2*(H+2*s)*q0/y)
        for j, (model, _, center) in enumerate(CASES):
            D, delta, w, _, Fq, Gq, _ = coefficients(state, scale, C, *model[:2])
            h, dh, hc = state[4+3*j:7+3*j]
            a = D*w*h-delta**2-Gq*BAND
            ac = D*w*hc-delta**2-Gq*center
            rates.extend([(Fq*BAND-3*delta**2-2*delta*h*w-a*a/C)/(w*y),
                          (Fq-2*delta*w*dh-2*a*(D*w*dh-Gq)/C)/(w*y),
                          (Fq*center-3*delta**2-2*delta*hc*w-ac*ac/C)/(w*y)])
        return rates
    return rhs


def prepare():
    center, radius = B('1.7725099365127051e-6'), B('3e-22')
    for sign in (-1, 1):
        assert sign*(entry(center+sign*radius)[1]-B('.01')) > 0
    seed = center+B(0, radius)
    initial, frac = entry(seed)
    assert frac.contains(B('.01'))
    scale = -initial[0]/initial[2]
    state = list(initial)
    for model, kinetic, x in CASES:
        state.extend(boundary(ENTRY, initial, scale, model, BAND, kinetic)[:2])
        state.append(boundary(ENTRY, initial, scale, model, x, kinetic)[0])
    rhs = flow(scale)
    mid = evolve(rhs, ENTRY, B(0), state, 1)
    for propagated, original in zip(mid[:3], bounce(seed)):
        assert propagated.overlaps(original)
    mid[:3] = bounce(seed)
    return scale, initial, evolve(rhs, B(0), EARLY, mid, 1)


def velocity(t, state, scale, model, kinetic, x, slope):
    # Partial time derivative at fixed x, evaluated only at R=0.
    h = boundary(t, state, scale, model, x, kinetic)[0]
    H, y, s, q = state[:4]
    rates, C = field(t, H, y, s)
    rates.append(-2*(H+2*s)*q/y)
    D, d, w, _, Fq, Gq, _ = coefficients(state, scale, C, *model[:2])
    a = D*w*h-d**2-Gq*x
    hp = (Fq*x-3*d**2-2*d*h*w-a*a/C)/(w*y)
    z = [Series([v, rate]) for v, rate in zip(state[:4], rates, strict=True)]
    dr, Cj = field(Series([t, 1]), *z[:3])
    D, d, w, _, _, Gq, tau = coefficients(z, scale, Cj, *model[:2])
    if kinetic:
        tau += (z[3]*x-3*dr[0]*z[1])/(dr[1]*Cj)
    target = tau*(d**2+Gq*x)/(w*(1+tau*D))
    return (target[1]-hp)/slope


def roots(t, state, scale):
    result = []
    for j, (model, kinetic, center) in enumerate(CASES):
        _, dh, hc = state[4+3*j:7+3*j]
        slope = dh-boundary(t, state, scale, model, BAND, kinetic)[1]
        assert slope > 0, slope
        residual = hc-boundary(t, state, scale, model, center, kinetic)[0]
        x = center-residual/slope
        assert BAND.contains_interior(x), x
        result.append((x, slope))
    return result


def prove(scale, initial, state):
    rhs = flow(scale)
    windows = [[], []]
    def gaps(t, z):
        rr = roots(t, z, scale)
        return [rr[i+1][0]-rr[i][0] for i in (0, 2)]
    start = gaps(EARLY, state)
    assert all(g > 0 for g in start), start

    def inspect(t, z):
        rr = roots(t, z, scale)
        for i in (0, 2):
            u, v = rr[i][0], rr[i+1][0]
            if not u.overlaps(v):
                continue
            x = u.intersection(v)
            model = CASES[i][0]
            speeds = [velocity(t, z, scale, model, k, x, rr[i+k][1])
                      for k in (False, True)]
            gap_rate = speeds[1]-speeds[0]
            if not gap_rate < 0:
                return False
            lines = [boundary(ENTRY, initial, scale, model, x, k)[0]
                     for k in (False, True)]
            assert not lines[0].overlaps(lines[1]), lines
            found.append((i//2, (t-EXIT, x.sqrt(), gap_rate)))
        return True

    found = []
    def advance(t, z, h):
        boxes = []
        res = step(rhs, t, z, h, lambda p, v: boxes.append((p, v)))
        found.clear()
        if res and inspect(*boxes[0]):
            for index, row in found:
                windows[index].append(row)
            return res[0]
        assert h > B('1e-10'), t
        mid = advance(t, z, h/2)
        return advance(t+h/2, mid, h/2)

    # Independent numerical guesses only guide the final sign tests.
    def refine(t, z):
        for i, guess in enumerate(('-0.0005582964', '-0.0005580917')):
            a, b = B(guess)-B('1e-9'), B(guess)+B('1e-9')
            assert t < EXIT+a < EXIT+b < t+WIDTH/n
            left = step(rhs, t, z, EXIT+a-t)[0]
            assert gaps(EXIT+a, left)[i] > 0
            boxes = []
            right = step(rhs, EXIT+a, left, b-a,
                         lambda p, v: boxes.append((p, v)))[0]
            assert gaps(EXIT+b, right)[i] < 0
            rr = roots(*boxes[0], scale)
            r = rr[2*i][0].intersection(rr[2*i+1][0]).sqrt()
            assert abs(r-CASES[2*i][2].sqrt()) < B('1e-6')
            print('refined', i, 'offset', a.str(12), b.str(12), 'r', r.str(12))

    n = 128
    for j in range(n):
        if j == 56:
            refine(EARLY+WIDTH*j/n, state)
        state = advance(EARLY+WIDTH*j/n, state, WIDTH/n)
    end = gaps(EXIT, state)
    assert all(g < 0 for g in end), end
    for model, boxes, left, right in zip(field_models, windows, start, end, strict=True):
        assert boxes
        print('model', model[:2], 'gap endpoints', left.str(8), right.str(8))
        for name, col in zip(('offset', 'r', 'gap derivative'), zip(*boxes), strict=True):
            hull = col[0]
            for other in col[1:]:
                hull = hull.union(other)
            print(name, hull.lower().str(12), hull.upper().str(12))
    print('PASS: unique simultaneous zero per model in the strip, distinct entry lines')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions')
    prove(*prepare())
