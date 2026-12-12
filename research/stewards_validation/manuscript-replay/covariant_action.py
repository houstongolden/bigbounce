"""Check Ilyas et al. (2002.08269v2) Eqs. 2.3–2.5 and 3.1, homogeneous Case 1."""
import sympy as sp

if not __debug__:
    raise RuntimeError("Enable assertions")

t = sp.Symbol("t")
N, a, b, c, phi = [sp.Function(k)(t) for k in "N a b c phi".split()]
g, V = (sp.Function(k)(phi) for k in ("g", "V"))
beta, gamma, c1, c2 = sp.symbols("beta gamma c1 c2")
indices = range(4)
metric = sp.diag(N**2, -a**2, -b**2, -c**2)
inv = metric.inv()


def d(expr, i):
    return expr.diff(t) if i == 0 else sp.S.Zero


def connection(i, j, k):
    return inv[i, i]*(d(metric[i, k], j) + d(metric[i, j], k) - d(metric[j, k], i))/2


C = sp.MutableDenseNDimArray([connection(i, j, k) for i in indices
                             for j in indices for k in indices], (4, 4, 4))
ricci = sum(inv[i, i]*sum(
    d(C[k, i, i], k) - d(C[k, k, i], i)
    + sum(C[k, k, m]*C[m, i, i] - C[k, i, m]*C[m, k, i] for m in indices)
    for k in indices) for i in indices)
grad = sp.Matrix([d(phi, i) for i in indices])
mixed = inv * sp.Matrix(4, 4, lambda i, j: d(grad[j], i) - C[0, i, j]*grad[0])
box = mixed.trace()
L1 = (mixed**2).trace()
L2 = box**2
L3 = box*(grad.T*mixed*inv*grad)[0]
L4 = (grad.T*mixed**2*inv*grad)[0]
X = (grad.T*inv*grad)[0]/2
v = phi.diff(t)/N
vol = a*b*c
rates = [z.diff(t)/(N*z) for z in (a, b, c)]
theta = sum(rates)
q = sum(h**2 for h in rates)
assert sp.expand(ricci + 2*theta.diff(t)/N + theta**2 + q) == 0
assert sp.expand(box - v.diff(t)/N - v*theta) == 0
print("Metric contraction and scalar Hessian trace passed")

x = sp.Symbol("x")
poly = c1*x**2 + c2*x**3
# Remove apparent poles before evaluating at vanishing field velocity.
J = sp.cancel(-poly/(2*x))
A = sp.cancel((poly - 2*x*poly.diff(x))/(2*x**2))
assert J.subs(x, 0) == 0 and A.subs(x, 0) == -3*c1/2
extra = (J*(L1-L2) + A*(L4-L3)).subs(x, X)/2
f = poly.subs(x, X)
matter = (1-g)*X + beta*X**2 - V
raw = N*vol*(-(1+f)*ricci/2 + extra + matter + gamma*X*box)
boundary = vol*((1+f)*theta + gamma*v**3/6)
reduced = N*vol*((q-theta**2)/2 + matter + gamma*theta*v**3/3)
assert sp.expand(raw - boundary.diff(t) - reduced) == 0
print("Triaxial action identity passed with arbitrary lapse and regular X=0 coefficients")


def variation(L, z):
    return sp.expand(L.diff(z) - L.diff(z.diff(t)).diff(t)
                     + L.diff(z.diff(t, 2)).diff(t, 2))


for field in (N, a, b, c, phi):
    assert variation(raw, field) == variation(reduced, field)
    print("Euler-Lagrange identity passed for", field)

H, s, y = sp.symbols("H s y")
axial = (reduced/(N*vol)).subs({a.diff(t): a*(H-s), b.diff(t): b*(H-s),
                               c.diff(t): c*(H+2*s), phi.diff(t): y})
kinetic = y**2/2
target = (-3*(H**2-s**2)/N + (1-g)*kinetic/N + beta*kinetic**2/N**3
          - N*V + gamma*H*y**3/N**3)
assert sp.expand(N*axial - target) == 0
print("Axial integrand matches profile_obstruction.py")

# The second trace-free rate adds one independent square to the shear.
r = sp.Symbol("r")
tri = (reduced/vol).subs({a.diff(t): a*(H-s+sp.sqrt(3)*r),
                          b.diff(t): b*(H-s-sp.sqrt(3)*r),
                          c.diff(t): c*(H+2*s), phi.diff(t): y})
assert sp.expand(tri - target - 3*r**2/N) == 0
assert sp.expand(tri.diff(r) - 6*r/N) == 0
assert sp.expand(tri.diff(s) - 6*s/N) == 0
print("Two independent shear rates enter through 3*(s**2+r**2)/N")
