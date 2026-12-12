"""Proper-time Taylor replay. Midpoint arithmetic, not interval certification."""
import sys
import flint
from flint import arb as R, arb_series as S, ctx
from pathlib import Path

if not __debug__:
    raise RuntimeError('Assertions required')
order, digits = map(int,sys.argv[1:3])
assert 16 <= order <= 48 and 30 <= digits <= 100
ctx.dps=digits
ctx.cap=order+1
k=R('8.906660565627987e-6')
unit=R('1.094606789093913e-5')
seed=R('1.7725104203235656e-6')
early,cut,end=map(R,['-0.16','-0.020392528009241486','0.0931431588607898'])
gamma=R('.003')
def profile(phi,a,b,c):
    u,v=(b*phi).exp(),(c*phi).exp()
    return a/(u+v),-a*(b*u+c*v)/((u+v)*(u+v))

def rates(state):
    phi,H,y,logvol,axis=state[:5]
    s=seed*(-logvol).exp()
    g,dg=profile(phi,R('2.2'),-R(200).sqrt(),R(50).sqrt())
    U,dU=profile(phi,R('-2e-8'),-R(20).sqrt(),100*R(20).sqrt())
    X=y*y/2
    ray=(1-g)*X+5*X*X-U+3*(H*H+s*s)
    dy=(3*gamma*X*ray-3*H*y*(1-g+3*gamma*H*y+10*X)+dg*X-dU)/(
        1-g+6*gamma*H*y+30*X+6*gamma*gamma*X*X)
    out=[y,gamma*X*dy-ray/2,dy,3*H,H+2*s]
    if len(state)==5:
        return out
    b=gamma*y*y*y
    D=H-s-b/2
    B=2*H+s-b
    C=X*(1-g+30*X)+3*H*b+3*b*b/4
    F=1+2000000*X*X*X
    G=6-5*F
    q=k*k*(-2*axis).exp()
    for j in range(5,len(state),6):
        A,v,Z,u,a,p=state[j:j+6]
        h=-v*A/4
        lapse=(D*u-4*q*G*Z+(v*v-G*q*A*A)/4-(B-D)*(3*s*Z+h))/C
        dz=3*s*Z+D*lapse+h
        shift=u+dz-B*lapse
        du=4*q*(F*Z+G*lapse)-3*s*shift+(v*v+F*q*A*A)/2-3*H*u
        da=p+v*(lapse/2-Z)+shift*A/4
        dp=-9*F*q*a-3*(2*F*Z+G*lapse)*q*A/2+3*shift*v/4-3*H*p
        out.extend([v,-3*H*v-F*q*A,dz,du,da,dp])
    return out

def evaluate(row,h):
    acc=row[-1]
    for c in reversed(row[:-1]):
        acc=c+h*acc
    return acc.mid()

def evolve(x,target):
    direction=1 if x[0]<target else -1
    for step in range(10000):
        assert x[2]>0
        coeff=[[v.mid()] for v in x]
        for n in range(1,order+1):
            rhs=rates([S(row,prec=n) for row in coeff])
            for row,f in zip(coeff,rhs):
                row.append((f[n-1]/n).mid())
        # Select a proper-time step from the two highest Taylor coefficients.
        h=direction*R(min((1e-28/max(float(abs(row[j])),1e-300))**(1/j)
                          for row in coeff for j in (order-1,order)))
        if direction*(evaluate(coeff[0],h)-target)>=0:
            dh=[i*c for i,c in enumerate(coeff[0])][1:]
            for _ in range(9):
                h=(h-(evaluate(coeff[0],h)-target)/evaluate(dh,h)).mid()
            result=[evaluate(row,h) for row in coeff]
            assert abs(result[0]-target)<R('1e-27')
            print('event',float(target),'steps',step+1,flush=True)
            return result
        x=[evaluate(row,h) for row in coeff]
    raise RuntimeError('event missed')

def signal(x):
    A,v,Z,u,a,p=x[5:]
    dx=rates(x)
    return 9*a+2*A*Z,9*dx[9]+2*v*Z+2*A*dx[7]

z=(R('.1')+(R('.01')-60*(3*seed*seed-R('1e-8'))).sqrt())/30
print('python-flint',flint.__version__,'order',order,'digits',digits,flush=True)
start=evolve([R(0),R(0),(2*z).sqrt(),R(0),R(0)],early)
omega=k*(-start[4]).exp()*(1+2000000*(start[2]*start[2]/2)**3).sqrt()
A=R('.8192279148168076')
v=R('-.46656965309535636')*unit*(-start[3]).exp()
if sys.argv[3:]==['pair']:
    from exit_pair import check
    check(R,A,v,omega,start,cut,end,evolve,signal,k)
    sys.exit()
if sys.argv[3:]:
    raise SystemExit("Only optional argument is pair")
rows=[line.split() for line in Path(__file__).with_name('wave-scan.txt').read_text().splitlines()
      if line.startswith('carried zero mod pi')]
assert len(rows)==3
angles=[R(row[4]) for row in rows]
eps=R('1e-8')
for t in angles+[a-eps for a in angles]+[a+eps for a in angles]:
    start.extend([A*t.cos()-v*t.sin()/omega,v*t.cos()+omega*A*t.sin(),*([R(0)]*4)])
incoming=evolve(start,cut)
for i in range(3):
    x=incoming[:5]+incoming[5+6*i:11+6*i]
    val,slope=signal(x)
    reset=x[:7]+[R(0),R(0),val/9,R(0)]
    reset[-1]=(slope-signal(reset)[1])/9
    assert max(abs(a-b) for a,b in zip(signal(reset),(val,slope)))<R('1e-27')
    incoming.extend(reset[5:])
final=evolve(incoming,end)
def read(i):
    return signal(final[:5]+final[5+6*i:11+6*i])[0]
for i,t in enumerate(angles):
    carried=read(i)
    left,right=read(i+3),read(i+6)
    assert left*right<0
    delta=read(i+9)-carried
    print('bracket %.12g %.12g'%(float(left),float(right)))
    print('angle %.13g carried %.12g change %.12g'%(float(t),float(carried),float(delta)),flush=True)
    assert abs(carried)<R('1e-13') and abs(delta-R(rows[i][-1]))<R('1e-17')
