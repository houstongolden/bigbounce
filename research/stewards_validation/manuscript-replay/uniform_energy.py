"""Exact first-order reduction in a constrained norm, including D=0 and G=0."""
import sympy as sp

if not __debug__:
    raise RuntimeError("Enable assertions")
D,G,F,C,d,l,p,k = sp.symbols("D G F C delta ell p k",real=True)
Dd,Gd,Cd,dd = sp.symbols("Ddot Gdot Cdot deltadot")
X,h,a,w = sp.symbols("X h a w")
theta,Delta = 2*p+l,l-p
# At zero velocities, the xi cross coefficient in the pinned ADM expansion:
# shift advection, volume times the linear kinetic invariant, braiding.
Z,R,b = sp.symbols("zeta chi b")
shift = 2*(p-theta)*Z+2*d*R+2*Z*(theta-l)+b*(2*Z-2*Z)/3
assert sp.expand(shift-2*(-Delta*Z+d*R))==0

# Reconstruct the canonical variables, with k the physical wavenumber.
mu = sp.Symbol('mu',positive=True)
L = D**2+mu**2*G**2
residual = (C*a-d*w)/k
zeta = (D*X-mu**2*G*residual/L)/k
chi = (h+d*X)/k
u = k*(G*X+D*residual/L)
assert sp.cancel(D*u+d*w-G*k**2*zeta-C*a)==0
assert sp.cancel(D*k*zeta+mu**2*G*u/k-L*X)==0

# Lower order placeholders are bounded linear forms on (X,h,a,w), for k>=1.
ra,rv,ru,rw = sp.symbols("ra rv ru rw")
alpha = a+ra/k
zd = Delta*zeta-d*chi+D*alpha
chd = w+d*alpha+rv/k
ud = -(theta+Delta)*u+F*k**2*zeta+G*k**2*alpha+ru
wd = d*u-F*k**2*chi+rw
# kdot = -ell*k. Include time variation of the transformation.
xd = ((Dd-l*D)*k*zeta+D*k*zd+mu**2*(Gd+l*G)*u/k+mu**2*G*ud/k
      -2*(D*Dd+mu**2*G*Gd)*X)/L
hd = k*(chd-l*chi)-dd*X-d*xd
ad = (Dd*u+D*ud+dd*w+d*wd-(Gd-2*l*G)*k**2*zeta-G*k**2*zd-Cd*a)/C

A = (l*G+Gd)*D-G*Dd-F*D**2
P = sp.Matrix([[A+(F-2*G)*d**2,(F-G)*d],[(F-G)*d,F]])
K = sp.diag(C,1)
O = sp.zeros(2)
J = sp.BlockMatrix([[O,sp.eye(2)],[-K.inv()*P,O]]).as_explicit()
S = sp.diag(P,K)
assert S*J+J.T*S==sp.zeros(4)
assert P.det().expand()==(F*A-G**2*d**2).expand()
assert sp.expand(A.subs(D,0)+G*Dd)==0
print("Shift identity, exact inverse, characteristic determinant and energy cancellation passed")
leading = J*sp.Matrix([X,h,a,w])
for name,actual,principal in zip("Xhaw",(xd,hd,ad,wd),leading,strict=True):
    remainder = sp.expand(sp.cancel((actual-k*principal)*C*L**2))
    powers = sorted({int(t.as_powers_dict().get(k,0)) for t in sp.Add.make_args(remainder)})
    assert max(powers)<=0
    print(name,"residual exponents of physical k",powers)
# Dropping Ddot would spoil the O(k) coefficient at the crossing.
assert sp.cancel((Dd*u).expand().coeff(k,1).subs(D,0)-Dd*G*X)==0
print("PASS: no positive powers in residual, Ddot term essential at D=0")

# Exact Legendre reduction for an arbitrary position coupling matrix Q.
# Rows are velocities (zeta, chi, odd), alpha, xi, two transverse shifts.
# The wave-dependent lapse coupling is isolated in the fourth row.
V = sp.Matrix(sp.symbols('Z R odd'))
mom = sp.Matrix(sp.symbols('u w wo'))
Q = sp.Matrix(7,3,sp.symbols("q0:21"))
Q[4,:] = sp.Matrix([[-Delta,d,0]])
Q[3,0] += G*k**2
T = sp.eye(7)
B,m = sp.symbols('B m')
T[:,3] = sp.Matrix([D,d,0,1,D-B,-2*m,0])
J0 = sp.diag(-1,1,1,C,0,sp.Rational(1,4),sp.Rational(1,4))
J0[0,4] = J0[4,0] = 1
source = mom.col_join(sp.zeros(4,1))-Q*V
rates = T*J0.inv()*T.T*source
lapse = rates[3]
assert sp.expand(C*lapse-D*mom[0]-d*mom[1]+G*k**2*V[0]+(T[:,3].T*Q.subs(k,0)*V)[0])==0
assert sp.expand(rates[0]-D*lapse-Delta*V[0]+d*V[1])==0
assert sp.expand(rates[1]-d*lapse-mom[1]+(Q[1,:]*V)[0])==0
# Hold lapse as its own variable, isolate the u and k² columns.
held = sp.Matrix([sp.expand(x-t0*lapse)+t0*a for x,t0 in zip(rates,T[:,3],strict=True)])
assert all(not x.has(k) for x in held)
assert held.diff(mom[0])==sp.eye(7)[:,4]
potential = sp.diag(F,-F,-F)*k**2+sp.Matrix(3,3,sp.symbols('r0:9'))
md = potential*V+Q.T*held-theta*mom
assert md.diff(mom[0])==sp.Matrix([-theta-Delta,d,0])
assert (md-md.subs(k,0)-k**2*sp.Matrix([F*V[0]+G*a,-F*V[1],-F*V[2]])).applyfunc(sp.expand)==sp.zeros(3,1)
print("Exact momentum and shift rows: all k² and longitudinal momentum coefficients passed")
