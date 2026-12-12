"""Equal-energy phase comparison of third harmonics on four exit surfaces."""
import sys,json,math
from pathlib import Path
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
sys.path.insert(0,str(Path(sys.argv[1]).resolve()))
from axial_dhost import integrate,density,rhs,matter,BETA,GAMMA
from regular_axial import background
if not __debug__: raise RuntimeError("enable assertions")
d=json.loads((Path(sys.argv[1]).parent/'data/tensor-state-transport.json').read_text())
early,cut,end=[d[x+'_phi'] for x in ('early','reference','exit')]
def shear(seed):
    H,y,s,*_=integrate(seed)(cut)
    return 3*s*s/density(cut,H,y)-.01
sol,axis=background(brentq(shear,0,1e-5,xtol=5e-17),5e-13)
def params(t):
    H,y,s,_,log=sol(t)
    p,l=H-s,H+2*s
    b=GAMMA*y**3
    x=y*y/2
    F=1+2e6*x**3
    G=1-1e7*x**3
    K=d['fixed_k']*math.exp(-axis(t))
    D=p-b/2
    B=p+l-b
    C=x*(1-matter(t)[0])+6*BETA*x*x+3*H*b+3*b*b/4
    unit=d['fixed_momentum_unit']*math.exp(-3*log)
    return H,y,p,l,F,G,K,D,B,C,unit
def flow(t,state,read=False):
    H,y,p,l,F,G,k,D,B,C,m=params(t)
    A,P,Z,U,a,r=state.reshape(6,-1)
    v=P*m
    # Solve constraints and scalar evolution without the homogeneous sector.
    h=-v*A/4
    alpha=(D*U*m-((B-D)*(l-p)+4*G*k*k)*Z+(v*v-G*(k*A)**2)/4-(B-D)*h)/C
    zd=(l-p)*Z+D*alpha+h
    xi=U*m+zd-B*alpha
    ud=4*k*k*(F*Z+G*alpha)-(l-p)*xi+(v*v+F*(k*A)**2)/2
    ad=m*r+v*(alpha-2*Z)/2+xi*A/4
    rd=-9*F*k*k*a-1.5*(2*F*Z+G*alpha)*k*k*A+.75*xi*v
    if read:
        dh,dy,_=rhs(t,H,y,(l-p)/3)
        delay=np.array([Z*0,-Z/p,y*alpha/dy,-(2*zd-xi-3*H*alpha)/(3*dh)])
        return 9*a+2*A*Z+(4.5*v-2.25*l*A+2*p*A)*delay
    return np.array([v,-F*k*k*A/m,zd,ud/m,ad,rd/m]).ravel()/y
def probe(theta,method):
    c,s=np.cos(theta),np.sin(theta)
    *_,F,G,K,D,B,C,m=params(early)
    scale=K*np.sqrt(F)/m
    a,b=.8192279148168076,-.46656965309535636
    init=np.zeros((6,len(theta)))
    init[:2]=[a*c-b*s/scale,b*c+a*s*scale]
    assert np.max(abs(np.hypot(init[0],init[1]/scale)-np.hypot(a,b/scale)))<1e-13
    def solve(left,right,x):
        out=solve_ivp(flow,(left,right),x.ravel(),method=method,rtol=2e-12,
                      atol=np.repeat([1e-15,1e-18,1e-23,1e-19,1e-24,1e-22],x.shape[1]))
        assert out.success
        return out.y[:,-1].reshape(x.shape)
    carry=solve(early,cut,init)
    reset=carry.copy()
    reset[2:]=0
    out=solve(cut,end,np.hstack([carry,reset]))
    return flow(end,out,True).reshape(4,2,-1)
def basis(theta):
    c,s=np.cos(theta),np.sin(theta)
    return np.array([c**3,c*c*s,c*s*s,s**3]).T
def fit(offset,method):
    angles=np.arange(4)*np.pi/4+offset
    rows=probe(angles,method)
    return np.linalg.solve(basis(angles),rows.reshape(-1,4).T).T.reshape(4,2,4)
def roots(coef):
    assert abs(coef[3])>1e-14
    z=np.roots(coef[::-1])
    assert all(abs(x.imag)>1e-7 or x.imag==0 for x in z)
    return sorted(float(np.arctan(x.real)%np.pi) for x in z if x.imag==0)
