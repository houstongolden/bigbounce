"""Backward forced packet plus adjoint. High precision states on a binary64 background."""
from pathlib import Path
import sys
from flint import arb as R, ctx
from bridge_scalar import b,src,line,cut,early,end,safe_switch
from cubic_exterior_transfer import bridge_material

if not __debug__:
    raise RuntimeError("enable assertions")
ctx.prec=int(sys.argv[2])
width=float(sys.argv[3])
record=Path(__file__).with_name('bridge-full.txt').read_text()
packet=next(s for s in record.split('\nwidth ')[1:] if float(s.split()[0])==width)
target=list(map(R,record.splitlines()[0].split()[3:]))
A,P,z,p,a,m=[target[i] for i in (0,1,6,7,12,13)]
ref=9*a+2*A*z
unit=R("1.094606789093913e-5")
k=R("8.906660565627987e-6")
ns=dict(vars(b),fixed=1.7725104203235656e-6)
exec(src.replace(line,"seed = fixed"),ns)
seed,ext,interior,axis=ns['legs']('DOP853')
l,r=b.RESCALED_CUT-width,b.RESCALED_CUT+width
bg,_=b.make_bridge(seed,ext,interior,l,r,"DOP853",switch_profile=safe_switch)
material=bridge_material(bg,axis(r),r,early,end,"DOP853")

def rhs(t,x):
    _,y,V,terms,*_=material(float(t))
    D,C,B,d,F,G,ai2,_=map(R,terms)
    n=unit/R(V)
    q=k*k*ai2
    A,P,z,p,a,m,g1,g2,g3,g4=x
    v=P*n
    J=(B-D)*d+4*G*q
    s=-v*A/4
    alpha=(D*n*p-J*z+(v*v-G*q*A*A)/4-(B-D)*s)/C
    dz=d*z+D*alpha+s
    xi=n*p+dz-B*alpha
    dp=(4*q*(F*z+G*alpha)-d*xi+(v*v+F*q*A*A)/2)/n
    da=n*m+v*(alpha-2*z)/2+xi*A/4
    dm=(-9*q*F*a-3*q*A*(2*F*z+G*alpha)/2+3*xi*v/4)/n
    # Reverse differentiation of the four higher rates at fixed A,P.
    bar_xi=-d*g2/n+A*g3/4+3*v*g4/(4*n)
    bar_dz=g1+bar_xi
    bar_alpha=D*bar_dz-B*bar_xi+4*q*G*g2/n+v*g3/2-3*q*A*G*g4/(2*n)
    dg1=J*bar_alpha/C-d*bar_dz-4*q*F*g2/n+v*g3+3*q*A*F*g4/n
    dg2=-n*(bar_xi+D*bar_alpha/C)
    rates=[v,-q*F*A/n,dz,dp,da,dm,dg1,dg2,9*q*F*g4/n,-n*g3]
    return [(e/R(y)).mid() for e in rates]

def advance(t,x,h):
    # Modified midpoint with even substep counts, extrapolate in 1/count^2.
    table=[]
    for count in (2,4,6,8,10,12,14):
        dt=h/count
        prev=x
        curr=[u+dt*v for u,v in zip(x,rhs(t,x))]
        for j in range(1,count):
            prev,curr=curr,[u+2*dt*v for u,v in zip(prev,rhs(t+j*dt,curr))]
        row=[[(u+v+dt*f)/2 for u,v,f in zip(prev,curr,rhs(t+h,curr))]]
        for j,old in enumerate(reversed(table)):
            factor=R(old[0]**2)/(count**2-old[0]**2)
            row.append([v+factor*(v-u) for u,v in zip(table[-1][1][j],row[-1])])
        table.append((count,row))
    return [e.mid() for e in row[-1]]

for mult in map(int,sys.argv[4:]):
    x=[A,P,z,p,a,m,2*A,R(0),R(9),R(0)]
    t=R(end)
    for stop,count in [(.093,10),(.09,12),(.07,10),(0.,15),(-.018,12),(-.0203,16),
                       (-.0205,24),(r,32),(l,48),(cut,25),(-2.,40),(-4.,80),(-4.65,110),(early,200)]:
        if stop<r and stop>l: continue
        if float(t)<=stop: continue
        h=(R(stop)-t)/(count*mult)
        for j in range(count*mult):
            x=advance(t+j*h,x,h)
        t=R(stop)
        if stop in (cut,early):
            name="at cut" if stop==cut else "early"
            expected=list(map(R,packet.split("required "+name+" ")[1].splitlines()[0].split()))
            parts=[u*v for u,v in zip(x[2:6],x[6:])]
            gain=sum(map(abs,parts))/abs(ref)
            discrepancy=max(float(abs(x[i]/expected[j]-1)) for i,j in enumerate([0,1,6,7,12,13]))
            print(ctx.prec,width,mult,stop,"gain",float(gain),"threshold",float(1/gain),
                  "packet rel diff",discrepancy,"parts",*map(float,parts),flush=True)
