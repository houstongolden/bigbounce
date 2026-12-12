"""First-order eikonal and conformal expansion checks on displaced endpoints."""
import sympy as s

if not __debug__:
    raise RuntimeError('Assertions required')
u,lam,e = s.symbols('u lambda e')
h = (4*u*(1-u))**3
for edge in (0,1):
    assert all(s.diff(h,u,k).subs(u,edge)==0 for k in range(3))
O,Od,Odd,T,Td,H,Hd,alpha,q,F = s.symbols('O Od Odd T Td H Hd alpha q F')
# In uniform-field coordinates, spatial clock derivatives and shift are
# first order. They enter the norm only at second order.
norm = ((O-e*(Od*T+O*Td))/(O*(1+e*alpha)))**2
assert s.simplify(s.diff(norm,e).subs(e,0).subs(Td,-alpha-Od*T/O))==0
# F already includes the field-slice perturbation; add the time shift and tilt.
theta = 3*H+e*(F+(3*Hd-q)*T)
O_at = O+e*Od*T
normal_O = (1-e*alpha)*(Od+e*Odd*T)
probe = (theta+3*normal_O/O_at)/O_at
linear = s.diff(probe,e).subs(e,0)
assert s.expand(linear.subs({O:1,Od:0,Odd:0})-F-(3*Hd-q)*T)==0
# A fixed endpoint unit alone would not remove this contamination.
assert s.expand(linear.subs({O:1,Od:0})-F-(3*Hd-q)*T)==3*Odd*T
print('PASS: eikonal, endpoint jets, displaced trace, nonzero second-derivative control')
