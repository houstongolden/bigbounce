"""Derive the flux sign from the momentum constraint, with a negative control."""
from sympy import symbols, cancel
H,d,D,C,F,G,q,z,u,Dp,Gp=symbols("H d D C F G q z u Dp Gp")
J=d*(D+d)+G*q
a=(D*u-J*z)/C
zd=d*z+D*a
xi=u+zd-(2*D+d)*a
ud=F*q*z+G*q*a-d*xi-3*H*u
assert cancel(ud-((F*q-d*d)*z-(d+3*H)*u+J*a))==0
ell=H+2*d/3
w=u-J*z/D
def derivative(rate):
    return 3*H*w+sum(w.diff(x)*v for x,v in
        [(u,rate),(z,zd),(D,Dp),(d,-3*H*d),(q,-2*ell*q),(G,Gp)])
mass=d*d*(3+(2*d-3*H)/D-Dp/D**2)
g=D*(Gp+ell*G-F*D)-G*Dp
expected=-d*w-(mass+q*g/D**2)*z
assert cancel(derivative(ud)-expected)==0
wrong=cancel(derivative(ud-2*J*a)-expected)
assert wrong!=0 and cancel(wrong+2*J*a)==0
print("PASS: +J alpha, flux identity, wrong sign leaves -2 J alpha")
