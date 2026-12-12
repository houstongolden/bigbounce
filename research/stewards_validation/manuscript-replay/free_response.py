"""Test free fourth-order mode two with no future target in the initial data."""
import numpy as np
from scipy.integrate import solve_ivp


def test(initial, early, end, rhs, read):
    from __main__ import match, signal, flow, sol, stage, geometry
    all_runs = []
    for method in ('DOP853','Radau'):
        def solve(fun,x):
            result = solve_ivp(fun,(early,end),x,method=method,rtol=2e-11,atol=2e-19)
            assert result.success
            return result.y[:,-1]

        results = []
        for theta in (2.3,.6128801228754006):
            ref = initial(theta,None,None)
            base = read(end,solve(rhs,ref))
            # Independent cubic transfer for a unit warp with initial readout held fixed.
            z = ref[:14].copy()
            z[6] = 1.
            z = match(early,ref[:14],z)
            params = stage(end,ref)[1]
            gain = signal(end,solve(flow,z))*[1,sol(end)[1]/(3*np.sqrt(params[4]*params[6]))]-base[:2]
            for second in ('kinetic','expansion'):
                cases = [(0.,0.),(0.,.1),(0.,-.1),(1e-5,.03)]
                rows = []
                for fourth in ('kinetic','expansion'):
                    values = []
                    nominal = initial(theta,second,fourth)
                    for warp,fraction in cases:
                        x = initial(theta,second,fourth,warp,fraction)
                        np.testing.assert_array_equal(x[:14],nominal[:14])
                        np.testing.assert_allclose(geometry(early,x),geometry(early,nominal),atol=1e-17,rtol=0)
                        delta = read(end,solve(rhs,x))-base
                        G,W = delta[:2],delta[2:]
                        if warp==fraction==0:
                            leading,correction = G,W
                        expected = correction + warp*gain + fraction*leading
                        np.testing.assert_allclose(G,leading,rtol=0,atol=1e-12)
                        np.testing.assert_allclose(W,expected,rtol=0,atol=1e-12)
                        values.append([*G,*W,G@W/(G@G)])
                        print(method,theta,second,fourth,warp,fraction,*values[-1],
                              max(abs(W-expected)),flush=True)
                    rows.append(np.array(values))
                k,e = rows
                np.testing.assert_allclose(k[:,:2],e[:,:2],rtol=0,atol=1e-12)
                diff = k[:,2:]-e[:,2:]
                np.testing.assert_allclose(diff,np.broadcast_to(diff[0],diff.shape),rtol=0,atol=1e-8)
                assert min(k[1,-1],e[1,-1])>0 and max(k[2,-1],e[2,-1])<0
                results.append(rows)
        all_runs.append(results)
    np.testing.assert_allclose(*all_runs,rtol=1e-7,atol=1e-11)


