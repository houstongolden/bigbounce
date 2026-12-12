"""Validated phi-clock continuation from the bounce via box + Taylor remainder."""
from flint import arb as B,arb_series as Series,ctx
import sys
ctx.prec=256
N=20
ctx.cap=N+2
def profile(t,c,l,r):
    a,b=(t*l).exp(),(t*r).exp()
    return c/(a+b),-c*(a*l+b*r)/((a+b)*(a+b))
BRAID = B(".018")
def matter(t):
    g,gp=profile(t,B('2.2'),-B(200).sqrt(),B(50).sqrt())
    V,Vp=profile(t,B('-2e-8'),-B(20).sqrt(),100*B(20).sqrt())
    return g,gp,V,Vp
def field(t,H,y,s):
    g,gp,V,Vp=matter(t)
    X=y*y/2
    ray=(1-g)*X+5*X*X-V+3*(H*H+s*s)
    den=1-g+H*y*BRAID+30*X+X*X*B('.000054')
    field=3*H*y*(1-g+10*X+H*y*B('.009'))-gp*X+Vp
    dy=(X*ray*B('.009')-field)/den
    return [(B('.003')*X*dy-ray/2)/y,dy/y,-3*H*s/y],X*den
def jet(t,x,n):
    cols=[[v] for v in x]
    phi=Series([t,1])
    for j in range(n):
        rhs,_=field(phi,*map(Series,cols))
        for row,z in zip(cols,rhs):
            row.append(z[j]/(j+1))
    return cols
def step(t,x,h):
    T=t.union(t+h)
    dt=B(0).union(h)
    f,_=field(t,*x)
    box=[z+B(0,2*abs(h*d).upper()+B('1e-55')) for z,d in zip(x,f)]
    for _ in range(4):
        if not box[1]>0:return
        rates,C=field(T,*box)
        if not C>0:return
        pic=[z+dt*d for z,d in zip(x,rates)]
        if all(u.contains_interior(v) for u,v in zip(box,pic)):break
        box=[u.union(v)+B(0,v.rad()/4) for u,v in zip(box,pic)]
    else:return
    tail=[row[-1]*h**N for row in jet(T,box,N)]
    if not all(abs(a)<B('1e-28') for a in tail):return
    result=[]
    for row,rem in zip(jet(t,x,N-1),tail):
        z=B(0)
        for v in row[::-1]:z=v+h*z
        result.append(z+rem)
    return result,C.lower(),box[1].lower(),max(abs(a).upper() for a in tail)
def run(sign,s,expected=0):
    ref=B('-0.020392528009241486')
    checked=False
    X=(B('0.1')+(B('0.01')-60*(3*s*s-B('1e-8'))).sqrt())/30
    t=B(0)
    x=[B(0),(2*X).sqrt(),s]
    h=B(sign)/1024
    low=ymin=B(1)
    count=0
    target=B('.16' if sign<0 else '.0931431588607898')
    while not abs(t)>target:
        result=step(t,x,h)
        if result is None:
            h=h/2
            if abs(h)<B('1e-12'):raise RuntimeError((t,x))
            continue
        if sign<0 and t>ref and t+h<ref:
            special=step(t,x,ref-t)
            assert special is not None
            H,v,b=special[0]
            X=v*v/2
            g,_=profile(ref,B('2.2'),-B(200).sqrt(),B(50).sqrt())
            V,_=profile(ref,B('-2e-8'),-B(20).sqrt(),100*B(20).sqrt())
            rho=(1-g)*X+15*X*X+B('.009')*H*v**3+V
            assert rho>0
            fraction=3*b*b/rho
            print('reference shear fraction',fraction.lower().str(15),fraction.upper().str(15),flush=True)
            if expected:
                assert (fraction-B('0.01'))*expected>0
                return
            checked=True
        x,c,y,e=result
        t+=h
        low=min(low,c)
        ymin=min(ymin,y)
        count+=1
        if e<B('1e-36'):h*=2
        if count%200==0:print('step',count,t.str(6),h.str(5),x[1].rad().str(4),flush=True)
    assert sign>0 or checked
    assert low>B('9e-9') and ymin>B('0.00015')
    print('PASS',sign,count,t.str(9),low.str(9),ymin.str(9),[v.str(6) for v in x],flush=True)
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Assertions required')
    center=B('1.772509936512713e-6')
    radius=B('5e-21')
    for sign in (-1,1):
        run(-1,center+sign*radius,sign)
    for sign in (-1,1):
        run(sign,center+B(0,radius))
    print('Both endpoint signs and the entire intervening branch verified')
