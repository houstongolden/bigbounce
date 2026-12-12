"""Continue the joint axial lapse zero under a symmetric proper-time average."""
from proper_replay import right,seed,profiles,background,gamma,end
from math import exp
from scipy.optimize import brentq,root
from scipy.integrate import solve_ivp
from numpy.polynomial.legendre import leggauss
import numpy as np

def D0(t):
    _,y,H,N,_=right(t)
    return H-seed*exp(-3*N)-gamma*y**3/2
star=brentq(D0,0,end,xtol=1e-17)
phi,y0,H0,N0,S0=right(star)
s0=seed*exp(-3*N0)
_,dy,dh,_,_=background(star,right(star))
slope=dh+3*H0*s0-1.5*gamma*y0*y0*dy
assert slope>0
# State coordinates zeta and half momentum per volume in model units.
def local(t,model,qstar):
    phi,y,H,N,S=right(t)
    s=seed*exp(-3*N)
    g=profiles(phi)[0]
    b=gamma*y**3
    X=y*y/2
    C=X*(1-g+30*X)+3*H*b+.75*b*b
    F,G=(1+2e6*X**3,1-1e7*X**3) if model=='cubic' else (
          1+300*X**2+6e5*X**3,1-900*X**2-3e6*X**3)
    q=qstar*exp(2*(N0+2*S0-N-2*S))
    D=H-s-b/2
    delta=3*s
    J=delta*(D+delta)+G*q
    a=np.array([-J,D])/C
    M=np.array([[delta-D*J/C,D*D/C],
                [F*q-delta**2-J*J/C,-delta+D*J/C-3*H]])
    return a,M,G,C

def average(model,qstar,center,h,n,kinetic=False):
    # Evolve both independent columns from the centre to every quadrature node.
    coords,weights=leggauss(n)
    total=np.zeros(2)
    for sign in (-1,1):
        def rhs(x,P):
            M=local(center+x*h,model,qstar)[1]
            return h*(M@P.reshape(2,2)).ravel()
        out=solve_ivp(rhs,(0,sign),np.eye(2).ravel(),method='DOP853',
                      rtol=1e-12,atol=1e-19,dense_output=True)
        assert out.success
        for x,w in zip(coords,weights):
            if sign*x>0:
                a=local(center+x*h,model,qstar)[0]
                if kinetic:
                    a=a*(right(center+x*h)[1]/y0)**2
                total+=w*(a@out.sol(x).reshape(2,2))/2
    return total

def predict(model,q0,G,C,step):
    # Differentiate the background only. Keep the comoving wave fixed.
    def values(t):
        a,M,_,Ct=local(t,model,q0)
        return np.array([D0(t),Ct,-a[0]*Ct])
    mid=values(star)
    lo,hi=values(star-step),values(star+step)
    dp,cp,jp=(hi-lo)/(2*step)
    dpp,_,jpp=(hi+lo-2*mid)/step**2
    force=local(star,model,q0)[1][1,0]
    time2=-(dpp/slope-2*cp/C-2*(3*s0+3*H0))/6
    q2=(-jp*time2+(-jpp+2*jp*(cp/C-3*s0)+2*slope*force)/6)/G
    return np.array([q2/q0,time2])

for model in ('cubic','mixed'):
    _,_,G,C=local(star,model,0)
    q0=-9*s0*s0/G
    print(model,'half-width, q/q0, center offset, fractional q change/h^2, time shift/h^2, original normalized residual, 32-node residual')
    prediction=(4*predict(model,q0,G,C,1e-5)-predict(model,q0,G,C,2e-5))/3
    print('predicted quadratic coefficients',*prediction)
    guess=np.zeros(2)
    scales=np.array([9*s0*s0,slope*.001])/C
    for h in (1e-5,2e-5,5e-5,.0001,.0002,.0005,.001):
        def f(x,n=16):
            return average(model,q0*(1+x[0]),star+.001*x[1],h,n)/scales
        initial=max(abs(f([0.,0.])))
        ans=root(f,guess,tol=1e-10)
        guess=ans.x
        residual=max(abs(f(guess,32)))
        print(h,1+guess[0],.001*guess[1],guess[0]/h**2,.001*guess[1]/h**2,initial,residual,flush=True)
        if h==.0001:
            np.testing.assert_allclose(guess*[1,.001]/h**2,prediction,rtol=1e-4)
        assert residual<1e-9 and initial>1e-10 and 1+guess[0]>0

# The weight X(t)/X0 changes the time coefficient only.
for model in ('cubic','mixed'):
    _,_,G,C=local(star,model,0)
    q0=-9*s0*s0/G
    prediction=(4*predict(model,q0,G,C,1e-5)-predict(model,q0,G,C,2e-5))/3
    prediction[1]-=2*dy/(3*y0)
    scales=np.array([9*s0*s0,slope*.001])/C
    for h in (.0001,.0002):
        def kinetic(x,n=16):
            return average(model,q0*(1+x[0]),star+.001*x[1],h,n,True)/scales
        x=root(kinetic,np.zeros(2),tol=1e-10).x
        fitted=x*[1,.001]/h**2
        err=max(abs(kinetic(x,32)))
        print('kinetic',model,h,'predicted',*prediction,'fitted',*fitted,'residual',err)
        assert err<1e-9
        np.testing.assert_allclose(fitted,prediction,rtol=1e-4)
