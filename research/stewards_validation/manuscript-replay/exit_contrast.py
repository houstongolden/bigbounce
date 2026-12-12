"""Difference Q_E - Q_K through sigma squared at the manuscript exit."""
import numpy as np
from numpy.linalg import norm
from scipy.integrate import solve_ivp
from seventh import evolve, measure, stage, count


def check(shoot, rhs, read, cut, end):
    print('grid', count)
    results = []
    physical = []
    for method in ('DOP853', 'Radau'):
        def solve(fun, x):
            ans = solve_ivp(fun, (cut, end), x, method=method,
                            rtol=2e-12, atol=2e-21)
            assert ans.success
            return ans.y[:, -1]

        _, ref, k = shoot(method, 0., 'kinetic')
        _, same, e = shoot(method, 0., 'expansion')
        np.testing.assert_array_equal(ref, same)
        np.testing.assert_array_equal(k[:17], e[:17])
        # Zero differences at orders five (other tensor modes) and six.
        x = np.r_[k[:14], e[14:18]-k[14:18], 0., 0., e[18:]-k[18:], np.zeros(8)]
        pars = stage(cut, x)[1]
        x[28] -= measure(cut, x)[2]/9
        x[29] -= measure(cut, x)[3]*np.sqrt(pars[4]*pars[6])/(3*pars[7])
        np.testing.assert_allclose(measure(cut, x), 0., atol=1e-14)
        out = solve(evolve, x)
        for t, state in [(cut, x), (end, out)]:
            evolve(t, state, audit=True)
        diff = measure(end, out)
        carried, kinetic, expansion = [read(end, solve(rhs, a)) for a in (ref, k, e)]
        np.testing.assert_allclose(kinetic[:2], expansion[:2], atol=1e-14, rtol=0)
        np.testing.assert_allclose(diff[:2], (expansion-kinetic)[2:], atol=1e-14, rtol=0)
        c, u = carried[:2], carried[2:]
        d = kinetic[:2]-c
        v, w = kinetic[2:]-u, expansion[2:]-u
        q = norm(d)/norm(c)
        def radial(a, b):
            return a@b/(a@a)
        def transverse(a, b):
            return (b@b/(a@a)-radial(a,b)**2)/2
        slopes = q*(np.array([radial(d,v), radial(d,w)])-radial(c,u))
        np.testing.assert_allclose(slopes, [-.028138,.115320], atol=5e-7, rtol=0)
        first = slopes[1]-slopes[0]
        terms = np.array([q*radial(d,diff[2:]),
                          q*(transverse(d,w)-transverse(d,v)),
                          -first*radial(c,u)])
        # Direct ratio with arbitrary common seventh-order contributions.
        for common in (np.zeros(4), 1e-5*np.array([2.,-3.,5.,1.])):
            def contrast(s):
                a = c+s*u+s*s*common[:2]
                b = d+s*s*common[2:]
                return (norm(b+s*w+s*s*diff[2:])-norm(b+s*v))/norm(a)
            def even(h):
                return (contrast(h)+contrast(-h))/(2*h*h)
            np.testing.assert_allclose((4*even(.0005)-even(.001))/3,
                                       terms.sum(), atol=2e-8, rtol=0)
        # Shift the mode-four P4 response up two orders. Re-match the
        # seventh-order tensor pair and test the predicted null directly.
        shift = -terms.sum()/first
        tuned = x.copy()
        tuned[27] += shift*x[17]
        tuned[28] -= measure(cut, tuned)[2]/9
        tuned[29] -= measure(cut, tuned)[3]*np.sqrt(pars[4]*pars[6])/(3*pars[7])
        np.testing.assert_allclose(measure(cut, tuned), 0., atol=1e-14)
        changed = measure(end, solve(evolve, tuned))
        np.testing.assert_allclose(changed-diff, np.r_[0.,0.,shift*diff[:2]],
                                   atol=2e-15, rtol=0)
        residual = q*radial(d,changed[2:])+sum(terms[1:])
        assert abs(residual) < 1e-10
        print(method, 'P6 null shift %.11g, residual %.3g'%(shift*x[17], residual))
        row = np.r_[x[17], diff, slopes, first, terms, terms.sum(), shift*x[17]]
        results.append(row)
        from sixth_modes import transfer
        matrix = transfer([end],cut,x,method)[0]
        for rule in ('kinetic','expansion'):
            candidate = x.copy()
            def mismatch(h):
                candidate[24:28] = h
                return evolve(cut,candidate,matching=rule)
            base = mismatch(np.zeros(4))
            jac = np.column_stack([mismatch(e)-base for e in np.eye(4)])
            h = np.linalg.solve(jac,-base)
            # At this cut the area mismatch vanishes. Independent momentum-only solve.
            unit = pars[7]
            gain = pars[0]*unit/pars[2]
            slope = -2*gain if rule == 'kinetic' else -unit-1.5*stage(cut,x)[0][5]*gain
            np.testing.assert_array_equal(base[:2],0.)
            np.testing.assert_allclose(h[1::2],-base[2:]/slope,rtol=2e-10,atol=0.)
            sensitivity = q*(d@matrix[:,1::2])/(d@d)/slope
            radius = abs(terms.sum()+q*radial(d,matrix@h))/norm(sensitivity)
            print(method,rule,'momentum slope',slope,'zero-B distance',radius)
            err = max(abs(mismatch(h)))
            assert err < 1e-15
            candidate[28] -= measure(cut,candidate)[2]/9
            candidate[29] -= measure(cut,candidate)[3]*np.sqrt(pars[4]*pars[6])/(3*pars[7])
            np.testing.assert_allclose(measure(cut,candidate),0.,atol=1e-14)
            final = measure(end,solve(evolve,candidate))
            np.testing.assert_allclose(final-diff,np.r_[0.,0.,matrix@h],atol=1e-15,rtol=0)
            B = q*radial(d,final[2:])+sum(terms[1:])
            delta = q*radial(d,matrix@h)
            print(method,rule,'initial mismatch',*base,'final max',err,
                  'condition',np.linalg.cond(jac),'scalar',*h,'delta',delta,'B',B,flush=True)
            physical.append(np.r_[h,delta,B])
        print(method, 'P4 difference, D5 pair, D7 pair, slopes K E, linear, three quadratic terms, total, P6 shift')
        print(*('%.11g'%a for a in row), flush=True)
    np.testing.assert_allclose(physical[:2],physical[2:],rtol=2e-6,atol=2e-14)
    np.testing.assert_allclose(*results, rtol=2e-6, atol=2e-14)
