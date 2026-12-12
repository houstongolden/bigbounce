"""Interval shooting in uniform-field time. Run with python-flint 0.9.0."""
from flint import arb as B, arb_series as Series, ctx

ctx.prec = 256
ORDER = 20
ctx.cap = ORDER + 2
field_models = [(300, 600000, '0.45599845', '0.45599847'),
          (0, 2000000, '0.38233439', '0.38233441')]
kinetic_models = [(300, 600000, '0.43315585', '0.43315588'),
                  (0, 2000000, '0.36693068', '0.36693071')]


def profile(t, amplitude, left, right):
    a, b = (t*left).exp(), (t*right).exp()
    return amplitude/(a+b), -amplitude*(left*a+right*b)/((a+b)*(a+b))


def field(t, H, y, s):
    # Raychaudhuri and scalar equations as in cubic-clock-persistence/shoot.py.
    g, dg = profile(t, B('2.2'), -B(200).sqrt(), B(50).sqrt())
    V, dV = profile(t, B('-2e-8'), -B(20).sqrt(), 100*B(20).sqrt())
    X = y*y/2
    ray = (1-g)*X+5*X*X-V+3*(H*H+s*s)
    den = 1-g+H*y*B('.018')+30*X+X*X*B('.000054')
    force = 3*H*y*(1-g+10*X+H*y*B('.009'))-dg*X+dV
    dy = (X*ray*B('.009')-force)/den
    return [(B('.003')*X*dy-ray/2)/y, dy/y, -3*H*s/y], X*den


def endpoint(digits, direction):
    center, radius = B(digits), B('1e-39')
    def residual(t):
        return (-t*B(200).sqrt()).exp() + (t*B(50).sqrt()).exp() - B('2.2')
    assert direction*residual(center-radius) < 0 < direction*residual(center+radius)
    return center + B(0, radius)


ENTRY = endpoint('-0.02039252800916616066999136772132734321276', -1)
EXIT = endpoint('0.09314315886078981021481795370149332427275', 1)


def jet(rhs, t, x, order):
    cols = [[v] for v in x]
    phi = Series([t, 1])
    for k in range(order):
        rates = rhs(phi, list(map(Series, cols)))
        for col, rate in zip(cols, rates, strict=True):
            col.append(rate[k]/(k+1))
    return cols


def D_value(x):
    H, y, s = x[:3]
    return H-s-y**3*B('.0015')


def check_constraint(t, x):
    H, y, s = x[:3]
    X = y*y/2
    g, _ = profile(t, B('2.2'), -B(200).sqrt(), B(50).sqrt())
    V, _ = profile(t, B('-2e-8'), -B(20).sqrt(), 100*B(20).sqrt())
    density = (1-g)*X+15*X*X+H*y**3*B('.009')+V
    assert (3*H*H-density-3*s*s).contains(0)


def step(rhs, t, x, h, observer=None):
    T, dt = t.union(t+h), B(0).union(h)
    box = [z+B(0, (2*abs(h*d)).upper()+B('1e-43'))
           for z, d in zip(x, rhs(t, x))]
    for _ in range(6):
        if not box[1] > 0 or not abs(box[2]) > 0:
            return
        _, C = field(T, *box[:3])
        if not C > 0:
            return
        pic = [z+dt*d for z, d in zip(x, rhs(T, box), strict=True)]
        if all(u.contains_interior(v) for u, v in zip(box, pic)):
            break
        box = [u.union(v)+B(0, v.rad()/3) for u, v in zip(box, pic)]
    else:
        return
    tail = [row[-1]*h**ORDER for row in jet(rhs, T, box, ORDER)]
    if not all(abs(v) < B('1e-33' if len(x)==3 else '1e-26') for v in tail):
        return
    out = []
    for row, rem in zip(jet(rhs, t, x, ORDER-1), tail):
        val = B(0)
        for coef in reversed(row):
            val = coef+h*val
        out.append(val+rem)
    check_constraint(t+h, out)
    if D_value(box).contains(0):
        check_constraint(T, box)
        (dH, dy, ds), _ = field(T, *box[:3])
        if not dH-ds-B('.0045')*box[1]**2*dy > 0:
            return
    if observer is not None:
        observer(T, box)
    return out, max(abs(v).upper() for v in tail), C.lower(), box[1].lower()


def evolve(rhs, t, end, x, direction):
    h = B(direction)/1024
    cmin = ymin = B(1)
    count = 0
    while True:
        last = direction*(t+h-end) > 0
        if last:
            h = end-t
        assert direction*h > 0
        res = step(rhs, t, x, h)
        if res is None:
            h /= 2
            if abs(h) < B('1e-13'):
                raise RuntimeError((t, x, h))
            continue
        x, err, c, y = res
        t += h
        count += 1
        cmin, ymin = min(cmin, c), min(ymin, y)
        if last:
            print('steps', count, 'C lower', cmin.str(6), 'y lower', ymin.str(6), flush=True)
            return x
        if err < B('1e-39' if len(x)==3 else '1e-32'):
            h *= 2


def bounce(seed):
    X = (B('.1')+(B('.01')-60*(3*seed*seed-B('1e-8'))).sqrt())/30
    return [B(0), (2*X).sqrt(), seed]


