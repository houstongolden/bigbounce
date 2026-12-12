"""Check one scalar mode directly against the ADM density and its first variations."""
from pathlib import Path
import sys
import sympy as s
sys.path.insert(0,str(Path(sys.argv[1]).resolve()))
from second_harmonic_response import regular_scalar, auxiliary_sources

if not __debug__:
    raise RuntimeError("enable assertions")
p,l,b,X,g,beta,V,f2,f3,K=s.symbols("p l b X g beta V f2 f3 K")
Z,r,a,h,u,A,v,e=s.symbols("Z r a h u A v e")
# e = epsilon^2. Spatial gauge has unit axial scale at the event.
# Eight nodes integrate the coefficient exactly (largest harmonic four).
def density(j,advection=True):
    t=s.pi*j/4
    c,m=s.cos(t),s.sin(t)
    q,w=s.cos(2*t),s.sin(2*t)
    N=1+e*a*q
    Y=X/N**2
    n=e*h*w/(2*K)
    U=e*r*q+n*2*K*e*Z*w
    W2=e*(v*c+int(advection)*n*K*A*m)**2
    R=16*K**2*e*Z*q-24*K**2*e**2*Z**2*w**2-2*e*K**2*A**2*m**2
    legs=(W2-(p+U)**2-2*(p+U)*(l-e*h*q))/N
    braid=b*(2*(p+U)+l-e*h*q)/(3*N**3)
    matter=N*((1-g)*Y+beta*Y**2-V)
    curvature=N*(1+f2*Y**2+f3*Y**3)*R/2
    return s.exp(2*e*Z*q)*(legs+braid+matter+curvature)

def coeff(j,adv=True):
    return s.diff(density(j,adv),e,2).subs(e,0)/2

raw=s.expand(sum(coeff(j) for j in range(8))/8)
# Remove the total time derivative of volume * m0 * Z^2 / 2.
m0=-2*(p+l)+2*b/3
L0=density(0).subs(e,0)
N0=p*p+2*p*l-b*(2*p+l)-(1-g)*X-3*beta*X**2-V
L=s.expand(raw-m0*Z*r-L0*Z**2-N0*a*Z)
D=p-b/2
B=p+l-b
S=X*(1-g)+6*beta*X**2-p*p-2*p*l+2*b*(2*p+l)
C=S+2*B*D-D**2
F=1+f2*X**2+f3*X**3
G=1-3*f2*X**2-5*f3*X**3
params=(D,C,B,l-p,F,G,4*K**2)
sources=auxiliary_sources(A,v,K,F,G)
# Compare *actual* code outputs to stationary action, without solving by D.
rate,du,lapse,shift,_=regular_scalar(Z,u,params,sources)
eq=[L.diff(r)-u,L.diff(a),L.diff(h),L.diff(Z)-du]
sol={r:rate,a:lapse,h:shift}
for name,expr in zip(('momentum','lapse','shift','scalar force'),eq):
    assert s.cancel(expr.subs(sol))==0,name
    print(name,'residual = 0')
H=s.hessian(L,(r,a,h))
det=s.factor(H.det())
assert s.expand(det+C)==0
print('stationarity determinant = -C, including D=0')
wrong=sum(coeff(j,False) for j in range(8))/8
error=s.factor((wrong-raw).diff(h))
assert error==-A*v/4
print('lost advection residual',error)
print('area term:',s.factor(L.diff(Z)))
