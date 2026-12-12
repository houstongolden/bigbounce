"""Exact rank witnesses at rational benchmark points, in field time.

Pure Python. No calls to the manuscript solver or to an interval package.
"""
from fractions import Fraction
from itertools import product
from math import isqrt

if not __debug__:
    raise RuntimeError("Run with assertions")

SEEDS = ('0', '1.7725099365126887e-6', '1.7725104203235656e-6', '1e-5')
K = '8.906660565627987e-6'


def residue(text, p):
    q = Fraction(text)
    return (q.numerator * pow(q.denominator, -1, p)) % p


def split(seed, start=1009):
    # Search for a small prime at which every radical splits into distinct roots.
    for p in range(start, 30000):
        if any(p % i == 0 for i in range(2, isqrt(p)+1)):
            continue
        s = residue(seed, p)
        d = (residue('0.01', p)-60*(3*s*s-residue('1e-8', p))) % p
        if not all(pow(v, (p-1)//2, p) == 1 for v in (2, 5, d)):
            continue
        roots = {i*i % p: i for i in range(1, p)}
        ys = [(residue('.1', p)+sign*roots[d])*pow(15, -1, p) % p
              for sign in (-1, 1)]
        if not all(z in roots for z in ys):
            continue
        branches = list(product((roots[2], -roots[2]), (roots[5], -roots[5]),
                                [sign*roots[z] for z in ys for sign in (-1, 1)]))
        if all(witness(p, s, residue(K, p), *args) for args in branches):
            return p, branches
    raise ArithmeticError('no witness prime')


class Jet:
    # Polynomial arithmetic modulo phi^width, using only integer operations.
    def __init__(self, x):
        self.c = ([x % P] if isinstance(x, int) else x)[:width]
        self.c += [0]*(width-len(self.c))

    @staticmethod
    def asjet(x):
        return x if isinstance(x, Jet) else Jet(x)

    def __add__(self, other):
        return Jet([(a+b) % P for a,b in zip(self.c, self.asjet(other).c, strict=True)])

    __radd__ = __add__

    def __neg__(self):
        return Jet([(-x) % P for x in self.c])

    def __sub__(self, other):
        return self + (-other)

    def __rsub__(self, other):
        return -self + other

    def __mul__(self, other):
        if isinstance(other, int):
            return Jet([x*other % P for x in self.c])
        return Jet([sum(a*b for a,b in zip(self.c[:j+1], other.c[j::-1])) % P
                    for j in range(width)])

    __rmul__ = __mul__

    def __truediv__(self, other):
        den = self.asjet(other).c
        inv = pow(den[0], -1, P)
        out = []
        for j, a in enumerate(self.c):
            out.append((a-sum(den[j-i]*out[i] for i in range(j)))*inv % P)
        return Jet(out)

    def __rtruediv__(self, other):
        return Jet(other)/self


def exp_linear(a):
    terms = [1]
    for j in range(1, width):
        terms.append(terms[-1]*a*pow(j, -1, P) % P)
    return Jet(terms)


def geometry(z, root2, root5):
    H, y, shear, volume, q = z
    def profile(amp, a, b):
        l, r = exp_linear(a), exp_linear(b)
        val = residue(amp, P)/(l+r)
        return val, -val*(a*l+b*r)/(l+r)
    g, gp = profile('2.2', -10*root2, 5*root2)
    potential, vp = profile('-2e-8', -2*root5, 200*root5)
    X = y*y/2
    gamma = residue('.003', P)
    b = gamma*y*y*y
    # Differentiate Friedmann and solve with Raychaudhuri in proper time.
    rho_y = y*(1-g+30*X+9*gamma*H*y)
    rhs = (vp-gp*X)*y-18*H*shear*shear
    ray = -2*X*(1-g+10*X)-3*H*b-6*shear*shear
    yd = ((6*H-3*b)*ray-2*rhs)/(2*rho_y-(6*H-3*b)*gamma*y*y)
    hd = (ray+gamma*y*y*yd)/2
    assert not any((3*H*H-3*shear*shear-(1-g)*X-15*X*X-3*H*b-potential).c)
    p, l = H-shear, H+2*shear
    sigma = X*(1-g+30*X)-p*p-2*p*l+6*H*b
    D, B = p-b/2, p+l-b
    C = sigma+2*B*D-D*D
    f = 2000000*X*X*X
    rates = [hd, yd, -3*H*shear, 3*H*volume, -2*l*q]
    return [r/y for r in rates], (D, B, C, l-p, 1+f, 1-5*f, yd, p, l)


def perturb(z, bg, coeff):
    _, y, _, volume, q = bg
    D, B, C, delta, F, G, yd, p, l = coeff
    A, M, Z, U, a, W, delay = z
    v = M/volume
    gradient = q*A*A
    hz, ha, hxi = -(v*v+F*gradient)/2, (v*v-G*gradient)/4, -v*A/4
    J = (B-D)*delta+4*G*q
    lapse = (D*U/volume-J*Z)/C + (ha-(B-D)*hxi)/C
    zd = delta*Z+D*lapse+hxi
    shift = U/volume+zd-B*lapse
    ud = 4*q*(F*Z+G*lapse)-delta*shift-hz
    ad = W/volume+v*(lapse-2*Z)/2+shift*A/4
    wd = -9*F*q*a-3*(2*F*Z+G*lapse)*q*A/2+3*shift*v/4
    rates = [v,-volume*F*q*A,zd,volume*ud,ad,volume*wd,-lapse]
    field = 9*a+2*A*Z
    tilt = 9*v/2+(2*p-9*l/4)*A
    return [r/y for r in rates], [field, yd*field+y*lapse*tilt, field+delay*tilt]


def rank(rows):
    rows = [list(r) for r in rows]
    n = 0
    for j in range(len(rows[0])):
        pivot = next((i for i in range(n,len(rows)) if rows[i][j] % P), None)
        if pivot is None:
            continue
        rows[n], rows[pivot] = rows[pivot], rows[n]
        inv = pow(rows[n][j], -1, P)
        for i in range(n+1, len(rows)):
            factor = rows[i][j]*inv % P
            rows[i] = [(a-factor*b) % P for a,b in zip(rows[i],rows[n])]
        n += 1
    return n


def witness(prime, seed, k, r2, r5, y0, check=None):
    global P, width
    P = prime
    # Noncanonical probes with both tensor directions and both scalar data.
    probes = [(1,i,0,0,0,0,0) for i in (0,1,2,3)]
    for j in (2,3,4,5,6):
        for i in ((0,) if j in (4,5) else (1,2)):
            row = [1,i,0,0,0,0,0]
            row[j] = 1
            probes.append(tuple(row))
    assert len(probes) == 12
    bg = [[x % P] for x in (0,y0,seed,1,k*k)]
    states = [[[x] for x in probe] for probe in probes]
    try:
        for width in range(1,13):
            base = list(map(Jet, bg))
            db, coeff = geometry(base, r2, r5)
            if not coeff[6].c[0]:  # local kinetic graph
                return False
            outputs = []
            def advance(state, rates):
                for var, rate in zip(state, rates, strict=True):
                    var.append(rate.c[-1]*pow(width,-1,P) % P)
            for state in states:
                dz, out = perturb(list(map(Jet, state)), base, coeff)
                outputs.append(out)
                advance(state, dz)
            advance(bg, db)
    except ValueError:  # nonunit denominator at this reduction
        return False
    if check is not None:
        return check(outputs, prime)
    return (rank([f.c[:10] for f,_,_ in outputs[:10]]) == 10 and
            rank([g.c[:11] for _,g,_ in outputs[:10]]) == 10 and
            rank([h.c for _,_,h in outputs]) == 12)


if __name__ == '__main__':
    for seed in SEEDS:
        prime, branches = split(seed)
        print(seed, prime, len(branches), 'ranks 10 10 12', flush=True)
