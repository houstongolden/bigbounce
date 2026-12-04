"""Width 0.2, two unit entry states, independent regular ODEs on the same background."""
import csv
from math import cosh, exp, expm1, log, sinh, tanh
import numpy as np
from scipy.integrate import quad, solve_ivp
from verify import C, PD, Y, HERE, history, json

width = .2
density = next(r["rho_c_unreduced_planck4"] for r in
               json.loads((HERE.parent/"smooth-history/results.json").read_text())["cases"]
               if r["width_y"] == width)
k2 = 3*PD**2/(8*np.pi*density)
u = k2*C

def h(y):
    return C+(history.WE-history.W)*(1-history.step((y+width)/(2*width)))

def p(y):
    return 2/(3*h(y))

def background(y):
    return quad(lambda v:p(v)*tanh(v),0,y,epsabs=1e-14,points=[s for s in [-width,width] if min(y,0)<s<max(y,0)])[0]

def coeff(y):
    la = background(y)
    a = exp(la)
    ch = cosh(y)
    t = tanh(y)
    H = PD*a*t/ch
    field2 = 3*PD**2*a*a*h(y)/ch**2
    g = C*ch/(a*h(y))
    b = C*ch/(a**3*h(y)**2)
    # log(cosh y) = log1p(2 sinh(y/2)^2) avoids cancellation.
    lac = la+np.log1p(2*sinh(y/2)**2)
    diff = expm1(lac)/sinh(y)**2 if y else (1+p(0))/2
    metric = g*np.array([[-H,(1-2/ch**2)*field2/2],[1-2*k2/field2,-H]])
    curvature = np.array([[-u*b*t,b*t*t],[-u*(exp(lac)-diff)-u*u*b,u*b*t]])
    # Columns map (Psi,s) to (R,T) without forming the flux pole.
    conversion = np.array([[1,H],[-u*expm1(lac)/t if y else 0.,u*PD*a/ch]])
    return metric,curvature,conversion

def run(which):
    entry = np.array([[1.,0.],[u/tanh(-Y),1.]])
    state = np.linalg.solve(coeff(-Y)[2],entry) if which==0 else entry
    result = []
    for lo,hi in [(-Y,-width),(-width,0.),(0.,width),(width,Y)]:
        pts = np.linspace(lo,hi,81)
        sol = solve_ivp(lambda y,v:(coeff(y)[which]@v.reshape(2,2)).ravel(),
                        (lo,hi),state.ravel(),method="DOP853",t_eval=pts,rtol=2e-12,atol=2e-14)
        assert sol.success
        for y,v in zip(pts if not result else pts[1:],sol.y.T if not result else sol.y.T[1:]):
            physical = v.reshape(2,2)
            result.append((y,coeff(y)[2]@physical if which==0 else physical))
        state = sol.y[:,-1].reshape(2,2)
    return result

metric, curvature = run(0),run(1)
y = np.array([v[0] for v in metric])
m,q = [np.array([v[1] for v in series]) for series in [metric,curvature]]
assert np.max(abs(m-q))<1e-9
with (HERE/"scalar-paths.csv").open("w") as f:
    writer = csv.writer(f)
    writer.writerow(["y"]+[f"{method}_{var}_entry_{state}" for method in ["metric","curvature"]
                            for var in ["R","T"] for state in ["displacement","flux"]])
    writer.writerows([[v,*a.ravel(),*b.ravel()] for v,a,b in zip(y,m,q)])
print("max difference",np.max(abs(m-q)),"central states",m[len(y)//2])
