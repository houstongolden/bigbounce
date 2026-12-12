"""Enclose the full expansion map in the two candidate rectangles.
No imports from the shooting or floating-point implementations.
"""
from flint import arb as A, arb_series as Poly, ctx

ctx.prec = 224
N = 16
ctx.cap = N+2
s0 = A('1.7725099365127051e-6')+A(0, A('3e-22'))
q0 = A('3.1731441e-10')+A(0, A('1e-17'))
gamma = A('.003')
models = [(300, 600000, A('.455771615'), A('-.0005582964')),
          (0, 2000000, A('.380749060'), A('-.0005580917'))]


def matter(p):
    a, b = -A(200).sqrt(), A(50).sqrt()
    c, d = -A(20).sqrt(), 100*A(20).sqrt()
    u, v, j, k = [(p*z).exp() for z in (a, b, c, d)]
    g = A('2.2')/(u+v)
    return g, -g*(a*u+b*v)/(u+v), A('2e-8')*(c*j+d*k)/(j+k)**2


def endpoint(mid, direction):
    p, e = A(mid), A('1e-29')
    assert direction*(matter(p-e)[0]-1) > 0 > direction*(matter(p+e)[0]-1)
    return p+A(0, e)


def background(p, z):
    H, y, v, l = z[:4]
    s, w = s0*(-v).exp(), A('2e-5')*(-v).exp()
    X, b = y*y/2, gamma*y**3
    g, dg, vp = matter(p)
    # Eliminate Hdot between differentiated Friedmann and Raychaudhuri.
    rho_y = y*(1-g+30*X+9*H*gamma*y)
    R = -2*X*(1-g+10*X)-3*H*b-6*s*s
    P = (vp-dg*X)*y-18*H*s*s
    den = 2*rho_y-(6*H-3*b)*gamma*y*y
    yd = ((6*H-3*b)*R-2*P)/den
    Hd = (R+gamma*y*y*yd)/2
    C = X*(1-g+30*X)+3*H*b+3*b*b/4
    if isinstance(y, A):
        assert y > 0 and den > 0 and C > 0 and w > 0
    return [Hd/y, yd/y, 3*H/y, (H+2*s)/y], (s, w, X, b, C, Hd, yd)


def compute(p, z, observe=None):
    rates, (s, w, X, b, C, Hd, yd) = background(p, z)
    H, y, _, l = z[:4]
    D, d = H-s-b/2, 3*s
    rows = [[], [], []]
    for i, (a, c, r, _) in enumerate(models):
        if observe is not None and i != observe:
            continue
        q = q0*(-2*l).exp()*(r+A(0, A('1e-6')))**2
        F = 1+a*X**2+c*X**3
        G = 1-3*a*X**2-5*c*X**3
        for j in (4+4*i, 6+4*i):
            u, m = z[j:j+2]
            lapse = (D*w*m-((D+d)*d+G*q)*u)/C
            ud = d*u+D*lapse
            shift = w*m+ud-(2*D+d)*lapse
            rates.extend([ud/y, (F*q*u+G*q*lapse-d*shift)/(w*y)])
            if observe is not None:
                assert abs(yd) > 0
                trace = d*u-w*m-3*b*lapse/2
                rows[0].append(trace)
                tilt = (3*Hd-q)*y*lapse/yd
                rows[1].append(trace+tilt)
                rows[2].append(tilt)
    return rates if observe is None else rows


def series(p, z, n, rhs):
    data = [[u] for u in z]
    for k in range(n):
        f = rhs(Poly([p, 1]), [Poly(row) for row in data])
        for row, v in zip(data, f, strict=True):
            row.append(v[k]/(k+1))
    return data


def trial(p, z, h, rhs=compute):
    T = p.union(p+h)
    span = A(0).union(h)
    box = [u+A(0, 3*abs(h*v).upper()+A('1e-33'))
           for u, v in zip(z, rhs(p, z), strict=True)]
    for _ in range(5):
        try:
            rates = rhs(T, box)
        except AssertionError:
            return
        image = [u+span*v for u, v in zip(z, rates, strict=True)]
        if all(b.contains_interior(a) for a, b in zip(image, box)):
            break
        box = [a.union(b)+A(0, a.rad()/2) for a, b in zip(image, box)]
    else:
        return
    rem = [row[-1]*h**N for row in series(T, box, N, rhs)]
    if not all(abs(v) < A('1e-24') for v in rem):
        return
    out = []
    for row, error in zip(series(p, z, N-1, rhs), rem, strict=True):
        val = A(0)
        for coef in reversed(row):
            val = val*h+coef
        out.append(val+error)
    return out, all(abs(v) < A('1e-30') for v in rem)


def walk(p, z, end, direction, rhs=compute):
    step = A(direction)/2048
    count = 0
    while True:
        last = direction*(p+step-end) > 0
        h = end-p if last else step
        assert direction*h > A('1e-14')
        result = trial(p, z, h, rhs)
        if result is None:
            step = h/2
            continue
        z, grow = result
        count += 1
        if last:
            print('steps', count, 'H', z[0].str(10), 'y', z[1].str(10), flush=True)
            return z
        p += h
        if grow:
            step *= 2


def solve():
    start = endpoint('-.02039252800916616066999136772133', -1)
    finish = endpoint('.09314315886078981021481795370149', 1)
    y = ((A('.1')+(A('.01')+60*(A('1e-8')-3*s0*s0)).sqrt())/15).sqrt()
    base = [A(0), y, A(0), A(0)]+[A(1), A(0), A(0), A(1)]*2
    left = walk(A(0), base, start, -1)
    required = left[0]**2*(2*left[3]).exp()
    print('q required', required, flush=True)
    assert q0.contains_interior(required)
    t, state = A(0), base
    for i, (_, _, _, offset) in enumerate(models):
        end = finish+offset+A(0, A('1e-9'))
        state = walk(t, state, end, 1)
        t = end
        yield i, compute(start, left, i), compute(end, state, i)


def det(matrix):
    (a, b), (c, d) = matrix
    return a*d-b*c


def report(i, incoming, outgoing):
    print('model', models[i][:2])
    determinants = []
    for name, rows in [('entry', incoming), ('exit', outgoing)]:
        # Subtract the field row symbolically before taking determinants.
        value = det([rows[0], rows[2]])
        print(name, 'determinant', value.str(12))
        assert value.overlaps(det(rows[:2])) and abs(value) > 0
        determinants.append(value)
    gains = []
    for name, u, v in zip(('field', 'kinetic'), incoming[:2], outgoing[:2], strict=True):
        residual = det([u, v])
        print(name, 'wedge', residual.str(12))
        assert residual.contains(0)
        gain = v[1]/u[1]
        print(name, 'gain', gain.str(12))
        gains.append(gain)
    assert (gains[0]*gains[1]*determinants[0]).overlaps(determinants[1])
    gap = (gains[0]*incoming[2][1]-outgoing[2][1])/incoming[1][1]
    print('gain difference', gap.str(12))
    assert gap.overlaps(gains[0]-gains[1])
    assert A('6e-6') < gap < A('8e-6')
    assert 0 < gains[1] < 1 and 0 < gains[0] < 1


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions')
    for result in solve():
        report(*result)