def entry(seed):
    start = bounce(seed)
    H, y, s = evolve(lambda p, z: field(p, *z)[0], B(0), ENTRY, start, -1)
    assert H < 0
    V, _ = profile(ENTRY, B('-2e-8'), -B(20).sqrt(), 100*B(20).sqrt())
    rho = 15*(y*y/2)**2+B('.009')*H*y**3+V  # g=1 exactly
    assert rho > 0 and (3*H*H-rho-3*s*s).contains(0)
    fraction = 3*s*s/rho
    print('seed', seed.str(22), 'fraction', fraction.str(23), flush=True)
    return [H, y, s, H*H], fraction


def coefficients(state, w_over_s, C, a2, a3):
    H, y, s, q0 = state[:4]
    X = y*y/2
    b = y**3 * B('.003')
    D, delta, w = H-s-b/2, 3*s, s*w_over_s
    F = 1+a2*X**2+a3*X**3
    G = 1-3*a2*X**2-5*a3*X**3
    return D, delta, w, C, F*q0, G*q0, 3*b/(2*C)


def boundary(p, state, w_over_s, model, x, kinetic):
    rates, C = field(p, *state[:3])
    D, delta, w, C, _, Gq, tau = coefficients(state, w_over_s, C, *model[:2])
    tau_x = B(0)
    if kinetic:
        # Each X surface is a local graph over the corresponding field slice.
        # rates are phi derivatives. y / ydot = 1 / (dy/dphi).
        assert abs(rates[1]) > 0
        tau_x = state[3]/(rates[1]*C)
        tau = tau - 3*rates[0]*state[1]/(rates[1]*C) + tau_x*x
    assert 1+tau*D > 0 and w > 0
    W = w*(1+tau*D)
    S = tau/W
    S_x = tau_x/(W*(1+tau*D))
    factor = delta**2+Gq*x
    return S*factor, S*Gq+S_x*factor, W


def certify(initial, seed, kinetic, brackets=None):
    models = kinetic_models if kinetic else field_models
    if brackets is not None:
        models = [(a, b, lo, hi) for (a,b,_,_), (lo,hi) in zip(models, brackets, strict=True)]
    print('clock', 'kinetic X' if kinetic else 'field', flush=True)
    scale = -initial[0]/initial[2]
    x_band = B(0).union(B(1))
    def samples(model):
        return x_band, B(model[2])**2, B(model[3])**2
    assert D_value(initial) < 0
    init = list(initial)
    for model in models:
        data = [boundary(ENTRY, initial, scale, model, x, kinetic) for x in samples(model)]
        init.extend([row[0] for row in data]+[data[0][1], B(0)])

    def rhs(p, state):
        H, y, s, q0 = state[:4]
        rates, C = field(p, H, y, s)
        rates.append(-2*(H+2*s)*q0/y)
        for j, model in enumerate(models):
            D, delta, w, C, Fq, Gq, _ = coefficients(state, scale, C, *model[:2])
            i = 4+5*j
            for index, x in enumerate(samples(model)):
                h = state[i+index]
                a = D*w*h-delta**2-Gq*x
                rates.append((Fq*x-3*delta**2-2*delta*h*w-a*a/C)/(w*y))
                if index == 0:
                    log_rate = (delta+D*a/C)/y
                    dh = state[i+3]
                    slope = (Fq-2*delta*w*dh-2*a*(D*w*dh-Gq)/C)/(w*y)
            rates.extend([slope, log_rate])
        return rates

    mid = evolve(rhs, ENTRY, B(0), init, 1)
    # The background is prescribed at the bounce. At phi=0 use its original
    # enclosure to remove wrapping from a round trip to entry and back.
    for propagated, original in zip(mid[:3], bounce(seed)):
        assert propagated.overlaps(original)
    mid[:3] = bounce(seed)
    out = evolve(rhs, B(0), EXIT, mid, 1)
    assert D_value(out) > 0
    print('PASS: D crosses once with positive derivative; constraint enclosures contain zero')
    for j, model in enumerate(models):
        norm_in = boundary(ENTRY, initial, scale, model, x_band, kinetic)[2]
        data = [boundary(EXIT, out, scale, model, x, kinetic) for x in samples(model)]
        _, derivative, norm_out = data[0]
        i = 4+5*j
        _, left, right = [out[i+k]-row[0] for k,row in enumerate(data)]
        slope = out[i+3]-derivative
        print('model', model, 'slope', slope.str(12), 'left', left.str(12),
              'right', right.str(12), flush=True)
        zeta = out[i+4].exp()
        assert zeta > 0
        print('zeta across band at exit', zeta.str(14))
        gain = norm_out/norm_in/zeta
        print('gain at root', gain.str(14), 'power ratio', (gain*gain).str(14), flush=True)
        assert slope > 0 and left < 0 < right
        if kinetic or seed < 0:
            assert B('.999') < gain < B('1.001')
        else:
            assert B('.9995730') < gain < B('.9995731')
            assert B('.9991461') < gain*gain < B('.9991463')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions')
    center, radius = B('1.7725099365127051e-6'), B('3e-22')
    for sign in (-1, 1):
        assert sign*(entry(center+sign*radius)[1]-B('.01')) > 0
    initial, frac = entry(center+B(0, radius))
    assert frac.contains(B('.01'))
    for kinetic in (True, False):
        certify(initial, center+B(0, radius), kinetic)
    print('PASS: one simple expansion bracket zero per model for 0 < r <= 1')
