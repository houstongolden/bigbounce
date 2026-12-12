"""Check finite axial windows in canonical momentum from a fixed initial slice."""
from math import exp
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq, root
from proper_replay import background, initial, profiles, gamma, seed

# Reintegrate the background from the mean bounce with a different integrator.
opts = dict(method="DOP853", rtol=2e-13, atol=2e-20)
bg = solve_ivp(background, (0, .021), initial, dense_output=True, **opts)
assert bg.success

def cross(t):
    _, y, H, N, _ = bg.sol(t)
    return H - seed*exp(-3*N) - gamma*y**3/2

star = brentq(cross, 0, .02, xtol=1e-17)
_, y0, _, N0, S0 = bg.sol(star)
s0 = seed*exp(-3*N0)
print("fixed initial slice 0, crossing", star)

def fg(X, mixed):
    if mixed:
        return 1+300*X**2+600000*X**3, 1-900*X**2-3000000*X**3
    return 1+2000000*X**3, 1-10000000*X**3

def mean(params, h, mixed, kinetic, kernel, mu, steps):
    # Unknowns are fractional wave shift and centroid shift divided by h^2.
    Q = -9*s0*s0/fg(y0*y0/2, mixed)[1]*(1+h*h*params[0])
    c = star - mu*h + params[1]*h*h
    assert 0 < c-h < c+h < bg.t[-1] and Q > 0

    def rates(t, state):
        phi, y, H, N, S = bg.sol(t)
        X = y*y/2
        F, G = fg(X, mixed)
        s = seed*exp(-3*N)
        b = gamma*y**3
        D, B = H-s-b/2, 2*H+s-b
        C = X*(1-profiles(phi)[0]+30*X)+3*H*b+.75*b*b
        q = Q*exp(2*(N0-N)+4*(S0-S))
        V = exp(3*(N-N0))
        z, P = state[:2], state[2:4]
        u = P/V
        a = (D*u-((B-D)*3*s+G*q)*z)/C
        dz = 3*s*z+D*a
        xi = u+dz-B*a
        dP = V*(F*q*z+G*q*a-3*s*xi)
        weight = (y/y0)**2 if kinetic else 1
        if kinetic == "stationary":
            weight = 1+10*(t-star)**2
        return np.concatenate((dz,dP)), a*weight

    pre = solve_ivp(lambda t,v: rates(t,v)[0], (0,c-h), [1.,0.,0.,1.], **opts)
    assert pre.success
    def rhs(r,v):
        flow, a = rates(c+h*r,v)
        return np.concatenate((h*flow,kernel(r)*a*[1e7,1e3]))
    out = solve_ivp(rhs, (-1,1), np.r_[pre.y[:,-1],0.,0.], max_step=2/steps, **opts)
    assert out.success
    return out.y[-2:,-1]

kernels = [
    ("flat", lambda r: .5, 0., 1/3),
    ("taper", lambda r: .75*(1-r*r), 0., 1/5),
    ("rising", lambda r: .5*(1+r), 1/3, 2/9),
    ("falling", lambda r: .5*(1-r), -1/3, 2/9),
]
print("model weight kernel h fitted_Q2/Q0 fitted_centroid2 scaled_residual")
for mixed, q2 in [(False,5.519064205), (True,30.000021786)]:
    for kinetic, t2 in [(False,1.299759540), (True,-.055052547)]:
        earlier = {}
        for h in (.0004,.0002,.0001):
            fitted = []
            for name, kernel, mu, variance in kernels:
                def residual(x, steps=2):
                    return mean(x,h,mixed,kinetic,kernel,mu,steps)
                # A single Newton matrix estimate avoids differencing at roundoff.
                base = residual(np.zeros(2))
                mat = np.column_stack([residual(e)-base for e in np.eye(2)])
                ans = root(lambda x: residual(x)/h**2, np.zeros(2),
                           jac=lambda x: mat/h**2, tol=1e-8)
                err = max(abs(residual(ans.x,8)))
                assert err < 2e-12 and max(abs(base)) > 1e-10
                print("mixed" if mixed else "cubic","X" if kinetic else "one",
                      name,h,*ans.x,err,flush=True)
                fitted.append(ans.x/(3*variance))
                if not kinetic:
                    other = mean(ans.x,h,mixed,True,kernel,mu,8)
                    # Derivative in the centroid direction, estimated at fixed Q.
                    mismatch = np.linalg.solve(mat, other)
                    expected = variance*2*background(star,bg.sol(star))[1]/y0
                    control = np.linalg.solve(mat,mean(ans.x,h,mixed,"stationary",kernel,mu,8))
                    print("stationary", name, h, *control)
                    assert abs(control[1]) < 3*h
                    assert abs(mismatch[0]) < 25*h
                    if name in earlier:
                        assert abs(mismatch[0]) < .65*earlier[name]
                    earlier[name] = abs(mismatch[0])
                    print("kinetic-at-lapse", name, h, *mismatch, "expected", expected)
                    assert max(abs(other)) > 1000*err
                    np.testing.assert_allclose(mismatch[1], expected, rtol=5*h)
            # Reflecting the skew kernel cancels terms odd in h.
            for pair in [fitted[0],fitted[1],(fitted[2]+fitted[3])/2]:
                np.testing.assert_allclose(pair,[q2,t2],rtol=500*h*h+2e-6)
print("PASS 48 fixed-slice roots with independent step refinement")
