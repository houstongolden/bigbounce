"""Fixed second-time comparison with bounded geometric initial changes."""
import os
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq


def fit(A,b,cap):
    if cap==0:
        return np.zeros(2)
    u,s,vh = np.linalg.svd(A,full_matrices=False)
    assert s[-1]>s[0]*1e-13
    def h(mu):
        return vh.T@((s*(u.T@b))/(s*s+mu))
    if np.linalg.norm(h(0))<=cap:
        return h(0)
    hi = np.linalg.norm(A.T@b)/cap
    mu = brentq(lambda m:np.linalg.norm(h(m))-cap,0,hi,xtol=1e-30)
    x = h(mu)
    np.testing.assert_allclose(np.linalg.norm(x),cap,rtol=1e-9,atol=0)
    assert np.linalg.norm(A.T@(A@x-b)+mu*x)<1e-9*np.linalg.norm(A.T@b)
    return x


def validate(initial,early,cut,end,rhs,read):
    from __main__ import sol, stage, geometry, signal, flow, match, project, response
    indices = os.environ['TEST_PHASE_IDS']
    scales = indices=='scales'
    if scales:
        indices = ''
    export = indices.split(',')[0] in ('quarter','midpoint')
    offset = .25 if indices.split(',')[0]=='quarter' else .5
    if export:
        indices = ','.join(indices.split(',')[1:])
    extra = indices.split(',')[0]=='triple'
    if extra:
        indices = ','.join(indices.split(',')[1:])
    method = 'Radau' if indices else 'DOP853'
    # A half-unit basis avoids cancellation in the early curvature constraint.
    # The cubic difference is linear in the injected scalar data.
    step = .5 if offset==.25 else 1.
    times = [cut,-.01590,end]
    def run(fun,x):
        ans = solve_ivp(fun,(early,end),x,method=method,t_eval=times,
                        rtol=2e-11,atol=2e-19)
        assert ans.success
        return ans.y.T

    def fifth(x):
        return np.array([read(t,y)[2:] for t,y in zip(times,run(rhs,x),strict=True)])

    def cubic(x,index):
        state = x[:14].copy()
        if index:
            state[index] += step
        state = match(early,x[:14],state)
        values = []
        for t,y in zip(times,run(flow,state),strict=True):
            pars = stage(t,x)[1]
            values.append(signal(t,y)*[1,sol(t)[1]/(3*np.sqrt(pars[4]*pars[6]))])
        return np.array(values)

    def shape(x):
        args,pars = stage(early,x)
        beta = response(x[14:18],project(args),pars)[4]
        return np.array([2*x[14],-2*beta])

    if scales:
        for offset in (.25,.5):
            for i in range(16):
                theta=(i+offset)*np.pi/16
                k,e = (initial(theta,'kinetic',rule) for rule in ('kinetic','expansion'))
                scale = abs(geometry(early,k)[1]-geometry(early,e)[1])
                print(offset,i,theta,scale)
        return

    for i in (map(int,indices.split(',')) if indices else range(16)):
        theta = (i+offset)*np.pi/16
        ref = initial(theta,None,None)
        k = initial(theta,'kinetic','kinetic')
        e = initial(theta,'kinetic','expansion')
        target_curve = fifth(e)
        y = target_curve-fifth(k)
        scale = abs(geometry(early,k)[1]-geometry(early,e)[1])
        assert scale>0
        unit = np.eye(20)
        B = np.column_stack([shape(k+unit[j])-shape(k) for j in (14,15)])
        base = cubic(ref,None)
        transfer = np.stack([(cubic(ref,j)-base)/step for j in (6,7)],axis=-1)
        transform = np.linalg.inv(B)*scale
        if export:
            import json
            A = transfer.reshape(6,2)@transform
            print(json.dumps(dict(method=method,i=i,theta=theta,A=A.tolist(),y=y.ravel().tolist()),
                             allow_nan=False),flush=True)
            continue
        for cap in (0.,.1,1.,10.,np.inf):
            scores = []
            errors = []
            for j in (0,1):
                A = transfer[[j,2]].reshape(4,2)@transform
                target = y[[j,2]].ravel()
                h = fit(A,target,cap)
                residual = A@h-target
                scores.append(np.linalg.norm(residual))
                if method=='Radau' and cap and not extra:
                    warp,p = transform@h
                    trial = initial(theta,'kinetic','kinetic',warp,p/k[7])
                    np.testing.assert_allclose(shape(trial)-shape(k),scale*h,rtol=1e-8,atol=1e-16)
                    actual = (fifth(trial)-target_curve)[[j,2]].ravel()
                    errors.append(np.linalg.norm(actual-residual))
                    assert errors[-1]<1e-11
            a,b = scores
            if extra:
                A = transfer.reshape(6,2)@transform
                target = y.ravel()
                h = fit(A,target,cap)
                r = np.linalg.norm(A@h-target)
                assert r>=max(a,b)-1e-13
                if np.isinf(cap):
                    warp,p = transform@h
                    trial = initial(theta,'kinetic','kinetic',warp,p/k[7])
                    actual = (fifth(trial)-target_curve).ravel()
                    errors.append(np.linalg.norm(actual-(A@h-target)))
                    assert errors[-1]<1e-11
                print(method,i,theta,cap,a,b,r,r*np.sqrt(2/3)/a,r*np.sqrt(2/3)/b,
                      max(errors,default=0.),flush=True)
            else:
                print(method,i,theta,cap,a,b,b/a,abs(a-b)/2,max(errors,default=0.),flush=True)
