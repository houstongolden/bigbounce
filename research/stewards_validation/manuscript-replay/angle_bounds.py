"""Symbolic angular identity plus replay against the 219f8ab principal solver."""
from pathlib import Path
import hashlib
import sys
import sympy as sp

if not __debug__:
    raise RuntimeError("Enable assertions")

# Principal axis: check the field terms in the longitudinal shift constraint.
p,l,t,b,u,v,a,xi,r,h = sp.symbols("p l t b u v alpha xi zeta chi")
# After spatial integration, -shift*d_z(field) gives +xi*field.
# Corrections to both velocities are already order two.
e = sp.Symbol("e")
i = p+t+e*(u+v)+e**2*xi*(r+h)
j = p-t+e*(u-v)+e**2*xi*(r-h)
k = l-e*xi
n = 1+e*a
L = (1+2*e*r)*(-(i*j+j*k+k*i)/n+b*(i+j+k)/(3*n**3))
constraint = sp.diff(L,xi,e,e).subs(e,0)/2
assert sp.expand(constraint-2*(u-(l-p)*r+t*h-(p-b/2)*a))==0

# For oblique modes use the pinned directional matrices. Physical z=sin²(theta).
z,H,s,G,F,Gd,Hd,sd,bd,lam = sp.symbols("z H s G F Gdot Hdot sdot bdot lambda")
c = sp.Symbol("c",positive=True)  # sqrt(C)
ell = H+(2-3*z)*s
delta = 3*s*z/2
D = H-s+delta-b/2
Dd = Hd-(1-3*z/2)*sd+9*s*s*z*(1-z)-bd/2
# Principal axis with transverse log factors zeta +/- chi. Compute 3-curvature
# for unit longitudinal scale, integrating over a real unit-wavenumber mode.
w = sp.Symbol("w",real=True)
m1,m2 = [sp.exp(e*(r+sign*h)*sp.cos(w)) for sign in (1,-1)]
R3 = -2*(m1.diff(w,2)/m1+m2.diff(w,2)/m2+m1.diff(w)*m2.diff(w)/(m1*m2))
integrand = m1*m2*(F+e*a*G*sp.cos(w))*R3/2
quadratic = sp.expand(integrand.diff(e,2).subs(e,0)/2)
assert sp.expand(sp.integrate(quadratic,(w,0,2*sp.pi))/sp.pi-F*(r*r-h*h)-2*G*a*r)==0
# Eliminate alpha and differentiate the volume-weighted gradient term.
assert sp.expand(2*p-l+2*(l-p)-l)==0
A = (ell*G+Gd)*D-G*Dd-F*D**2
K = sp.Matrix([[c*c+delta**2,-delta],[-delta,1]])
P = sp.Matrix([[A,-G*delta],[-G*delta,F]])
T = sp.Matrix([[1/c,0],[delta/c,1]])
M = (T.T*P*T).applyfunc(sp.expand)
assert (T.T*K*T).applyfunc(sp.expand)==sp.eye(2)
assert (M-(1-z)*M.subs(z,0)-z*M.subs(z,1)).applyfunc(sp.expand)==sp.zeros(2)
assert sp.expand((P-lam*K).det()).coeff(z,2)==sp.expand(-9*s*s*(F-G)**2/4)
# Negative control: freezing the physical angle incorrectly destroys affinity.
assert sp.expand((A+9*G*s*s*z*(1-z)+(F-2*G)*delta**2)).coeff(z,2)==-9*G*s*s
print("Shift, spatial curvature, kinetic normalization, affine identity, determinant and negative control passed")
if len(sys.argv)==1:
    sys.exit(0)

import math
import numpy as np
from scipy.optimize import brentq
source = Path(sys.argv[1]).resolve()
for name,digest in {
    "axial_dhost":"1ccd885e6f12fb6a1bd2c2868a3142ed2a01668903d6ee144443fdef6ba967bd",
    "oblique_dhost":"d2979f4e94225ee754268420fced61824ce8a6ec8d81ca6feb5d29fb93e0482a",
    "regular_axial":"3ad101400fe12e91538c76a1d430c73260d44b2395bf85d0dab4dc70da8f7b82"
}.items():
    assert hashlib.sha256((source/(name+".py")).read_bytes()).hexdigest()==digest
sys.path.insert(0,str(source))
from axial_dhost import integrate,matter,density,COEFFICIENTS
from oblique_dhost import principal


