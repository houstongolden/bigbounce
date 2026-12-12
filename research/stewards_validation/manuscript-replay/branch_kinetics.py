"""Exact kinetic block and pointwise axial gradient tests in the stated ADM model."""
import sympy as sp
from fractions import Fraction as Q
if not __debug__:
    raise RuntimeError("Enable assertions")

p,t,l,u,v,z,a,x,g,beta,b = sp.symbols("p t ell u v xi alpha X g beta b")
N = 1+a
# Two transverse log rates are p+t, p-t. u,v are their mean and half-difference
# velocity perturbations. The longitudinal log rate is ell and z is shift divergence.
h1,h2,h3 = p+t+u+v,p-t+u-v,l-z
L = (-(h1*h2+h2*h3+h3*h1)+(1-g)*x)/N + beta*x**2/N**3 + b*(h1+h2+h3)/(3*N**3)
w = sp.Matrix([u,v,z,a])
L2 = sp.expand((w.T*sp.hessian(L,w).subs(dict.fromkeys(w,0))*w)[0]/2)
D = p-b/2
C = x*(1-g+6*beta*x)+(2*p+l)*b+3*b**2/4
assert sp.expand(L2.diff(z)-2*(u-D*a))==0
block = sp.cancel(L2.subs(a,u/D))
assert sp.cancel(block-(v-t*u/D)**2-C*u**2/D**2)==0
assert sp.cancel(sp.det(sp.hessian(block,(u,v))/2)-C/D**2)==0
print("ADM Hessian, shift constraint, square completion and determinant passed")

# At mean H=0, b=gamma*y^3, y^2=2X and g(0)=1.1.
gamma = sp.Rational(3,1000)
K = 30*x-sp.Rational(1,10)
E = 2*K+12*gamma**2*x**2
assert sp.expand(C.subs({l:-2*p,beta:5,g:sp.Rational(11,10)}).subs(b**2,gamma**2*(2*x)**3)-x*E/2)==0
print("C = X E / 2 at the origin")
# Exact rational comparison to the smaller-branch interval surviving E>0.
fold = Q(1,300)
lower = Q('0.00333333331333333')
upper = Q('0.00333333331333334')
def det(q):
    return 60*q-Q(1,5)+12*Q(3,1000)**2*q**2
assert det(lower)<0<det(upper)
assert 15*(fold-lower)**2 < Q('6.001e-21')
print("Double positive-kinetic window has S_max - S < 6.001e-21")

# For d<X<=fold, |K|<1e-9, |R|<0.00012 and B< -0.0129.
assert Q(1,10)-30*lower<Q(1,10**9)
assert 10*fold**2+Q(2,10**8)<Q("0.00012")
assert 99*Q("2.237")/10**8-Q(11,4)*Q("1.414")*lower < -Q("0.0129")
assert Q("1.414")**2 < 2 and Q("2.237")**2 > 5
assert 2*Q(3,1000)*lower*Q("0.0129")-Q("0.00012")/10**9 > 210*det(fold)
print("Surviving smaller roots have Hdot > 210 in reduced Planck units")

# Axisymmetric axial waves only. At H=0 shear rate is stationary and Hdot, ydot
# follow from the two background equations without division by K.
W = sp.Rational(1,10**8)
B = 99*sp.sqrt(5)*W-11*sp.sqrt(2)*x/4
R = 2*(W-5*x*x)
hd = -(K*R+2*gamma*x*B)/E
yd = (3*gamma*x*R-B)*2/E
assert sp.cancel(2*hd-2*gamma*x*yd+R)==0
assert sp.cancel(6*gamma*x*hd+K*yd+B)==0
s = sp.sqrt((W+x/10-15*x*x)/3)
expected = {}
for f in (300*x*x+600000*x**3,2000000*x**3):
    F = 1+f
    G = F-2*x*f.diff(x)
    for root in (sp.Rational(1,100000),sp.Rational(1997,300000)):
        for direction in (1,-1):
            y = direction*sp.sqrt(2*x)
            d = -s-gamma*y**3/2
            dd = hd-3*gamma*x*yd
            gd = G.diff(x)*y*yd
            A = x*E/(2*d**2)
            speed = (gd*d-G*dd+2*s*G*d-F*d*d)/(x*E/2)
            def value(expr):
                return float(expr.subs(x,root).evalf(40))
            assert value(d)!=0 and value(A)*value(E)>0
            expected[int(f.coeff(x,2)),float(root),direction] = value(speed)
            assert (value(speed)>0) == (root < sp.Rational(1,300) or direction>0)
            print("mixed" if f.coeff(x,2) else "cubic",root,direction,
                  "A %.9g c_ax^2 %.9g"%(value(A),value(speed)))

import math
from pathlib import Path
import sys
from scipy.integrate import solve_ivp
code = Path(sys.argv[1]).resolve()/'frozen/e97a5ee4ccb70d3f9ec96777b2852219bd77484f/papers/cubic-boundary-response/code'
if not (code/'axial_dhost.py').is_file():
    raise FileNotFoundError(code)
sys.path.insert(0,str(code))
from axial_dhost import rhs


def flow(_,state):
    phi,H,Y,S,log_measure = state
    return Y,*rhs(phi,H,Y,S), H-4*S  # d ln(volume*q)/dt


def flux(state,c2,c3):
    phi,H,Y,S,log_measure = state
    X = Y*Y/2
    return math.exp(log_measure)*(1-3*c2*X**2-5*c3*X**3)/(H-S-.0015*Y**3)


for step in (1e-3,5e-4,2.5e-4):
    errors = []
    for (c2,X,direction),target in expected.items():
        c3 = 600000 if c2 else 2000000
        Y = direction*math.sqrt(2*X)
        S = math.sqrt((1e-8+X/10-15*X**2)/3)
        state = [0.,0.,Y,S,0.]
        def sample(dt):
            sol = solve_ivp(flow,(0,dt),state,method="DOP853",rtol=1e-12,atol=1e-19)
            assert sol.success
            return flux(sol.y[:,-1],c2,c3)
        slope = (sample(-2*step)-8*sample(-step)+8*sample(step)-sample(2*step))/(12*step)
        # Reconstruct C from unreduced Sigma, B and the shift coefficient.
        braiding = .003*Y**3
        shift = -S-braiding/2
        sigma = X*(-.1+30*X)+3*S*S
        kinetic = (sigma+2*(S-braiding)*shift-shift**2)/shift**2
        estimate = (slope+6*S*flux(state,c2,c3)-(1+c2*X**2+c3*X**3))/kinetic
        assert estimate*target>0
        errors.append(abs(estimate/target-1))
    print("flux step",step,"max relative error %.3g"%max(errors))
    assert max(errors)<1e-6
