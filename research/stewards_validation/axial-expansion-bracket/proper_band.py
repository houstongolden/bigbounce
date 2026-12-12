"""Full-band proper-time response on the calibrated positive shear branch."""
from certify import B, Series, ENTRY, EXIT, entry, evolve, step, field, bounce, coefficients, boundary

BAND = B(0).union(B(1))
CASES = [(300, 600000, B('.4098075656'), B('.4317123710'), B('-.0005582964')),
         (0, 2000000, B('.3507911026'), B('.3646878778'), B('-.0005580917'))]
EARLY = EXIT-B('.001')


def system(scale, cases=CASES):
    def rhs(t, state):
        H, y, s, q = state[:4]
        rates, C = field(t, H, y, s)
        rates.append(-2*(H+2*s)*q/y)
        for j, (a, c, r0, r1, _) in enumerate(cases):
            D, d, w, _, F, G, _ = coefficients(state, scale, C, a, c)
            for k, x in enumerate((BAND, r0*r0, r1*r1)):
                i = 4+12*j+3*k
                u, v = state[i:i+2]
                L = d*d+G*x
                alpha = (D*w*v-L*u)/C
                rates.extend([(d*u+D*alpha)/y,
                              ((F*x-3*d*d)*u+L*alpha-d*w*v)/(w*y),
                              -alpha/y])
                if k == 0:
                    du, dv = state[i+9:i+11]
                    da = (D*w*dv-L*du-G*u)/C
                    sensitivity = [(d*du+D*da)/y,
                                   ((F*x-3*d*d)*du+F*u+L*da+G*alpha-d*w*dv)/(w*y),
                                   -da/y]
            rates.extend(sensitivity)
        return rates
    return rhs


def prepare():
    seed = B('1.7725099365127051e-6')+B(0, B('3e-22'))
    initial, fraction = entry(seed)
    assert fraction.contains(B('.01'))
    scale = -initial[0]/initial[2]
    z = list(initial)
    for model in CASES:
        for x in (BAND, model[2]**2, model[3]**2):
            z.extend([B(1), boundary(ENTRY, initial, scale, model, x, False)[0], B(0)])
        z.extend([B(0), boundary(ENTRY, initial, scale, model, BAND, False)[1], B(0)])
    rhs = system(scale)
    mid = evolve(rhs, ENTRY, B(0), z, 1)
    assert all(z.overlaps(v) for z, v in zip(mid[:3], bounce(seed)))
    mid[:3] = bounce(seed)
    return scale, evolve(rhs, B(0), EARLY, mid, 1)


def locate(t, state, scale, j, anchor):
    a, c, r0, r1, _ = CASES[j]
    H, y, s, q = state[:4]
    rates, C = field(t, H, y, s)
    D, d, w, _, _, G, _ = coefficients(state, scale, C, a, c)
    hd3, b32 = 3*rates[0]*y, B('.0045')*y**3
    i = 4+12*j
    u, v, delay = state[i:i+3]
    du, dv, dt = state[i+9:i+12]
    da = (D*w*dv-(d*d+G*BAND)*du-G*u)/C
    slope = -w*dv-b32*da+(hd3-q*BAND)*dt-q*delay
    assert slope < 0, slope
    x = (r0, r1)[anchor]**2
    k = i+3+3*anchor
    u, v, delay = state[k:k+3]
    alpha = (D*w*v-(d*d+G*x)*u)/C
    residual = -w*v-b32*alpha+(hd3-q*x)*delay
    root = x-residual/slope
    assert 0 < root < 1, root
    return root.sqrt(), slope


def speed(t, state, scale, j, r, slope):
    # At the moving zero, bound the column by its value at the reference
    # anchor plus an interval sensitivity times the change in x.
    a, c, r0, _, _ = CASES[j]
    i = 4+12*j
    x = r*r
    u, v, delay = [state[i+3+k]+state[i+9+k]*(x-r0*r0) for k in range(3)]
    H, y, s, q = state[:4]
    rates, C = field(t, H, y, s)
    rates.append(-2*(H+2*s)*q/y)
    D, d, w, _, F, G, _ = coefficients(state, scale, C, a, c)
    L = d*d+G*x
    alpha = (D*w*v-L*u)/C
    rates.extend([(d*u+D*alpha)/y, ((F*x-3*d*d)*u+L*alpha-d*w*v)/(w*y), -alpha/y])
    z = [Series([value, derivative]) for value, derivative in
         zip([H, y, s, q, u, v, delay], rates, strict=True)]
    H, y, s, q, u, v, delay = z
    rates, C = field(Series([t, 1]), H, y, s)
    D, d, w, _, _, G, _ = coefficients(z, scale, C, a, c)
    alpha = (D*w*v-(d*d+G*x)*u)/C
    residual = -w*v-B('.0045')*y**3*alpha+(3*y*rates[0]-q*x)*delay
    return -residual[1]/(2*r*slope)


def prove(scale, state):
    rhs = system(scale)
    hulls = [[], []]
    samples = []
    def record(t, z):
        row = []
        for j in range(2):
            r, _ = locate(t, z, scale, j, 0)
            lo, hi = int(float(r.lower())*1e6)-1, int(float(r.upper())*1e6)+2
            assert B(lo)/10**6 < r < B(hi)/10**6
            row.extend([lo, hi])
        samples.append(','.join(map(str, row)))

    def inspect(t, box):
        rates = rhs(t, box)
        for m in range(16):
            span = (m*h/16).union((m+1)*h/16)
            sub = [u+span*d for u, d in zip(state, rates, strict=True)]
            check_segment(start+span, sub)

    def check_segment(t, box):
        for j in range(2):
            r, slope = locate(t, box, scale, j, 0)
            hulls[j].append((r, slope, speed(t, box, scale, j, r, slope)))

    n = 64
    h = B('.001')/n
    for k in range(n):
        start = t = EARLY+k*h
        record(t, state)
        for j, model in enumerate(CASES):
            target = EXIT+model[4]+B(0, B('1e-9'))
            if t < target < t+h:
                out = step(rhs, t, state, target-t)[0]
                r, _ = locate(target, out, scale, j, 1)
                print('moving', model[:2], r.lower().str(13), r.upper().str(13))
                assert abs(r-model[3]) < B('1e-6')
        state = step(rhs, t, state, h, inspect)[0]
    record(EXIT, state)
    for j, model in enumerate(CASES):
        assert len(hulls[j]) == 16*n
        assert all(v < 0 for _, _, v in hulls[j])
        r, _ = locate(EXIT, state, scale, j, 0)
        print('reference', model[:2], r.lower().str(13), r.upper().str(13))
        assert abs(r-model[2]) < B('1e-8')
        for name, col in zip(('r', 'derivative', 'speed'), zip(*hulls[j]), strict=True):
            hull = col[0]
            for v in col[1:]:
                hull = hull.union(v)
            print('strip', name, hull.lower().str(10), hull.upper().str(10))
    from pathlib import Path
    Path('proper-band.csv').write_text('step,mixed_low,mixed_high,cubic_low,cubic_high\n'+
        ''.join(f'{k},{row}\n' for k, row in enumerate(samples)))
    print('PASS: exactly one simple proper-time zero per model at every tested exit')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions')
    prove(*prepare())
