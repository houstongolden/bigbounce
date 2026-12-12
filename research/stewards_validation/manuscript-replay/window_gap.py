"""Uninterrupted histories and symmetric field windows on the frozen ffd146cb kit."""
from pathlib import Path
import tempfile
import shutil
import subprocess
import sys
from scipy.optimize import brentq

import numpy as np
from scipy.integrate import solve_ivp
from scipy.interpolate import CubicSpline


def check(shoot, rhs, read, geometry, early, cut, end):
    from matched_curvature import sol
    for back, forward, n in [('DOP853','Radau',400), ('Radau','DOP853',800)]:
        def path(method, start, stop, state):
            result = solve_ivp(rhs, (start,stop), state, method=method, dense_output=True,
                               rtol=2e-12, atol=2e-20)
            assert result.success
            return result.sol

        base, ref, k = shoot(back, 0., 'kinetic')
        _, _, e = shoot(back, 0., 'expansion')
        paths = []
        for target in (ref,k,e):
            initial = base if target is ref else path(back,cut,early,target)(early)
            trajectory = path(forward,early,end+.01,initial)
            np.testing.assert_allclose(trajectory(cut),target,rtol=0,atol=1e-10)
            paths.append(trajectory)

        def density(t):
            c, k, e = [read(t,f(t)) for f in paths]
            values = [1., c[:2]@c[:2], c[:2]@c[2:]]
            for diff in (k-c,e-c):
                d,w = diff[:2],diff[2:]
                values.extend([d@d,d@w])
            return np.array(values)/sol(t)[1]

        widths = np.linspace(0,.01,n+1)
        sides = np.array([[density(end+sign*u) for u in widths] for sign in (-1,1)])
        samples = sides.sum(axis=0)
        integral = CubicSpline(widths,samples).antiderivative()
        def summary(a):
            weight, c2, cu, k2, kw, e2, ew = a
            out = []
            for d2,dw in ((k2,kw),(e2,ew)):
                gap = dw/np.sqrt(weight*d2)
                ratio = np.sqrt(d2/c2)*(dw/d2-cu/c2)
                out.extend([gap,ratio])
            return np.array(out)

        print('forward',forward,'panels',n,flush=True)
        for width in (0.,.0001,.0005,.001,.005,.01):
            values = summary(integral(width) if width else samples[0])
            print(width, *values,flush=True)
        for i in (4,6):
            for label,rows in zip(('left','right','paired'),[*sides,samples]):
                spline = CubicSpline(widths,rows[:,i])
                roots = spline.roots(extrapolate=False)
                print('density',i,label,'range',min(rows[:,i]),max(rows[:,i]),'zeros',*roots,flush=True)
                if label=='paired':
                    assert not len(roots) and np.sign(rows[0,i])==(-1 if i==4 else 1)

        near, far = .00044, .00045
        assert density(end-near)[4] < 0 < density(end-far)[4]
        earlier = CubicSpline(widths,sides[0,:,4]).antiderivative()
        earlier_all, later_all = [CubicSpline(widths,a).antiderivative() for a in sides]
        for width in (.001,.005,.01):
            print('one sided',width,summary(earlier_all(width))[0],summary(later_all(width))[0],flush=True)
        root, = [r for r in earlier.roots(extrapolate=False) if r>1e-12]
        print('early gap root',root,flush=True)
        nodes,weights = np.polynomial.legendre.leggauss(24)
        def past(width):
            return summary(sum(w*density(end+(x-1)*width/2) for x,w in zip(nodes,weights)))
        for width in (.00419,root,.00420,.005):
            trial = past(width)
            print('past',width,*trial,flush=True)
            assert trial[2]>0
            np.testing.assert_allclose(trial[0],summary(earlier_all(width))[0],rtol=0,atol=2e-13)
            if width!=root:
                assert (trial[0]>0)==(width>.00419)
        def direct(width):
            return summary(sum(w*density(end+x*width) for x,w in zip(nodes,weights)))
        zero = brentq(lambda x:summary(integral(x))[3],.0001,.001,xtol=1e-14)
        print('ratio zero',zero,flush=True)
        for width in (.001,zero):
            values = direct(width)
            print('direct',width,*values,flush=True)
            np.testing.assert_allclose(values[[0,2]],summary(integral(width))[[0,2]],rtol=2e-6,atol=0)
            np.testing.assert_allclose(values[[1,3]],summary(integral(width))[[1,3]],rtol=0,atol=1e-7)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    root = Path(sys.argv[1]).resolve()
    cwd = root/'frozen/e97a5ee4ccb70d3f9ec96777b2852219bd77484f/research/stewards_validation/cubic-clock-persistence'
    with tempfile.TemporaryDirectory(dir=sys.argv[2]) as tmp:
        runner = Path(tmp).resolve()/'quintic.py'
        shutil.copyfile(root/'quintic.py',runner)
        shutil.copyfile(__file__, runner.with_name('early_paths.py'))
        subprocess.run([sys.executable,'-B',runner,'refined','pullback'], cwd=cwd, check=True)
