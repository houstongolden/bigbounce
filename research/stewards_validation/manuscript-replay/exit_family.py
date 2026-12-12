"""Uniform sign test over the affine family of sixth-order preparations."""
from fractions import Fraction as F
from pathlib import Path
from math import sqrt

root=Path(__file__).resolve().parent
S=F(1,25)
def dot(x,y):
    return sum(a*b for a,b in zip(x,y,strict=True))

def diff(x,y):
    return [a-b for a,b in zip(x,y,strict=True)]

def read(name,offset):
    lines=(root/name).read_text().splitlines()
    return [list(map(F,line.split()[7:])) for line in lines[offset:offset+3]]

for offset in (0,4):
    old=read('absolute-exit.txt',offset)
    new=read('physical-exit.txt',offset)
    for a,b in zip(old,new,strict=True):
        assert max(map(abs,diff(a[:4],b[:4])))<F('1e-13')
    c=old[0]
    q2=dot(diff(old[1][:2],c[:2]),diff(old[1][:2],c[:2]))/dot(c[:2],c[:2])
    assert (1-q2)**2+3<16
    for i,sign in [(1,-1),(2,1)]:
        p=old[i].copy()
        p[:2]=old[1][:2]
        d=diff(p[:4],c[:4])
        a=sign*2*(dot(d[:2],d[2:])-q2*dot(c[:2],c[2:4]))
        b=sign*(dot(d[2:],d[2:])-q2*dot(c[2:4],c[2:4]))
        floor=a+min(0,S*b)
        # The seventh-order carried row is fixed. Use identical cubic
        # and quintic centers, varying only the seventh-order alternative.
        endpoints=[c[4:]+table[i][4:] for table in (old,new)]
        R=F('1.71e-6')
        assert max(dot(v,v) for v in endpoints)<R**2
        M=F('5.2e-5')
        assert sum((abs(v[j])+S*abs(v[j+2]))**2 for v in (c,p) for j in range(2))<M*M
        assert abs(c[0])-S*abs(c[2])>S*S*R
        penalty=4*(2*M+S*S*R)*S*R
        assert floor>penalty
        print(offset,i,'floor',float(floor),'penalty',float(penalty),
              'ratio',float(floor/penalty),'max norm',sqrt(max(dot(v,v) for v in endpoints)))
