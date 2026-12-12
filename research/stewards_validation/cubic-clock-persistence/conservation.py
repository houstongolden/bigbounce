"""Verify exact propagation of the Friedmann constraint for shoot.field."""
import sympy as sp

H,y,s,g,gp,V,Vp = sp.symbols('H y s g gp V Vp')
X = y*y/2
gamma = sp.Rational(3,1000)
ray = (1-g)*X+5*X**2-V+3*(H**2+s**2)
den = 1-g+6*gamma*H*y+30*X+6*gamma**2*X**2
force = 3*H*y*(1-g+10*X+3*gamma*H*y)-gp*X+Vp
dy = (3*gamma*X*ray-force)/den
dh = gamma*X*dy-ray/2
C = (1-g)*X+15*X**2+3*gamma*H*y**3+V+3*s**2-3*H**2
cdot = sum(C.diff(v)*f for v,f in [(H,dh),(y,dy),(s,-3*H*s),(g,gp*y),(V,Vp*y)])
if sp.factor(cdot+3*H*C) != 0:
    raise ArithmeticError('Friedmann residual drift')
print('PASS: dC/dt = -3 H C for the Friedmann residual C')