def intervals(a,b):
    cuts=sorted([0.,np.pi,*roots(a),*roots(b)])
    return [(lo,hi) for lo,hi in zip(cuts,cuts[1:]) if np.prod(np.array([a,b])@basis((lo+hi)/2))<0]
def report(x):
    for i,name in enumerate(['field','area','kinetic','expansion']):
        a,b=x[i]
        print(name,'carry',*a,'reset',*b,flush=True)
        print('roots',roots(a),roots(b))
        for tag,first in [('carry vs reset',a),('field reset vs reset',x[0,1])]:
            windows=intervals(first,b)
            print(tag,windows,'length/pi',sum(h-l for l,h in windows)/np.pi)
from scipy.integrate import quad
from tensor_state_transport import feedback_equations,ATOL
def metrics(a,b):
    def dot(a,b,lo=0,hi=np.pi):
        return quad(lambda t:(basis(t)@a)*(basis(t)@b),lo,hi,epsabs=1e-32,epsrel=1e-12)[0]
    aa,bb=dot(a,a),dot(b,b)
    windows=intervals(a,b)
    return np.array([sum(hi-lo for lo,hi in windows)/np.pi,
                     dot(a,b)/np.sqrt(aa*bb),
                     sum(dot(a,a,lo,hi) for lo,hi in windows)/aa,
                     sum(dot(b,b,lo,hi) for lo,hi in windows)/bb])
if __name__=='__main__':
    x=fit(0.,'DOP853')
    report(x)
    y=fit(.17,'Radau')
    print('max coefficient difference',np.max(abs(x-y)))
    report(y)
    for a,b in [(0,1),(0,2),(0,3)]:
        value=metrics(x[a,1],x[b,1])
        print('field vs',b,'opposite, cosine, opposite square shares',*value)
        np.testing.assert_allclose(value,metrics(y[a,1],y[b,1]),rtol=1e-8,atol=1e-12)
    assert np.max(abs(x-y))<1e-12
    assert max(np.max(abs(np.subtract(roots(a),roots(b)))) for a,b in zip(x.reshape(-1,4),y.reshape(-1,4)))<1e-8
    # Withheld phases evaluated with the full packet, including both scalar
    # sectors and all momenta. Probe inside every interval of the reset comparison.
    full,local=feedback_equations(sol,axis,d['fixed_hubble_unit'],d['fixed_momentum_unit'],d['fixed_k'])
    def direct(t):
        a,b=.8192279148168076,-.46656965309535636
        *_,F,G,k,D,B,C,m=params(early)
        scale=k*np.sqrt(F)/m
        w=np.zeros(14)
        w[:2]=[a*np.cos(t)-b*np.sin(t)/scale,b*np.cos(t)+a*np.sin(t)*scale]
        def leg(start,stop,w):
            out=solve_ivp(full,(start,stop),w,rtol=2e-12,atol=ATOL,method='DOP853')
            assert out.success
            return out.y[:,-1]
        past=leg(early,cut,w)
        reset=np.zeros(14)
        reset[:2]=past[:2]
        def read(w):
            H,Y,s,*_=sol(end)
            dh,dy,_=rhs(end,H,Y,s)
            *_,A,v,_,(Z,alpha,xi),_,zd,_=local(end,w)
            T=np.array([0.,-Z/(H-s),Y*alpha/dy,(xi+3*H*alpha-2*zd)/(3*dh)])
            return 9*(w[12]+T*(v/2-(H+2*s)*A/4))+2*A*(Z+(H-s)*T)
        return np.stack([read(leg(cut,end,i)) for i in (past,reset)],axis=1)
    cuts=sorted([0.,np.pi,*roots(x[0,1]),*roots(x[3,1])])
    for lo,hi in zip(cuts,cuts[1:]):
        t=(lo+hi)/2
        pred=x@basis(t)
        actual=direct(t)
        print('withheld',t,'reset field, expansion',actual[0,1],actual[3,1],'max error',np.max(abs(actual-pred)),flush=True)
        assert np.max(abs(actual-pred))<1e-12
        assert np.array_equal(np.sign(actual),np.sign(pred))
