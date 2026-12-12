"""Exact second variation for a real axial mode of the specified unitary-gauge ADM action."""
from sympy import symbols, diff, expand, simplify, Rational as R, Matrix, cancel

if not __debug__:
    raise RuntimeError('Run with assertions')

p, l, X, b, K, K1, K2, F, F1, q = symbols('p l X b K K1 K2 F F1 q')
z, j, a, xi, e, co, si = symbols('z j alpha xi e cos sin')
# Unscaled cosine amplitudes with <cos^2> = <sin^2> = 1/2.
# N^z = e xi sin(kz)/k and P = N K^x_x, L = N K^z_z.
N = 1+e*a*co
P, L = p+e*j*co+e**2*xi*z*si**2, l-e*xi*co
curvature = q*(4*e*z*co-6*e**2*z**2*si**2)
dX = X*(N**-2-1)
matter = K+K1*dX+K2*dX**2/2
volume = 1+2*e*z*co+2*e**2*z**2*co**2
density = volume*(-(P**2+2*P*L)/N + N*matter
                  + b*(2*P+L)/(3*N**3) + N*(F+F1*dX)*curvature/2)
quadratic = expand(diff(density, e, 2).subs(e, 0)/2)
avg = quadratic.coeff(co, 2)+quadratic.coeff(si, 2)  # real orthonormal mode
assert expand(quadratic - quadratic.coeff(co, 2)*co**2 - quadratic.coeff(si, 2)*si**2) == 0

U, W, lapse = symbols('U W lapse')
background = -(U**2+2*U*W)/lapse + lapse*(K+K1*X*(lapse**-2-1))+b*(2*U+W)/(3*lapse**3)
at = {U:p,W:l,lapse:1}
L0, LP, LN = [f.subs(at) for f in (background, diff(background,U), diff(background,lapse))]
# Subtract d(V LP z^2)/dt / V using (V LP)'/V = 2 L0; lapse constraint LN=0.
shell = expand(avg-2*LP*z*j-2*L0*z**2-2*LN*z*a)
D, B, delta = p-b/2, p+l-b, l-p
G = F-2*X*F1
sigma = X*K1+2*X**2*K2-p**2-2*p*l+2*(2*p+l)*b
target = -j*j+2*B*a*j+sigma*a*a+2*xi*(j-delta*z-D*a)+F*q*z*z+2*G*q*a*z
assert expand(shell-target)==0
assert expand(diff(shell,j)/2 - (-j+B*a+xi))==0
assert expand(diff(shell,xi)/2 - (j-delta*z-D*a))==0
assert expand(avg.subs({z:1,j:1,a:0,xi:0})-shell.subs({z:1,j:1,a:0,xi:0})) != 0
print('PASS second variation, boundary term, shift and half momentum')

w, m, c, h, x, q0, dh = symbols('w m C h x q0 dh')
J = (B-D)*delta+G*q
C = sigma+2*B*D-D**2
assert expand(C-X*K1-2*X**2*K2-(2*p+l)*b-R(3,4)*b**2)==0
velocity = delta*z+D*a
shift = w*m+velocity-B*a
sub = {xi:shift,j:velocity}
assert expand(diff(shell,a).subs(sub)/2 - (C*a-D*w*m+J*z))==0
trace = 2*velocity-shift-(2*p+l)*a
assert expand(trace-(delta*z-w*m-3*b*a/2))==0
u = (D*w*m-J*z)/c
tau = 3*b/(2*c)
ratio = {m:(h+delta/w)*z}
assert simplify(trace.subs(a,u).subs(ratio) - z*(tau*(delta**2+G*q)-w*(1+tau*D)*h))==0
dz = velocity.subs(a,u)
dm = diff(shell,z).subs(sub).subs(a,u)/(2*w)
assert simplify(diff(dz,z)+diff(dm,m)) == 0
# delta/w is constant. h=m/z-delta/w wherever z != 0.
hdot = ((dm*z-m*dz)/z**2).subs(ratio).subs(q,q0*x)
A = D*w*h-delta**2-G*q0*x
assert simplify(hdot-(F*q0*x-3*delta**2-2*delta*w*h-A**2/c)/w)==0
assert simplify(diff(hdot,x)+diff(hdot,h)*dh-
                (F*q0-2*delta*w*dh-2*A*(D*w*dh-G*q0)/c)/w)==0
