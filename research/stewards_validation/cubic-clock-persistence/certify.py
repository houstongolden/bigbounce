from jet import R,ctx,matrix
from flint import arb,acb
import sys
clock=sys.argv[1]
if clock not in ("field","kinetic"):raise ValueError(clock)
print(clock)
K=R(arb('8.906660565627987e-6','1e-20'))
N=192
center=R('5e-6')
r=R('2e-5')
box=acb(arb(0,'1.0001e-4'),arb(0,'1.0001e-4'))+center
if not __debug__: raise RuntimeError("Assertions required")
for coord in ((box-center).real,(box-center).imag):
    assert coord.lower() < -arb('1e-4') and coord.upper() > arb('1e-4')
assert K.real.contains_interior(arb('8.906660565627987e-6')+arb('1e-20'))
assert K.real.contains_interior(arb('8.906660565627987e-6')-arb('1e-20'))
M=matrix(box,K,clock)
outer=arb(1)
for i in range(10):
    outer*=sum(abs(M[i,j]).upper()**2 for j in range(10)).sqrt()
outer=outer.upper()
assert outer.is_finite()
print('outer',outer.str(6),flush=True)
assert outer.is_finite()
roots=[(R(2*j)/N).exp_pi_i() for j in range(N)]
samples=[matrix(center+r*x,K,clock).det() for x in roots]
coeff=[sum(samples[j]*roots[(-j*n)%N] for j in range(N))/N for n in range(N)]
assert all(0 in c.imag for c in coeff)
print('coeff',[c.real.str(5) for c in coeff[:8]])
q=arb(1)/4
rho=arb(1)/5
err=outer*(rho**N/(1-rho**N)/(1-q)+(q*rho)**N/(1-q*rho))
print('error',err.str(7))
def value(t):
    f=arb(0)
    for c in reversed(coeff):
        f=f*t+c.real
    return f+arb(0,err.upper())
interval=value(arb(0,q))
print('determinant endpoints',interval.lower().str(10),interval.upper().str(10))

if clock=='kinetic':
    assert interval>arb('2e-13') and interval<arb('2.34e-12')
else:
    assert interval>arb('-1.83e-23') and interval<arb('-1.28e-23')
assert err<arb('1e-30')
print('PASS: strict sign enclosure over the full seed interval')
