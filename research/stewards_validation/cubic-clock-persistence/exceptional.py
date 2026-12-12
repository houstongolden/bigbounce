"""Certify exceptional contact by a real two-dimensional sign test."""
from math import comb
from flint import arb, acb
import jet
import elapsed
from jet import R, acb_mat

if not __debug__:
    raise RuntimeError('Assertions required')

K = R('8.906660565627987e-6')
V = R('0.0005')


def response_rows(bg, clock):
    d = 6 if clock == 'elapsed' else 5
    if d == 6:
        data = [elapsed.column(bg, x) for x in elapsed.points]
    else:
        data = [jet.column(bg, x, clock) for x in jet.probes]
    # Resolve pure cubic and coupled linear columns in the monomial basis.
    rows = []
    for j in range(d+2):
        a,b,c,e,f,g,h,i,l,r,*delay = [col[j] for col in data]
        row = [[a, (c-e)/2-b, (c+e)/2-a, b], [f-a,h-b], [g-a,i-b], [l], [r]]
        if delay:
            row.append([delay[0]-a, delay[1]-b])
        rows.append([[x*V**n for n,x in enumerate(col)] for col in row])
    return rows


def forms(bg, clock, outer=False, fit=False):
    rows = response_rows(bg, clock)
    d = len(rows)-2
    result = []
    first = rows[:d-1]
    blocks = [first+[row] for row in rows[d-1:]] + [[r[1:] for r in first]]
    if fit:
        # Cramer numerators, replacing each response column by minus the forcing.
        blocks = blocks[-1:] + [[r[1:i]+[[-x for x in r[0]]]+r[i+1:] for r in first]
                               for i in range(1,d)]
    if fit == 'slope':
        # Last column of inverse H by cofactors (zero-based row 4).
        assert d == 6
        blocks = blocks[:1]+[[r[1:i]+r[i+1:] for r in first[:-1]] for i in range(1,d)]
    for block in blocks:
        degree = sum(len(p)-1 for p in block[0])
        if outer:
            bound = arb(1)
            for col in zip(*block, strict=True):
                bound *= sum(sum(abs(x).upper() for x in p)**2 for p in col).sqrt()
            result.append(bound.upper())
            continue
        roots = [(R(2*j)/(degree+1)).exp_pi_i() for j in range(degree+1)]
        vals = [acb_mat([[sum(x*t**j for j,x in enumerate(col)) for col in row]
                         for row in block]).det() for t in roots]
        result.append([sum(x*roots[-j*n % len(roots)] for j,x in enumerate(vals))/len(roots)
                       for n in range(len(roots))])
    return result


def enclose(clock, center, t0, N, fit=False, radius="1e-7"):
    box = center + acb(arb(0,'1.0001e-4'),arb(0,'1.0001e-4'))
    for coord in ((box-center).real,(box-center).imag):
        assert coord.lower() < -arb('1e-4') and coord.upper() > arb('1e-4')
    bounds = forms(jet.background(box,K),clock,True,fit)
    roots = [(R(2*j)/N).exp_pi_i() for j in range(N)]
    samples = [forms(jet.background(center+R('1e-8')*x,K),clock,False,fit) for x in roots]
    q, rho = arb('1e-3'), arb('1e-4')
    error = rho**N/(1-rho**N)/(1-q)+(q*rho)**N/(1-q*rho)
    out = []
    for i,bound in enumerate(bounds):
        assert bound.is_finite()
        coeff = {}
        for j in range(len(samples[0][i])):
            values = [a[i][j] for a in samples]
            c = [sum(x*roots[-n*h % N] for h,x in enumerate(values))/N for n in range(N)]
            assert all(0 in x.imag for x in c)
            for n,x in enumerate(c):
                a = x.real*q**n
                if n==0:
                    a += arb(0,(error*bound).upper())
                for h in range(j+1):
                    coeff[n,h] = coeff.get((n,h),arb(0))+a*comb(j,h)*t0**(j-h)*arb(radius)**h
        out.append(coeff)
    return out


def certify(clock,s,t,N=24):
    center = R('5e-6')*(1+R(s))
    t0 = arb(t)
    bg = jet.background(center+R(arb(0,'1.0001e-11')),K)
    assert bg[-2][0].real > 0
    assert bg[-1][0].real > 0 or bg[-1][0].real < 0
    a,b,c,h = enclose(clock,center,t0,N)
    keys = [(1,0),(0,1)]
    inv = acb_mat([[p[k] for k in keys] for p in [a,b]]).inv()
    # Use one fixed real matrix, even though the series are enclosures.
    inv = acb_mat([[inv[i,j].real.mid() for j in range(2)] for i in range(2)])
    assert 0 not in inv.det()
    print(clock,'s',center.real.str(18),'v',(V.real*t0).str(18))
    # The two preconditioned determinants differ from (x,y) by < 1.
    for i in (0,1):
        diff = {k:inv[i,0].real*a[k]+inv[i,1].real*b[k] for k in a}
        diff[keys[i]] -= 1
        err = sum(abs(x).upper() for x in diff.values())
        print('residual',err.str(6))
        assert err < 1
    # Leading response block and order-(d+1) obstruction.
    for p in (h,c):
        val = p[0,0]+arb(0,sum(abs(x).upper() for k,x in p.items() if k!=(0,0)).upper())
        print('minor',val.str(8))
        assert 0 not in val


def replay(N):
    certify('field','-0.8167887897794235','0.013742654215067512',N)
    certify('kinetic','0.5458483068045875','-0.02627288503951571',N)
    certify('elapsed','0.879481957369334','0.01285020621189956',N)


if __name__ == '__main__':
    for n in (24, 32):
        print('samples', n)
        replay(n)