def cancel(initial, early, cut, end, rhs, read):
    """Fit two scalar data to erase the fifth-order output vector at one event."""
    from __main__ import match, signal, flow, sol, stage, geometry
    def factor(t):
        params = stage(t,np.zeros(20))[1]
        return np.array([1,sol(t)[1]/(3*np.sqrt(params[4]*params[6]))])
    for theta in (2.3,.6128801228754006):
        ref = initial(theta,None,None)
        def solve(fun,x,method):
            result = solve_ivp(fun,(early,end),x,method=method,rtol=2e-12,atol=2e-20,t_eval=[cut,end])
            assert result.success
            return result.y.T

        # Predict a *differential* scalar adjustment with the cubic equations.
        # Use unit canonical momenta here, independent of the lower prescription.
        def column(index):
            x = ref[:14].copy()
            if index is not None:
                x[index] += 1.
            x = match(early,ref[:14],x)
            mid,final = solve(flow,x,'DOP853')
            return np.r_[signal(cut,mid)*factor(cut),signal(end,final)*factor(end)]
        baseline = column(None)
        both = np.column_stack([column(i)-baseline for i in (6,7)])
        matrix = both[2:]
        for second in ('kinetic','expansion'):
            k = initial(theta,second,'kinetic')
            e = initial(theta,second,'expansion')
            def output(x,method):
                mid,final = solve(rhs,x,method)
                return np.r_[read(cut,mid)[2:],read(end,final)]
            target = output(e,'DOP853')
            diff = target-output(k,'DOP853')
            observations = diff[[0,1,4,5]]
            best,_,rank,_ = np.linalg.lstsq(both,observations,rcond=None)
            assert rank==2
            for fit,pair in [('exit',np.linalg.solve(matrix,diff[-2:])),('joint',best)]:
                warp,momentum = pair
                trial = initial(theta,second,'kinetic',warp,momentum/k[7])
                np.testing.assert_allclose(geometry(early,k),geometry(early,trial),rtol=0,atol=1e-17)
                np.testing.assert_array_equal(k[:14],trial[:14])
                predicted = both@pair-observations
                for method in ('DOP853','Radau'):
                    residual = output(trial,method)-(target if method=='DOP853' else output(e,method))
                    actual = residual[[0,1,4,5]]
                    np.testing.assert_allclose(actual,predicted,rtol=0,atol=1e-12)
                    assert np.linalg.norm(residual[2:4])<1e-11
                    if fit=='exit':
                        assert np.linalg.norm(actual[2:])<1e-11
                    else:
                        assert np.linalg.norm(actual)>1e-10
                    print(method,theta,second,fit,np.linalg.cond(matrix),np.linalg.cond(both),
                          warp,momentum,np.linalg.norm(observations),np.linalg.norm(actual[:2]),
                          np.linalg.norm(actual[2:]),np.linalg.norm(actual)/np.linalg.norm(observations),
                          max(abs(actual-predicted)),flush=True)


def scan(initial, early, cut, end, rhs, read, refine):
    """Choose an earlier second sample by absolute residual on a prespecified grid."""
    from __main__ import match, signal, flow, sol, stage
    grid = np.r_[np.linspace(early,end,257)[1:-1],cut,end]
    if refine:
        grid = np.r_[np.linspace(-.022,-.008,1401),cut,end]
    def solve(fun,x,method):
        result = solve_ivp(fun,(early,end),x,method=method,rtol=2e-12,atol=2e-20,dense_output=True)
        assert result.success
        return result.sol

    for theta in (2.3,.6128801228754006):
        ref = initial(theta,None,None)
        def curve(index):
            x = ref[:14].copy()
            if index is not None:
                x[index] += 1.
            f = solve(flow,match(early,ref[:14],x),'DOP853')
            result = []
            for t in grid:
                pars = stage(t,ref)[1]
                result.append(signal(t,f(t))*[1,sol(t)[1]/(3*np.sqrt(pars[4]*pars[6]))])
            return np.array(result)
        ref_curve = curve(None)
        transfer = np.stack([curve(i)-ref_curve for i in (6,7)],axis=2)
        for second in ('kinetic','expansion'):
            k = initial(theta,second,'kinetic')
            e = initial(theta,second,'expansion')
            def output(x):
                f = solve(rhs,x,'DOP853')
                return np.array([read(t,f(t))[2:] for t in grid])
            diff = output(e)-output(k)
            scores = []
            for i,t in enumerate(grid[:-1]):
                design = transfer[[i,-1]].reshape(4,2)
                target = diff[[i,-1]].ravel()
                h,_,rank,_ = np.linalg.lstsq(design,target,rcond=None)
                assert rank==2
                residual = design@h-target
                scores.append((np.linalg.norm(residual),h,residual,np.linalg.norm(target)))
            if refine and second=='kinetic':
                for t,(score,h,_,size) in zip(grid[:-2],scores[:-1],strict=True):
                    print('grid',theta,t,score/scores[-1][0],score/size,np.linalg.norm(h))
            chosen = int(np.argmax([r[0] for r in scores[:-1]]))
            best,h,residual,size = scores[chosen]
            trial = initial(theta,second,'kinetic',h[0],h[1]/k[7])
            fa,fb = [solve(rhs,x,'Radau') for x in (trial,e)]
            actual = np.concatenate([(read(t,fa(t))-read(t,fb(t)))[2:] for t in (grid[chosen],end)])
            np.testing.assert_allclose(actual,residual,rtol=0,atol=1e-12)
            print(theta,second,chosen+1,grid[chosen],scores[-1][0],best,size,best/scores[-1][0],
                  np.linalg.norm(actual),*h,flush=True)
