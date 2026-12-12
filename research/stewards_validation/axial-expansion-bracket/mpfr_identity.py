"""Verify the Friedmann first integral used by the calibration check."""
from sympy import symbols, diff, cancel, Rational as Q

if not __debug__:
    raise RuntimeError('Assertions required')
H,y,s,g,gp,V,Vp = symbols('H y s g gp V Vp')
X = y**2/2
gamma = Q(3,1000)
ray = (1-g+5*X)*X-V+3*(H**2+s**2)
den = 1-g+30*X+6*gamma*H*y+6*gamma**2*X**2
dy = (3*gamma*X*ray+gp*X-Vp-3*H*y*(1-g+10*X+3*gamma*H*y))/den
dH = gamma*X*dy-ray/2
rho = (1-g)*X+15*X**2+3*gamma*H*y**3+V
E = 3*H**2-rho-3*s**2
rates = {H:dH,y:dy,s:-3*H*s,g:gp*y,V:Vp*y}
dE = sum(diff(E,k)*v for k,v in rates.items())
assert cancel(dE+3*H*E)==0
assert cancel((3*s**2-Q(1,100)*rho)-Q(3,100)*(101*s**2-H**2)-E/100)==0
print('PASS: constraint propagation and shear calibration')
