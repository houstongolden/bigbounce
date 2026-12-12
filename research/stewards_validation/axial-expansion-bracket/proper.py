"""Equal elapsed proper time from uniform-field entry. See PROPER-PROTOCOL.md."""
from direct import A, background, det, endpoint, models, q0, s0, walk


def flow(p, z, observe=None):
    rates, (s, w, X, b, C, Hd, _) = background(p, z)
    H, y, _, l = z[:4]
    d, D = 3*s, H-s-b/2
    traces, integrals = [], []
    for i, (a, c, center, _) in enumerate(models):
        if observe is not None and i != observe:
            continue
        q = q0*(-2*l).exp()*(center+A(0, A('1e-6')))**2
        F = 1+a*X**2+c*X**3
        G = 1-3*a*X**2-5*c*X**3
        B = d*d+G*q
        for k in (4+6*i, 7+6*i):
            u, v, integral = z[k:k+3]
            lapse = (D*w*v-B*u)/C
            rates.extend([(d*u+D*lapse)/y,
                          ((F*q-3*d*d)*u+B*lapse-d*w*v)/(w*y),
                          -lapse/y])
            if observe is not None:
                traces.append(-w*v-3*b*lapse/2)
                integrals.append(integral)
        if observe is not None:
            return traces, integrals, 3*Hd-q
    return rates


def test():
    start = endpoint('-.02039252800916616066999136772133', -1)
    finish = endpoint('.09314315886078981021481795370149', 1)
    y = ((A('.1')+(A('.01')+60*(A('1e-8')-3*s0*s0)).sqrt())/15).sqrt()
    base = [A(0), y, A(0), A(0)]+[A(k) for k in [1,0,0,0,1,0]*2]
    left = walk(A(0), base, start, -1, flow)
    assert q0.contains_interior(left[0]**2*(2*left[3]).exp())
    before = finish-A('.00056')
    middle = walk(A(0), base, before, 1, flow)
    for i, (a, c, _, offset) in enumerate(models):
        end = finish+offset+A(0, A('1e-9'))
        right = walk(before, middle, end, 1, flow)
        incoming, init, _ = flow(start, left, i)
        field, final, factor = flow(end, right, i)
        # Antiderivatives are zero at the bounce. Synchronize at entry.
        delay = [v-u for u, v in zip(init, final, strict=True)]
        change = [factor*t for t in delay]
        proper = [f+h for f, h in zip(field, change, strict=True)]
        bare, shift, total = [det([incoming, row]) for row in (field, change, proper)]
        assert total.overlaps(bare+shift)
        print('model', a, c, '3Hdot-q', factor.str(10))
        print('T columns', *(v.str(10) for v in delay))
        for name, value in [('field', bare), ('correction', shift), ('proper', total)]:
            print(name, value.lower().str(12), value.upper().str(12))
        print('excludes zero: direct', abs(total) > 0, 'correction', abs(shift) > 0)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions')
    test()
