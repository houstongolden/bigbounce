"""Angular sets for which the matched change exceeds the carried pair."""
from pathlib import Path
import sympy as sp

if not __debug__:
    raise RuntimeError('Assertions required')
t=sp.symbols('t')
def read(name):
    rows=Path(__file__).with_name(name).read_text().splitlines()
    return [sum(sp.Rational(v)*t**j for j,v in enumerate(row.split()[1:]))
            for row in rows if row.startswith('coeff ')]
r,d,u,w=read('pair36.txt')
assert [r,d,u,w]==read('pair28.txt')
def positive(poly):
    p=sp.Poly(poly,t)
    assert p.degree()==6 and p.LC()>0 and p.count_roots(-sp.oo,sp.oo)==0
den=r*r+d*d
positive(den-sp.Rational('1.97579e-5')**2*(1+t*t)**3)
positive(sp.Rational('2.08440')**2*den-u*u-w*w)
for h in [sp.Rational(1,10),1,10]:
    p=sp.Poly(u*u-r*r+h*h*(w*w-d*d),t)
    assert p.degree()==6 and p.LC()<0
    roots=p.intervals(eps=sp.Rational(1,10**22))
    assert len(roots)%2==0 and all(n==1 for _,n in roots)
    angles=[sp.atan((lo+hi)/2) for (lo,hi),_ in roots]
    print('weight',h,'intervals',len(angles)//2)
    for a,b in zip(angles[::2],angles[1::2]):
        print('%.13g %.13g width %.9g rad'%(float(a),float(b),float(b-a)))
