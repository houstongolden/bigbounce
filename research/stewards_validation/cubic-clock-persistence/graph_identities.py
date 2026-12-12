"""Exact residuals in sigma for the two time graphs and the spatial line element."""
import sympy as s

if not __debug__:
    raise RuntimeError('Assertions required')
q,B,a,b,ad,r,Y,h,j,hx,L,Ld,eta,etad,T,D,Tx,z = s.symbols(
    'q B a b ad r Y h j hx L Ld eta etad T D Tx z')


def check(expr):
    for i in range(3):
        assert s.expand(expr.diff(z,i).subs(z,0))==0, (i,expr)


# z = sigma. Unshifted lapse in the unit-gradient equation.
N = 1+z*a+z*z*b
hd = -a
jd = B*hx-b-q*hx**2/2
check((1-z*hd-z*z*jd+z*z*B*hx)**2-N**2*(1+q*z*z*hx**2))
de = z*h+z*z*(j+h*hd)
check(de-z*(h+de*hd)-z*z*j)

# Kinetic graph compares the positive square roots y/N and y(background).
t = a/r
d = (b+ad*t-Y*t**2/2)/r
dk = z*t+z*z*d
check(1+r*dk+Y*dk**2/2-(1+z*(a+ad*dk)+z*z*b))

# Squared induced length, normalized by the background axial scale.
dt = z*T+z*z*D
l = L*dt+Ld*dt**2/2+z*(eta+dt*etad)
J2 = eta+L*T
J4 = etad*T+L*D+Ld*T**2/2+J2**2/2+B*Tx-q*Tx**2/2
check((1+z*J2+z*z*J4)**2-(1+2*l+2*l**2)*(1+z*z*B*Tx)**2+q*N**2*z*z*Tx**2)
print('PASS elapsed eikonal and inverse, kinetic inverse, induced axial length')

# Independent trajectory: y(t)=phi'(t), and the paper rhs returns dy/dt.
time,y0,v0,w0 = s.symbols('time y0 v0 w0',positive=True)
phi = y0*time+v0*time**2/2+w0*time**3/6
speed = phi.diff(time)
rate = speed.diff(time)
ratio = (rate/speed).subs(time,0)
Yfield = (rate.diff(time)/speed).subs(time,0)
assert s.simplify(Yfield-w0/y0)==0
u = a/ratio
v = (b+u*ad-Yfield*u**2/2)/ratio
shift = z*u+z*z*v
kinetic_residual = (speed.subs(time,shift)**2-
                    y0**2*(1+z*(a+ad*shift)+z*z*b)**2)
check(kinetic_residual)
assert s.simplify(kinetic_residual.subs(a,0).diff(z,2).subs(z,0))==0
assert s.simplify((speed.subs(time,-z*u)**2-y0**2*N**2).diff(z).subs(z,0))==-4*a*y0**2
print('PASS nonconstant field speed: positive kinetic sign, Y = d(ydot)/dphi')
