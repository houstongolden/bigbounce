"""Test the small-ratio Laurent coefficient and a canonical boundary change."""
from finite_gain import (src,entry,exit_,sol,axis,unit,poly,math,np,
                         solve_ivp,frames,reduced,transfer)
if not __debug__:
    raise RuntimeError("Enable assertions")
mu = 1e-4


def factors(phi,wave):
    st = sol(phi)
    n,k2 = wave(phi)
    D,C,speeds,F = src.principal(phi,st,n,poly)
    G = src.material(phi,st[1],poly)[4]
    d = 1.5*st[2]*n[0]**2
    L = D*D+mu**2*G*G
    U = unit/math.exp(3*st[4])
    P = np.array([[C*(sum(speeds)-F),(F-G)*d],[(F-G)*d,F]])
    # Coefficients of r^-2 in input zeta and r^-1 in the output frame.
    inside = -mu**2*G/(L*k2)*np.array([0,0,math.sqrt(C),-d])
    outside = mu**2*G*U/(math.sqrt(k2)*L)*np.linalg.cholesky(P).T@np.array([1.,-d])
    return inside,outside


def paper_frame(phi,wave):
    state = sol(phi)
    n,k2 = wave(phi)
    raw = src.lagrangian_matrix(phi,state,n,k2,poly)
    cross = raw[3:5,:2]
    shear = np.eye(4)
    shear[2:,:2] = (cross+cross.T)*math.exp(3*state[4])/(2*unit)
    return shear


print("deg M20 shift cubic_coefficient r r3_gain r2_shifted_gain metric_gain paper_convention_gain")
for angle in (0,45,90):
    base = src.directions(sol,axis,entry,1.,math.radians(angle))
    def flow(phi,flat):
        def limit(p):
            return base(p)[0],0.
        return (reduced(phi,limit)@flat.reshape(4,4)).ravel()
    ans = solve_ivp(flow,(entry,exit_),np.eye(4).ravel(),rtol=2e-12,atol=2e-16,method='DOP853')
    assert ans.success
    M0 = ans.y[:,-1].reshape(4,4)
    assert abs(M0[0,0])>.1
    shift = -M0[2,0]/M0[0,0]
    shear = np.eye(4)
    shear[2,0] = shift
    coeff = abs(M0[2,0])*np.linalg.norm(factors(entry,base)[0])*np.linalg.norm(factors(exit_,base)[1])
    for r in (.1,.05,.025,.0125):
        g,_,M = transfer(angle,r,structured=True,rtol=2e-11)
        wave = src.directions(sol,axis,entry,r,math.radians(angle))
        start = frames(entry,wave,True)[-1]
        finish = frames(exit_,wave,True)[-1]
        shifted = np.linalg.norm(np.linalg.solve(start.T,(finish@shear@M).T).T,2)
        # Redefine momentum in the norm at BOTH endpoints as in src.evolve.
        paper = np.linalg.solve(paper_frame(exit_,wave),M@paper_frame(entry,wave))
        # A pure coordinate change, carrying the metric with it, must cancel.
        source = start@paper_frame(entry,wave)
        target = finish@paper_frame(exit_,wave)
        carried = np.linalg.norm(np.linalg.solve(source.T,(target@paper).T).T,2)
        assert abs(carried/g[-1]-1)<1e-6
        changed = np.linalg.norm(np.linalg.solve(start.T,(finish@paper).T).T,2)
        print(angle,*("%.10g"%v for v in (M0[2,0],shift,coeff,r,r**3*g[-1],r*r*shifted,g[0],changed)))
        assert abs(r**3*g[-1]/coeff-1)<1e-3
