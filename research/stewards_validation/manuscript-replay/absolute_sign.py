"""Rational sign checks on the printed seventh-order coefficient centers."""
from fractions import Fraction as F
from pathlib import Path
from math import sqrt
import sys

S=F(1,25)
L=F(1,100000)
def dot(a,b):
    return sum(x*y for x,y in zip(a,b,strict=True))

def diff(a,b):
    return [x-y for x,y in zip(a,b,strict=True)]

def square(v):
    return [sum(dot(v[i],v[k-i]) for i in range(3) if 0<=k-i<3) for k in range(5)]

if sys.argv[1:] not in ([],['physical']):
    raise SystemExit('usage: python absolute_sign.py [physical]')
name='physical-exit.txt' if sys.argv[1:] else 'absolute-exit.txt'
lines=Path(__file__).with_name(name).read_text().splitlines()
assert len(lines)==8
for i in (0,4):
    rows=[]
    for j,label in enumerate(('C','K','E')):
        line=lines[i+j].split()
        assert line[2]==label
        rows.append([list(map(F,line[k:k+2])) for k in (7,9,11)])
    c,k,e=rows
    # A fresh round trip evolves each cubic center separately. Verify the
    # reported ratios on the raw rows first, then impose the common center.
    raw_e=e[0]
    mismatch=max(map(abs,diff(k[0],raw_e)))
    print(line[0],'cubic mismatch',float(mismatch))
    assert mismatch < (F('1e-15') if sys.argv[1:] else F('1e-16'))
    e[0]=k[0]  # common by construction
    q2=dot(diff(k[0],c[0]),diff(k[0],c[0]))/dot(c[0],c[0])
    assert (1-q2)**2+3<16  # Frobenius bound on H
    for label,p,sign in [('K',k,-1),('E',e,1)]:
        gap=[diff(a,b) for a,b in zip(p,c,strict=True)]
        f=[sign*(x-q2*y) for x,y in zip(square(gap),square(c),strict=True)]
        assert f[0]==0
        # Square the reported ratio series and multiply by the squared
        # carried norm. Recover both coefficients via the resulting identity.
        raw_gap=gap.copy()
        if label=='E':
            raw_gap[0]=diff(raw_e,c[0])
        a=square(raw_gap)
        b=square(c)
        raw_q2=a[0]/b[0]
        linear=(a[1]-raw_q2*b[1])/b[0]
        quadratic=(a[2]-raw_q2*b[2]-linear*b[1])/b[0]
        q=sqrt(raw_q2)
        slope=float(linear)/(2*q)
        second=(float(quadratic)-slope*slope)/(2*q)
        reported=list(map(float,lines[i+3].split()[-6:]))
        offset=0 if label=='K' else 3
        assert max(abs(v-w) for v,w in zip([q,slope,second],reported[offset:offset+3],strict=True))<1e-11
        floor=f[1]+sum(min(0,f[j])*S**(j-1) for j in range(2,5))
        # Bound each row component by sum of absolute terms on [0,S].
        bound2=sum(sum(abs(v[j])*S**j for j in range(3))**2
                   for pair in [c,p] for v in zip(*pair))
        M=F('0.000052')
        assert bound2 < M*M
        assert abs(c[0][0])-S*abs(c[1][0])-S*S*abs(c[2][0]) > S**3*L
        penalty=4*(2*M+S**3*L)*S**2*L
        assert floor>penalty
        print(line[0],label,'signed floor',float(floor),'tail penalty',float(penalty),
              'joint seventh norm',sqrt(dot(c[2],c[2])+dot(p[2],p[2])))
        for s in (F('.01'),S):
            def value(poly):
                return sum(v*s**j for j,v in enumerate(poly))
            ratio=sqrt(value(square(gap))/value(square(c)))
            print('epsilon',sqrt(s),'ratio',ratio,'change',ratio-sqrt(q2))
