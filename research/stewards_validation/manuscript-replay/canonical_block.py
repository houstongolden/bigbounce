"""Constraint and momentum block for each mode, in physical shift-divergence units."""
import hashlib
from pathlib import Path
import sys
import sympy as sp

if not __debug__:
    raise RuntimeError('Run with assertions')

# In an orthonormal frame n,e,f, keep every component of the expansion tensor.
l,p,t,r,m,j,b,U = sp.symbols('ell p t r m j b U')
H = sp.Matrix([[l,m,j],[m,p+t,r],[j,r,p-t]])
theta = H.trace()
q = sp.Matrix(sp.symbols('u v w alpha xi sigma rho'))
u,v,w,a,xi,sigma,rho = q
# q_position=0 suffices to extract this whole block, since every omitted term
# contains at least one position, including time derivatives of the frame.
E = sp.Matrix([[-xi,-sigma/2,-rho/2],[-sigma/2,u+v,w],[-rho/2,w,u-v]])
eps = sp.Symbol('epsilon')
N = 1+eps*a
A = H+eps*E
L = ((A*A).trace()-A.trace()**2)/(2*N)+b*A.trace()/(3*N**3)+eps**2*U*a**2
quadratic = L.diff(eps,2).subs(eps,0)/2
M = sp.hessian(quadratic,q)/2
D = p-b/2
B = p+l-b
C = U+theta*b+3*b*b/4
# q = T z. Remove each lapse coupling by a shear (no division by D).
T = sp.eye(7)
for i,coefficient in enumerate([D,t,r,1,D-B,-2*m,-2*j]):
    T[i,3] = coefficient
J = sp.diag(-1,1,1,C,0,sp.Rational(1,4),sp.Rational(1,4))
J[0,4] = J[4,0] = 1
assert (T.T*M*T-J).applyfunc(sp.expand)==sp.zeros(7)
assert T.det()==1
assert sp.expand(J.det()+C/16)==0
assert sp.expand(M[3:,3:].det()+D**2/16)==0
assert sp.expand(M.subs(p,b/2).det(method='berkowitz')+C.subs(p,b/2)/16)==0
inverse = T*J.inv()*T.T
assert (M*inverse-sp.eye(7)).applyfunc(sp.cancel)==sp.zeros(7)
print("Unrestricted symmetric expansion tensor: unit determinant transformation passed")
print("Auxiliary determinant -D^2/16, joint determinant -C/16 also at D=0")
print("Explicit inverse verified with no division by D")
if len(sys.argv)==1:
    sys.exit(0)

import numpy as np
from scipy.optimize import brentq
from math import radians,exp
root = Path(sys.argv[1]).resolve()
for name,digest in {
    "axial_dhost":"1ccd885e6f12fb6a1bd2c2868a3142ed2a01668903d6ee144443fdef6ba967bd",
    "oblique_dhost":"d2979f4e94225ee754268420fced61824ce8a6ec8d81ca6feb5d29fb93e0482a",
    "regular_axial":"3ad101400fe12e91538c76a1d430c73260d44b2395bf85d0dab4dc70da8f7b82"
}.items():
    assert hashlib.sha256((root/(name+".py")).read_bytes()).hexdigest()==digest
sys.path.insert(0,str(root))
import oblique_dhost as solver
from regular_axial import background
def numeric(expr):
    return sp.lambdify([l,p,t,r,m,j,b,U],expr,"numpy")
assemble = numeric(M)
invert = numeric(inverse)
entry = brentq(lambda phi:solver.matter(phi)[0]-1,-.12,0.)
end = brentq(lambda phi:solver.matter(phi)[0]-1,0.,.16)
sol,axis = background(1.7725099365127051e-6,5e-13)
unit = abs(sol(entry)[0])*exp(3*sol(entry)[4])
errors = []
for angle in (0,7,25,45,62,83,90):
    for ratio in (.05,.5,5,50):
        wave = solver.directions(sol,axis,entry,ratio,radians(angle))
        poly = solver.COEFFICIENTS['x3']
        def shift(phi):
            return solver.principal(phi,sol(phi),wave(phi)[0],poly)[0]
        pole = brentq(shift,entry,end,xtol=1e-16)
        assert abs(shift(pole))<1e-17
        for phi in [entry,pole-1e-8,pole,pole+1e-8,end]:
            n,k2 = wave(phi)
            state = sol(phi)
            h,y,s = state[:3]
            basis,tensor,_,_ = solver.frame(h,s,n)
            loc = basis@tensor@basis.T
            params = [loc[0,0],(loc[1,1]+loc[2,2])/2,(loc[1,1]-loc[2,2])/2,
                      loc[1,2],loc[0,1],loc[0,2],.003*y**3,solver.material(phi,y,poly)[2]]
            raw = solver.lagrangian_matrix(phi,state,n,k2,poly)
            block = raw[3:,3:]
            analytic = assemble(*params)
            # Scale residuals by a diagonal choice of units for lapse and rates.
            R = np.diag([1.,1.,1.,1/np.sqrt(abs(params[-1])),1.,1.,1.])
            err = np.max(abs(R@(block-analytic)@R))
            volume = exp(3*state[4])
            src = np.hstack((-raw[3:,:3],np.eye(7,3)*unit/volume))
            rec = invert(*params)@src
            full = np.vstack((np.eye(3,6),rec))
            gen = np.vstack((rec[:3],raw[:3]@full*volume/unit))/y
            ref,aux = solver.system(phi,sol,wave,poly,unit)
            def relative(a,b):
                return np.linalg.norm(a-b,np.inf)/max(np.linalg.norm(b,np.inf),1e-30)
            defect = relative(solver.J6@gen,(solver.J6@gen).T)
            errors.append([err,relative(gen,ref),relative(rec[3:],aux),defect])
    print("entry angle",angle,"D zero %.11g"%pole)
maximum = np.max(errors,axis=0)
print(len(errors),"cases, max errors: block, generator, auxiliaries, Hamiltonian symmetry")
print(" ".join("%.4g"%z for z in maximum))
assert np.all(maximum<1e-8)

def G_at(phi):
    y = sol(phi)[1]
    return 1-1e7*(y*y/2)**3


incoming = brentq(G_at,entry,0.)
outgoing = brentq(G_at,0.,end)
print("Numerical G zeros %.12g %.12g"%(incoming,outgoing))
def d_axis(phi,z):
    H,y,s = sol(phi)[:3]
    return H-s+1.5*z*s-.0015*y**3
first,last = [brentq(d_axis,0.,end,args=(z,)) for z in (1,0)]
assert entry<incoming<0<first<last<outgoing<end
print("Numerical D band %.12g %.12g"%(first,last))