def endpoint(phi,state,poly,z):
    direction = np.array([math.sqrt(z),0.,math.sqrt(1-z)])
    d,C,speeds,f = principal(phi,state,direction,poly)
    assert C>0
    return speeds,d,C,f


curves = []
def check(phi,state,label,report=False):
    poly = COEFFICIENTS[label]
    axial,da,C,f = endpoint(phi,state,poly,0.)
    perp,dp,_,_ = endpoint(phi,state,poly,1.)
    # Trace determines top left. Off-diagonal is delta*(F-G)/sqrt(C).
    X = state[1]**2/2
    mix = 1.5*state[2]*(4*poly[0]*X**2+6*poly[1]*X**3)/math.sqrt(C)
    error = 0.
    for z in np.linspace(0,1,41):
        observed = endpoint(phi,state,poly,z)[0]
        top = (1-z)*sum(axial)+z*sum(perp)-f
        predicted = np.linalg.eigvalsh([[top,z*mix],[z*mix,f]])
        error = max(error,max(abs(predicted-observed)))
        assert min(axial[0],perp[0])-1e-9 <= observed[0]
        assert max(axial[1],perp[1])+1e-9 >= observed[1]
    if report:
        print(label,"axial min %.9g perpendicular min %.9g D_perp %.9g"%(axial[0],perp[0],dp))
        if axial[0]*perp[0]<0:
            def determinant(z):
                return f*((1-z)*sum(axial)+z*sum(perp)-f)-(z*mix)**2
            root = brentq(determinant,0,1)
            angle = math.degrees(math.asin(math.sqrt(root)))
            assert abs(endpoint(phi,state,poly,root)[0][0])<1e-10
            print("physical angle at zero %.6f degrees D %.8g"%(angle,da+(dp-da)*root))
        if phi==0:
            assert min(axial[0],perp[0])<0
            curves.append((label,state[1],axial,perp,f,mix,angle,da,dp))
    return error


entry = brentq(lambda phi:matter(phi)[0]-1,-.12,0.)
end = brentq(lambda phi:matter(phi)[0]-1,0.,.16)
def fraction(s0):
    h,y,shear,*_ = integrate(s0,rtol=5e-13)(entry)
    return 3*shear**2/density(entry,h,y)
sb = brentq(lambda s0:fraction(s0)-.01,0.,1e-5,xtol=5e-17)
sol = integrate(sb,rtol=5e-13)
errors = []
for label in ("mixed","x3"):
    for phi in np.linspace(entry,end,101):
        errors.append(check(phi,sol(phi),label))
    print("1% incoming shear, phi=-0.01518609")
    errors.append(check(-.01518609,sol(-.01518609),label,True))
    for sign in (1,-1):
        print("Equal-shear larger root, velocity",sign)
        state = (0.,sign*math.sqrt(2*1997/300000),math.sqrt(2017/6e9))
        errors.append(check(0.,state,label,True))
assert max(errors)<1e-9
print(len(errors)*41,"angular comparisons, peak absolute error %.4g"%max(errors))

if len(sys.argv)>2:
    import matplotlib.pyplot as plt
    fig,axes = plt.subplots(1,2,figsize=(10,4.5),layout="constrained")
    angles = np.linspace(0,90,501)
    z = np.sin(np.deg2rad(angles))**2
    for label,y,axial,perp,f,mix,angle,da,dp in curves:
        ax = axes[int(label=="x3")]
        top = (1-z)*sum(axial)+z*sum(perp)-f
        low = (top+f-np.hypot(top-f,2*z*mix))/2
        color = "#006960" if y>0 else "#953617"
        ax.plot(angles,low,color=color,lw=2.1,ls="-" if y>0 else "--",label="Positive velocity" if y>0 else "Negative velocity")
        ax.set_title("Mixed correction" if label=="mixed" else "Cubic correction",loc="left",fontweight="bold")
    for ax in axes:
        ax.axhline(0,lw=.9,color="#586874",zorder=0)
        ax.axhspan(ax.get_ylim()[0],0,color="#f9ebe3",zorder=-1)
        ax.set_xlim(0,90)
        ax.set_xticks(range(0,91,15))
        ax.spines[["top","right"]].set_visible(False)
        ax.set_xlabel("Physical angle from symmetry axis (degrees)")
        ax.legend(frameon=False,loc="lower right",fontsize=9)
    axes[0].set_ylabel("Lower squared speed")
    fig.suptitle("Larger root at the bounce  ·  negative values signal instability",fontsize=14)
    fig.savefig(sys.argv[2],dpi=150)