print('PASS lapse, expansion, symplectic flow, ratio and sensitivity equations')

a1,a2,a3,a4,s11,s12,s22 = symbols('a1 a2 a3 a4 s11 s12 s22')
T = Matrix([[a1,a2],[a3,a4]])
S = Matrix([[s11,s12],[s12,s22]])
O = Matrix([[0,1],[a3,a4]])
assert expand((O*S*O.T).det()-a3**2*S.det())==0
assert (T*Matrix([[0,1],[-1,0]])*T.T)[1,0].expand() == -T.det()
print('PASS two-time symmetrized covariance determinant')

# Independent homogeneous check. A dot on a function of phi carries y.
H, y, s, g, gp, pot, vp, ga = symbols('H y s g gp V Vp gamma')
xx = y*y/2
kin = (1-g)*xx+5*xx**2-pot
braid = ga*y**3
hom = -3*H**2+3*s**2+kin+H*braid
ray = kin+3*(H*H+s*s)
den = 1-g+30*xx+6*H*y*ga+6*ga**2*xx**2
force = 3*H*y*(1-g+10*xx+3*H*y*ga)-gp*xx+vp
ydot = (3*ga*xx*ray-force)/den
hdot = ga*xx*ydot-ray/2


def dot(f):
    return (diff(f,H)*hdot+diff(f,s)*(-3*H*s)+diff(f,y)*ydot
            +diff(f,g)*gp*y+diff(f,pot)*vp*y)


def euler(f):
    return dot(f)+3*H*f


constraint = 3*H**2-3*s**2-(1-g)*xx-15*xx**2-3*H*braid-pot
at_bg = {p:H-s, l:H+2*s, X:xx, K:kin, K1:1-g+10*xx, K2:10, b:braid}
assert expand(LN.subs(at_bg)-constraint)==0
assert expand(C.subs(at_bg)-xx*den)==0
assert cancel(euler(diff(hom, y))+gp*xx+vp)==0
assert cancel(euler(diff(hom, H))-3*hom)==0
assert cancel(euler(diff(hom, s)))==0
assert cancel(euler(LP.subs(at_bg))-2*hom)==0
assert cancel(dot(constraint)+3*H*constraint)==0
assert 3*R(3,1000)==R(9,1000) and 6*R(3,1000)**2==R(54,10**6)
print('PASS background Euler equations, on-shell identities and constraint propagation')

# Tilt the two endpoint surfaces locally. In -+++ convention at fixed new
# coordinates, old t = new t + e T cos(kz). Pull back the t,z metric block.
T0, Td, k, az, shift, pd, ld, yd = symbols('T Td k az shift pd ld yd',nonzero=True)
base = Matrix([[-1-2*e*a*co, az**2*e*shift*si/k],
               [az**2*e*shift*si/k, az**2*(1+2*e*l*T0*co)]])
jac = Matrix([[1+e*Td*co, -e*k*T0*si],[0,1]])
tilt = jac.T*base*jac
alpha_new = simplify(-diff(tilt[0,0],e).subs(e,0)/(2*co))
xi_new = simplify(diff(tilt[0,1],e).subs(e,0)*k/(si*az**2))
# Since the spatial field gradient is first order, it enters X only at O(e²).
X_new = (y+e*(y*Td+yd*T0)*co)**2/(2*(1+e*alpha_new*co)**2)
Tkin = y*a/yd
assert simplify(diff(X_new,e).subs({e:0,T0:Tkin})) == 0
K_new = 2*(j+pd*T0+p*Td)+ld*T0+l*Td-xi_new-(2*p+l)*alpha_new
K_old = 2*j-shift-(2*p+l)*a
assert simplify(K_new-K_old-(2*pd+ld-k**2/az**2)*T0) == 0
tau0, tx = symbols('tau0 tx')
tau_tilt = tau0+tx*x
S = tau_tilt/(w*(1+tau_tilt*D))
assert simplify(diff(S,x)-tx/(w*(1+tau_tilt*D)**2)) == 0
assert simplify((K_new-K_old).subs(T0,Tkin).diff(Td)) == 0
print('PASS kinetic-slice lapse, shift, trace, local time offset and endpoint sensitivity')
