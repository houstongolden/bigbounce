"""Exact pointwise action test using direct coordinate curvature, signature +---."""
import sympy as s
from random import Random
from itertools import product
t,x,y,z=s.symbols('t x y z')
coords=(t,x,y,z)
zero={t:0,z:0}
def val(q):return q.xreplace(zero)
def curvature(metric,axes):
    d=len(axes)
    I=range(d)
    gi=metric.xreplace(zero).inv()
    g1=[metric.diff(w).xreplace(zero) for w in axes]
    g2=[[metric.diff(w).diff(v).xreplace(zero) for v in axes] for w in axes]
    inv1=[-gi*m*gi for m in g1]
    def low(a,i,j,p):
        return (p[i][a,j]+p[j][a,i]-p[a][i,j])/2
    G={(a,i,j):sum(gi[a,l]*low(l,i,j,g1) for l in I) for a,i,j in product(I,repeat=3)}
    def dg(m,a,i,j):
        return sum(gi[a,l]*low(l,i,j,g2[m])+inv1[m][a,l]*low(l,i,j,g1) for l in I)
    R=sum(gi[i,j]*(dg(a,a,i,j)-dg(j,a,i,a)+sum(G[a,a,l]*G[l,i,j]-G[a,j,l]*G[l,i,a] for l in I))
          for i,j,a in product(I,repeat=3))
    return R,gi,G
def trial(seed,a2=0,a3=2000000):
    rng=Random(seed)
    def poly(c):
        return c+sum(s.Rational(rng.choice([-3,-2,-1,1,2,3]),7)*v for v in [t,z,t*t,t*z,z*z])
    N,shift=poly(s.Rational(6,5)),poly(s.Rational(-1,3))
    a,b,c=map(poly,[1,2,3])
    phi=t*(1+s.Rational(seed+1,17)*t)
    h=s.diag(a*a,b*b,c*c)
    g=s.diag(N*N,-a*a,-b*b,-c*c)
    g[0,0]-=c*c*shift**2
    g[0,3]=g[3,0]=-c*c*shift
    R4,inv,conn=curvature(g,coords)
    R3,_,_=curvature(h,coords[1:])
    grad=s.Matrix([val(phi.diff(w)) for w in coords])
    H=s.Matrix(4,4,lambda i,j:val(phi.diff(coords[i],coords[j]))-sum(conn[l,i,j]*grad[l] for l in range(4)))
    X=(grad.T*inv*grad)[0]/2
    box=(inv*H).trace()
    L12=(inv*H*inv*H).trace()-box**2
    L43=(grad.T*inv*H*(inv*H*inv-box*inv)*grad)[0]
    gamma=s.Rational(3,1000)
    def f(X):return a2*X**2+a3*X**3
    J=-f(X)/(2*X)
    A=(f(X)-2*X*(2*a2*X+3*a3*X**2))/(2*X**2)
    cov=-(1+f(X))*R4/2+gamma*X*box+(J*L12+A*L43)/2
    # Unchanged K(phi,X) drops out on both sides.
    def normal(w):return (w.diff(t)-shift*w.diff(z))/N
    rates=[normal(a)/a,normal(b)/b,normal(c)/c-shift.diff(z)/N]
    tr=sum(rates)
    B=normal(phi)
    adm=(1+f(X))*R3/2+(sum(val(w)**2 for w in rates)-val(tr)**2)/2+gamma*val(B)**3*val(tr)/3
    # Full divergence, with n^z = -shift/N and acceleration^z=N_z/(N*c²)
    vol=N*a*b*c
    F=1+f(B*B/2)
    coeff=F*tr+gamma*B**3/6
    jt=coeff/N
    jz=-shift*jt-F*N.diff(z)/(N*c*c)
    div=val((vol*jt).diff(t)+(vol*jz).diff(z))/val(vol)
    assert cov-adm-div==0,(seed,cov-adm-div)
    assert div!=0 and L43!=0 and R3!=0
    assert cov-(J*L12+A*L43)/2-adm-div != 0
    return div
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Assertions required')
    for seed in range(12):
        print(seed,'residual 0, omitted boundary',trial(seed),flush=True)
