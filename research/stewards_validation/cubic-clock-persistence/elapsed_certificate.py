"""Cauchy enclosure of the 12-by-12 elapsed-time coefficient determinant."""
from flint import arb, acb
from elapsed import R, matrix

if not __debug__:
    raise RuntimeError("Assertions required")
K = R(arb('8.906660565627987e-6', '1e-20'))
center = R('5e-6')
box = acb(arb(0,'1.0001e-4'), arb(0,'1.0001e-4'))+center
for coord in ((box-center).real, (box-center).imag):
    assert coord.lower() < -arb('1e-4') and coord.upper() > arb('1e-4')
for sign in (-1, 1):
    assert K.real.contains_interior(arb('8.906660565627987e-6')+sign*arb('1e-20'))
M = matrix(box,K)
outer = arb(1)
for i in range(12):
    outer *= sum(abs(M[i,j]).upper()**2 for j in range(12)).sqrt()
outer = outer.upper()
assert outer.is_finite()
print('outer', outer.str(6), flush=True)


def certify(divisor):
    N = 256
    r = R('1e-4')/divisor
    rho = arb(1)/divisor
    q = arb(divisor)/20
    roots = [(R(2*j)/N).exp_pi_i() for j in range(N)]
    samples = [matrix(center+r*x,K).det() for x in roots]
    coeff = [sum(samples[j]*roots[(-j*n)%N] for j in range(N))/N for n in range(N)]
    assert all(0 in c.imag for c in coeff)
    err = outer*(rho**N/(1-rho**N)/(1-q)+(q*rho)**N/(1-q*rho))
    assert err < arb('1e-80')

    def value(t):
        f = arb(0)
        for c in reversed(coeff):
            f = f*t+c.real
        return f+arb(0,err.upper())

    print('radius', r.str(6), 'error', err.str(7))
    print('single box', value(arb(0,q)).str(8))
    # Exact dyadic centers and radii cover [-q,q] for both divisors.
    tiles = [value(arb(2*j-31,1)*q/32) for j in range(32)]
    hull = tiles[0]
    for part in tiles[1:]:
        hull = hull.union(part)
    print('bounds', hull.lower().str(12), hull.upper().str(12), flush=True)
    assert arb('3e-36') < hull < arb('1.7e-34')


for divisor in (5,10):
    certify(divisor)
print('PASS: uniform positive determinant at both sampling radii')
