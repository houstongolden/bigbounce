"""Differentiate the draft's Appendix A before choosing cosmic time."""
import sympy as s
if not __debug__:
    raise RuntimeError("Enable assertions")
t = s.Symbol("t")
q,r,f,n = [s.Function(name)(t) for name in ("log_a","shear_coordinate","phi","lapse")]
g,V = (s.Function(name)(f) for name in ("g","V"))
H,y,b = q.diff(t),f.diff(t),r.diff(t)
X = y**2/2
gamma = s.Symbol("gamma")
volume = s.exp(3*q)
L = volume*(-3*(H**2-b**2)/n+(1-g)*X/n+5*X**2/n**3-n*V+gamma*H*y**3/n**3)


def el(z):
    residual = L.diff(z.diff(t)).diff(t)-L.diff(z)
    return s.expand((residual/volume).subs({n.diff(t):0,n:1}))


rho = (1-g)*X+15*X**2+3*gamma*H*y**3+V
assert s.expand(el(n)-rho-3*b**2+3*H**2)==0
assert s.expand(el(r)/6-b.diff(t)-3*H*b)==0
R = (1-g)*X+5*X**2-V+3*(H**2+b**2)
assert s.expand(-el(q)/3-2*H.diff(t)+2*gamma*X*y.diff(t)-R)==0
field = el(f).subs(H.diff(t),gamma*X*y.diff(t)-R/2)
den = 1-g+30*X+6*gamma*H*y+6*gamma**2*X**2
force = 3*gamma*X*R+g.diff(f)*X-V.diff(f)-3*H*y*(1-g+10*X+3*gamma*H*y)
assert s.expand(field-den*y.diff(t)+force)==0
print("PASS: lapse, shear, log scale and field equations at arbitrary H and gamma")
