"""Positive profile at phi=H=0. Exact root brackets and independent RHS checks."""
import math
from pathlib import Path
import sys
import sympy as sp

if not __debug__:
    raise RuntimeError("Enable assertions")
Q = sp.Rational
x, p = sp.symbols("X phi", real=True)
g = Q(11,5)/(sp.exp(-sp.sqrt(200)*p)+sp.exp(sp.sqrt(200)*p/2))
w = Q(2,10**8)/(sp.exp(-sp.sqrt(20)*p)+sp.exp(100*sp.sqrt(20)*p))
gamma = Q(3,1000)
k = 1-g+30*x
b = -w.diff(p)-g.diff(p)*x
n = 2*k*(w-5*x*x)+2*gamma*x*b


def origin(z):
    return sp.expand(z.subs(p,0))


S = origin(w-(1-g)*x-15*x*x)
D = origin(2*k+12*gamma**2*x*x)
P = origin(n)
assert origin(b) == 99*sp.sqrt(5)/10**8-11*sp.sqrt(2)*x/4
assert S == Q(1,10**8)+x/10-15*x*x
assert D == 60*x-Q(1,5)+12*gamma**2*x*x


def bracket(expr, left, right, sign):
    lo, hi = Q(left), Q(right)
    assert lo < hi
    # Endpoints are rational. Bound the two radical terms by integer arithmetic.
    for point, expected in [(lo,sign),(hi,-sign)]:
        z = sp.expand(expr.subs(x,point)*expected)
        lower = z
        for m in (2,5):
            coeff = z.coeff(sp.sqrt(m))
            scale = 10**30
            floor = math.isqrt(m*scale**2)
            lower += coeff*(Q(floor+(1 if coeff<0 else 0),scale)-sp.sqrt(m))
        lower = sp.expand(lower)
        assert lower.is_Rational and lower > 0
    print(left, right, "left sign", sign)
    return lo, hi


print("N roots")
neg = bracket(P,"-0.0000452520","-0.0000452519",1)
a = bracket(P,"0.00004525299484563","0.00004525299484564",-1)
c = bracket(P,"0.00325555050906036","0.00325555050906037",1)
assert sp.degree(P,x) == 3
print("D positive root")
d = bracket(D,"0.00333333331333333","0.00333333331333334",-1)
print("S positive root")
end = bracket(S,"0.00666676666516671","0.00666676666516672",1)
assert neg[1]<0<a[0]<a[1]<c[0]<c[1]<d[0]<d[1]<Q(1,300)<end[0]
for poly in (S,D):
    assert sp.degree(poly,x)==2 and poly.coeff(x,2)*poly.subs(x,0)<0
# At N=0 the constraint differentiates along the solution, H'=0 and K*y'=-B.
# K*(dN/dt)/y = K*N_phi - B*N_X. Test that no root of N kills this.
tangent = origin(k*n.diff(p)-b*n.diff(x))
assert sp.gcd(P,tangent,x,extension=[sp.sqrt(2),sp.sqrt(5)]) == 1
print("No shared root of N and the scaled tangency derivative")
lo = Q(1,100000)
hi = Q(1,150)-lo
assert S.subs(x,lo)==S.subs(x,hi)>0
print("Equal shear invariant",S.subs(x,lo))
code = Path(sys.argv[1]).resolve()/'frozen/e97a5ee4ccb70d3f9ec96777b2852219bd77484f/papers/cubic-boundary-response/code'
if not (code/'axial_dhost.py').is_file():
    raise FileNotFoundError(code)
sys.path.insert(0,str(code))
from axial_dhost import rhs
for point,sign in [(0,-1),(lo,-1),(Q(1,1000),1),(Q(33,10000),-1),
                   (Q(1,300),1),(hi,1)]:
    shear = math.sqrt(float(S.subs(x,point))/3)
    exact = (-P/D).subs(x,point)
    assert sign*exact>0
    for direction in (-1,1):
        dh = rhs(0,0,direction*math.sqrt(2*float(point)),shear)[0]
        assert sign*dh > 0
        if point == Q(1,300):
            # Fold stress test. K vanishes, so roundoff in K competes with 6 gamma² X².
            print("Fold RHS relative error",format(abs(dh/float(exact)-1),".4g"))
            assert abs(dh/float(exact)-1)<1e-6
        else:
            assert math.isclose(dh,float(exact),rel_tol=1e-10,abs_tol=1e-18)
    print("X",point,"dH/dt",format(float(exact),".10g"))

# Integrate in both time directions. Use the frozen differential equations
# directly so the integrator's larger-root initialization cannot select the state.
from scipy.integrate import solve_ivp
from axial_dhost import density
for point,sign in [(lo,-1),(hi,1)]:
    shear = math.sqrt(float(S.subs(x,point))/3)
    for velocity in (-1,1):
        for direction in (-1,1):
            initial = [0.,0.,velocity*math.sqrt(2*float(point)),shear]
            def flow(t,z):
                phi,h,y,s = z
                return (y,*rhs(phi,h,y,s))
            sol = solve_ivp(flow,(0.,direction*.01),initial,method="DOP853",
                            atol=1e-19,rtol=1e-12,max_step=.001)
            assert sol.success and sol.t[-1] == direction*.01
            assert all(sign*direction*h > 0 for h in sol.y[1,1:])
            residual = max(abs(3*h*h-density(phi,h,y)-3*s*s) for phi,h,y,s in sol.y.T)
            assert residual < 1e-16
            print("X",point,"velocity",velocity,"t",sol.t[-1],
                  "H",format(sol.y[1,-1],".7g"),"constraint < 1e-16")

if len(sys.argv)>2:
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1,2,figsize=(9,4.1),layout='constrained')
    for ax,point,title,color,scale,label in zip(
            axes,[lo,hi],["Smaller root · turnaround","Larger root · bounce"],
            ["#9B4127","#006B68"],[1e11,1e6],["10⁻¹¹","10⁻⁶"]):
        shear = math.sqrt(float(S.subs(x,point))/3)
        initial = [0.,0.,math.sqrt(2*float(point)),shear]
        for direction in (-1,1):
            sol = solve_ivp(flow,(0.,direction*.01),initial,method="DOP853",
                            atol=1e-19,rtol=1e-12,max_step=.0001)
            assert sol.success
            ax.plot(sol.t,scale*sol.y[1],lw=2.7,color=color)
        ax.set_title(title,loc='left',color=color,fontweight='bold',pad=14)
        ax.axhline(0,lw=.8,color='#73848A',zorder=0)
        ax.scatter(0,0,color=color,s=45,zorder=3)
        ax.spines[['top','right']].set_visible(False)
        ax.set_xticks([-.01,0,.01])
        ax.set_xlabel("Proper time from event")
        ax.set_ylabel("Mean expansion H  ("+label+")")
        ax.text(.04,.04,"X(0) = "+str(point),transform=ax.transAxes,color=color)
        ax.margins(y=.2)
    fig.suptitle("Same shear, opposite crossings",fontsize=17,fontweight='bold',color='#172F40')
    fig.savefig(sys.argv[2],dpi=160)
