"""Local two-variable contraction test using both fundamental columns."""
from direct import A, Poly, background, endpoint, models, s0, walk, det

QR = A('3.17314409725488e-10')+A(0, A('1e-23'))
DR, DT = A('9e-7'), A('9e-10')


def matrix(p, z):
    rates, (s, w, X, b, C, _, _) = background(p, z)
    H, y, _, l = z[:4]
    D, d = H-s-b/2, 3*s
    Q = QR*(-2*l).exp()
    for i, (a, c, center, _) in enumerate(models):
        F, G = 1+a*X**2+c*X**3, 1-3*a*X**2-5*c*X**3
        for band in (False, True):
            r = center+A(0, DR) if band else center
            q, dq = Q*r*r, 2*Q*r
            B = d*d+G*q
            L = (d-D*B/C)/y
            M = D*D*w/(C*y)
            J = (F*q-3*d*d-B*B/C)/(w*y)
            Lr = -D*G*dq/(C*y)
            Jr = (F-2*B*G/C)*dq/(w*y)
            for j in (0, 2):
                k = 4+12*i+4*band+j
                u, v = z[k:k+2]
                rates.extend([L*u+M*v, J*u-L*v])
            if band:
                for j in (0, 2):
                    k = 8+12*i+j
                    u, v = z[k:k+2]
                    du, dv = z[k+4:k+6]
                    rates.extend([L*du+M*dv+Lr*u, J*du-L*dv+Jr*u-Lr*v])
    return rates


def integrate():
    start = endpoint('-.02039252800916616066999136772133', -1)
    finish = endpoint('.09314315886078981021481795370149', 1)
    y = ((A('.1')+(A('.01')+60*(A('1e-8')-3*s0*s0)).sqrt())/15).sqrt()
    base = [A(0), y, A(0), A(0)]+[A(k) for k in ([1,0,0,1]*2+[0]*4)*2]
    left = walk(A(0), base, start, -1, matrix)
    assert QR.contains_interior(left[0]**2*(2*left[3]).exp())
    before = finish-A('.00056')
    right = walk(A(0), base, before, 1, matrix)
    return start, finish, left, before, right


def rows(p, z, i, mode):
    a, c, center, _ = models[i]
    k = 4+12*i+4*(mode != 'point')
    r = center if mode == 'point' else center+A(0, DR)
    if mode == 'time':
        z = [Poly([u, v]) for u, v in zip(z, matrix(p, z), strict=True)]
        p = Poly([p, 1])
    elif mode == 'radius':
        r = Poly([r, 1])
        for j in range(k, k+4):
            z[j] = Poly([z[j], z[j+4]])
    _, (s, w, X, b, C, Hd, yd) = background(p, z)
    H, y, _, l = z[:4]
    assert abs(yd[0] if mode == 'time' else yd) > 0
    q = QR*(-2*l).exp()*r*r
    G = 1-3*a*X**2-5*c*X**3
    result = [[], []]
    for j in (k, k+2):
        u, v = z[j:j+2]
        lapse = ((H-s-b/2)*w*v-(9*s*s+G*q)*u)/C
        trace = -w*v-3*b*lapse/2
        result[0].append(trace)
        result[1].append(trace+(3*Hd-q)*y*lapse/yd)
    return result


def residuals(data, i, mode):
    start, finish, left, before, right = data
    end = finish+models[i][3]
    if mode != 'point':
        end += A(0, DT)
    out = walk(before, right, end, 1, matrix)
    incoming = rows(start, left.copy(), i, 'band' if mode == 'time' else mode)
    outgoing = rows(end, out, i, mode)
    return [det([u, v]) for u, v in zip(incoming, outgoing, strict=True)]


def check(data, i):
    value = residuals(data, i, 'point')
    dr, dt = [[f[1]*width for f in residuals(data, i, mode)]
              for mode, width in [('radius', DR), ('time', DT)]]
    print('model', models[i][:2])
    for key, pair in [('value', value), ('dr', dr), ('dt', dt)]:
        print(key, *(v.str(9) for v in pair))
    a, c = [u.mid() for u in dr]
    b, d = [u.mid() for u in dt]
    determinant = a*d-b*c
    assert abs(determinant) > 0
    maps = []
    for j, (u, v) in enumerate([(d, -b), (-c, a)]):
        def act(pair):
            return (u*pair[0]+v*pair[1])/determinant
        norm = abs((j == 0)-act(dr))+abs((j == 1)-act(dt))
        bound = abs(act(value))+norm
        print('coordinate', j, 'Lipschitz', norm.upper().str(8),
              'image', bound.upper().str(8))
        assert bound < 1
        maps.append((-act(value), (j == 0)-act(dr), (j == 1)-act(dt)))
    x = y = A(0, 1)
    for _ in range(4):
        x, y = [f+g*x+h*y for f, g, h in maps]
    radius, offset = models[i][2]+DR*x, models[i][3]+DT*y
    for label, interval in [('r', radius), ('offset', offset)]:
        print(label, interval.lower().str(16), interval.upper().str(16))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions')
    data = integrate()
    for index in range(2):
        check(data, index)
    print('PASS: one common zero per local rectangle')
