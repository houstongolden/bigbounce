"""First variation of the spacetime divergence of a normalized level-set normal."""
import sympy as sp

if not __debug__:
    raise RuntimeError('Run with assertions')

t, x, y, z, e = sp.symbols('t x y z e', real=True)
coords = [t, x, y, z]
a, b = [sp.Function(name, positive=True)(t) for name in ('a', 'b')]
alpha, shift, u, v, T = [sp.Function(name)(t, z)
                         for name in ('alpha', 'shift', 'u', 'v', 'T')]
# Include an arbitrary longitudinal metric perturbation. No ADM constraints.
g = sp.diag(-1-2*e*alpha, a*a*(1+2*e*u), a*a*(1+2*e*u), b*b*(1+2*e*v))
g[0, 3] = g[3, 0] = e*b*b*shift
level = t-e*T
grad = sp.Matrix([level.diff(c) for c in coords])


def linear(expr):
    return expr.subs(e, 0)+e*sp.cancel(expr.diff(e).subs(e, 0))


# Invert the full metric to first order using d(g^-1) = -g^-1 dg g^-1.
inv0 = g.subs(e, 0).inv()
inv = inv0-e*inv0*g.diff(e)*inv0
assert (g*inv-sp.eye(4)).applyfunc(linear).is_zero_matrix
volume = linear(sp.sqrt(-g.det()))
norm = linear(sp.sqrt(-(grad.T*inv*grad)[0]))
normal = (-inv*grad/norm).applyfunc(linear)
assert sp.simplify(linear((normal.T*g*normal)[0])+1) == 0
assert normal[0].subs(e, 0) == 1
flux = (volume*normal).applyfunc(linear)
theta = linear(sum(flux[i].diff(c) for i, c in enumerate(coords))/volume)
p, ell = a.diff(t)/a, b.diff(t)/b
base = 2*p+ell
assert sp.simplify(theta.subs(e, 0)-base) == 0
# Evaluate the scalar at the displaced event t_old = t + e*T.
response = sp.simplify(theta.diff(e)+T*base.diff(t))
fixed = 2*u.diff(t)+v.diff(t)-shift.diff(z)-base*alpha
assert sp.simplify(response-fixed-base.diff(t)*T-T.diff(z, 2)/b**2) == 0

# Pure coordinate perturbation of the same background and same physical surface.
# t_old=t+e*A, z_old=z+e*L, hence T=-A for a surface of constant old time.
A, L = [sp.Function(name)(t, z) for name in ('A', 'L')]
gauge = {alpha:A.diff(t), shift:L.diff(t)-A.diff(z)/b**2,
         u:p*A, v:ell*A+L.diff(z), T:-A}
assert sp.simplify(response.subs(gauge, simultaneous=True).doit()) == 0
# Unit timelike gradient is the proper-time condition.
assert sp.simplify(norm.diff(e)+alpha+T.diff(t)) == 0
k = sp.Symbol('k', positive=True)
wave = sp.Function('amplitude')(t)*sp.cos(k*z)
tilt = sp.simplify((response-fixed-base.diff(t)*T).subs(T, wave).doit())
assert sp.simplify(tilt+k**2*wave/b**2) == 0
assert sp.simplify(tilt-k**2*wave/b**2) != 0
print('PASS: inverse, future unit normal and background trace')
print('PASS: displaced divergence, time and spatial gauge cancellation')
print('PASS: proper-time condition and negative Fourier tilt')
