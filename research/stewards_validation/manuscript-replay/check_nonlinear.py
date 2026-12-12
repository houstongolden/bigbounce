"""Verify exit norms, signed margins and numerical controls from printed data."""
from pathlib import Path
from math import hypot

root=Path(__file__).resolve().parent
lines=(root/'nonlinear-exit.txt').read_text().splitlines()
poly=[list(map(float,s.split()[7:])) for s in
      (root/'absolute-exit.txt').read_text().splitlines()[4:7]]
def ratios(pairs):
    c,k,e=pairs
    return [hypot(x-c[0],y-c[1])/hypot(*c) for x,y in (k,e)]
def distance(a,b):
    return max(abs(x-y) for x,y in zip(a,b,strict=True))
def series(eps):
    return ratios([[p[j]+eps**2*p[j+2]+eps**4*p[j+4] for j in (0,1)] for p in poly])

assert len(lines)==15+9*4
tests={}
for start in range(15,len(lines),4):
    tag,m,n,amp,tol,adj,match,method,k,e=lines[start+3].split()
    pairs=[]
    for i,label in enumerate('CKE'):
        kind,name,steps,before,after,x,y=lines[start+i].split()
        assert (kind,name)==('trajectory',label)
        if match=='True':
            assert float(after)<1e-12
        pairs.append([float(x),float(y)])
    q=ratios(pairs)
    assert distance(q,[float(k),float(e)])<1e-13
    assert q[0]<series(0)[0] and q[1]>series(0)[1]
    tests[int(m),float(amp),float(tol),adj,match,method]=q

def run(m=6,eps=.2,tol=2e-12,adj='True',match='True',method='DOP853'):
    return tests[m,eps,tol,adj,match,method]
for eps in (.05,.1,.2):
    base=run(eps=eps)
    error=distance(base,series(eps))
    print(eps,'ratios',*base,'max difference from seventh-order pairs',error)
    assert error<2e-6
for name,variant in [('4 modes',run(m=4)),('8 modes',run(m=8)),
                     ('raw',run(adj='False')),('RK45',run(method='RK45',tol=2e-11))]:
    err=distance(variant,run())
    print(name,err)
    assert err<3e-8
print('looser tolerance',distance(run(m=4),run(m=4,tol=2e-10)))
print('omit rematch',distance(run(),run(match='False')))
assert distance(run(),run(match='False'))>3e-5
