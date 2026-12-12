"""Enclose h at entry for every leading-response fit in the elapsed box."""
from exceptional import enclose, R, K, V
import shoot
from shoot import B, Series
from conservation import C as residual  # run symbolic check before integrating

def start(slope=False, velocity='6.42510310594978e-6'):
    s = R('9.39740978684667e-6')
    v = R(velocity)
    polys = enclose('elapsed',s,(v/V).real,24,fit="slope" if slope else True)
    vals = [p[0,0]+B(0,sum(abs(x).upper() for k,x in p.items() if k!=(0,0)).upper()) for p in polys]
    assert 0 not in vals[0]
    if slope:
        vals[1:] = [(-1)**i * B('1e-9') * a for i,a in enumerate(vals[1:])]
    Z,u,a,p,h = [x/vals[0] for x in vals[1:]]
    seed = s.real+B(0,'1e-11')
    X = (B('.1')+(B('.01')-60*(3*seed*seed-B('1e-8'))).sqrt())/30
    A,w = (B(0),B(0)) if slope else (B(1),v.real+B(0,'5e-11'))
    return [B(0),(2*X).sqrt(),seed,B(0),A,w,Z,u,h]


def rhs(z,H,y,s,l,A,v,Z,u,h,*cubic):
    f,C = shoot.field(z,H,y,s)
    X = y*y/2
    b = B('.003')*y*y*y
    D,L = H-s-b/2,2*H+s-b
    q,F,G = K.real**2*(-2*l).exp(),1+2000000*X**3,1-10000000*X**3
    hx = -v*A/4
    alpha = (D*u-((L-D)*3*s+4*G*q)*Z+(v*v-G*q*A*A)/4-(L-D)*hx)/C
    zd = 3*s*Z+D*alpha+hx
    xi = u+zd-L*alpha
    ud = 4*q*(F*Z+G*alpha)-3*s*xi+(v*v+F*q*A*A)/2-3*H*u
    rates = [H+2*s,v,-3*H*v-F*q*A,zd,ud,-alpha]
    if cubic:
        a,p,*gain = cubic
        rates += [p+v*(alpha-2*Z)/2+xi*A/4,
                  -3*H*p-9*F*q*a-3*(2*F*Z+G*alpha)*q*A/2+3*xi*v/4]
        if gain:
            U,W,*extra = gain
            rates += [W,-3*H*W-9*F*q*U]
            if extra:
                # Unit incoming cubic momentum and two scalar response columns.
                U2,W2,*pairs = extra
                rates += [W2,-3*H*W2-9*F*q*U2]
                assert len(pairs)==10
                for i in (0,5):
                    z1,u1,h1,a1,p1 = pairs[i:i+5]
                    al = (D*u1-((L-D)*3*s+4*G*q)*z1)/C
                    dz = 3*s*z1+D*al
                    shift = u1+dz-L*al
                    rates += [dz,4*q*(F*z1+G*al)-3*s*shift-3*H*u1,-al,
                              p1+v*(al-2*z1)/2+shift*A/4,
                              -3*H*p1-9*F*q*a1-3*(2*F*z1+G*al)*q*A/2+3*shift*v/4]
    return f+[r/y for r in rates],C


def jet(t,x,n):
    cols=[[v] for v in x]
    phi=Series([t,1])
    for j in range(n):
        rates,_=rhs(phi,*map(Series,cols))
        for row,z in zip(cols,rates,strict=True):
            row.append(z[j]/(j+1))
    return cols


def step(t,x,h):
    T=t.union(t+h)
    dt=B(0).union(h)
    f,_=rhs(t,*x)
    box=[z+B(0,2*abs(h*d).upper()+B('1e-55')) for z,d in zip(x,f)]
    for _ in range(4):
        if not box[1]>0:return
        rates,C=rhs(T,*box)
        if not C>0:return
        pic=[z+dt*d for z,d in zip(x,rates)]
        if all(u.contains_interior(v) for u,v in zip(box,pic)):break
        box=[u.union(v)+B(0,v.rad()/4) for u,v in zip(box,pic)]
    else:return
    tail=[row[-1]*h**N for row in jet(T,box,N)]
    if not all(abs(a)<B('1e-17') for a in tail):return
    result=[]
    for row,rem in zip(jet(t,x,N-1),tail):
        z=B(0)
        for v in row[::-1]:z=v+h*z
        result.append(z+rem)
    return result,C.lower(),box[1].lower(),max(abs(a).upper() for a in tail)

def constrain(t,x):
    H,y,s = x[:3]
    g,_ = shoot.profile(t,B('2.2'),-B(200).sqrt(),B(50).sqrt())
    V,_ = shoot.profile(t,B('-2e-8'),-B(20).sqrt(),100*B(20).sqrt())
    c = V+3*s*s-3*H*H
    # With c negative the positive root is unique, even with y inside b.
    if c<0:
        b = 1-g+B('.018')*H*y
        root = (b*b-60*c).sqrt()
        X = -2*c/(root+b) if b>0 else (root-b)/30
        x[1] = y.intersection((2*X).sqrt())


N=14
assert shoot.ctx.cap > N


def propagate(x):
    print('start',[a.str(6) for a in x],flush=True)
    t=B(0)
    h=-B(1)/1024
    low_y=low_C=B(1)
    steps=0
    for count in range(3000):
        end = t+h < B('-.16')
        trial = B('-.16')-t if end else h
        result = step(t,x,trial)
        if result is None:
            h/=2
            if abs(h)<B('1e-10'):
                raise ArithmeticError(t,x)
            continue
        x,c,y,e=result
        steps+=1
        low_y=min(low_y,y)
        low_C=min(low_C,c)
        t+=trial
        constrain(t,x)
        if count%100==0 or end:
            print(count,t.str(7),h.str(4),x[1].str(7),x[-1].str(7),flush=True)
        if end:
            assert t.contains(B('-.16'))
            assert low_y > 0 and low_C > 0
            assert 0 not in x[-1]
            print('PASS steps',steps,'min y',low_y.str(8),'min C',low_C.str(8))
            print('entry h',x[-1].lower().str(12),x[-1].upper().str(12))
            return x[-1]
        if e<B('1e-23'):
            h*=2
    else:
        raise ArithmeticError('entry not reached')


if __name__ == '__main__':
    offset = propagate(start())
    assert B('49.75') < offset < B('49.77')
