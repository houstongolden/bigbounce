"""Conditional backward extension beyond the paper interval. No dense extrapolation."""
from scipy.optimize import brentq
from scipy.integrate import quad
from paper_check import axis, sol, rhs, d, feedback_equations, axial_dhost as adm
from fourth_flow import initial, stage, project, response, np, solve_ivp
from fourth_controls import replay, coefficients

if not __debug__:
    raise RuntimeError('Assertions required')
entry = d['early_phi']
start = np.r_[sol(entry), axis(entry)]
kwargs = dict(rtol=2e-12, atol=2e-20)


def rates(phi,state):
    H,y,s = state[:3]
    assert y > 0
    return np.r_[rhs(phi,H,y,s),1.,H,H+2*s]/y


def background(method,correct):
    seed = start.copy()
    if correct:
        h,y,s = seed[:3]
        seed[1] = brentq(lambda v:3*h*h-adm.density(entry,h,v)-3*s*s,.99*y,1.01*y,
                         xtol=1e-22)
        print('extension only, entry velocity shift %.6g'%(seed[1]-y))
    trace = solve_ivp(rates,(entry,-.4),seed,method=method,dense_output=True,
                      max_step=.001,**kwargs)
    assert trace.success
    def bg(phi):
        assert -.4 <= phi <= entry
        return trace.sol(phi)
    turn = brentq(lambda t:bg(t)[0],-.4,entry,xtol=1e-15)
    H,y,s,time,mean,_ = bg(turn)
    assert rhs(turn,H,y,s)[0]<0
    # Check the turnaround using proper time as independent variable.
    def stop(t,x):
        return x[1]
    stop.terminal = True
    def proper(t,x):
        return np.r_[x[2],rhs(x[0],*x[1:])]
    alt = solve_ivp(proper,(0.,-4000.),np.r_[entry,seed[:3]],events=stop,
                    method='Radau' if method=='DOP853' else 'DOP853',**kwargs)
    assert alt.status == 1
    np.testing.assert_allclose(alt.y[:,-1],[turn,H,y,s],rtol=1e-10,atol=1e-17)
    assert abs(alt.t[-1]-(time-start[3])) < 1e-7
    def frequency(t):
        _,v,_,_,_,axis_log = bg(t)
        f = 1+adm.COEFFICIENTS['x3'][1]*(v*v/2)**3
        return np.sqrt(f)*d['fixed_k']*np.exp(-axis_log)/v
    phase,err = quad(frequency,turn,entry,epsabs=1e-12,epsrel=1e-12)
    assert err<1e-10 and 0<phase<.1
    print('integrated gradient frequency %.10g rad'%phase)
    grid = np.linspace(turn,entry,501)
    error,den = [],[]
    for t in grid:
        h,v,a = bg(t)[:3]
        rho = adm.density(t,h,v)
        error.append(abs(3*h*h-rho-3*a*a)/(3*h*h+abs(rho)+3*a*a))
        den.append(v*v/2*(1-adm.matter(t)[0]+15*v*v+6*.003*h*v+1.5*.003**2*v**4))
        assert rhs(t,h,v,a)[0]<0
    print(method,'turn %.11g dt %.10g delta log a %.10g max residual %.4g min C %.5g'%
          (turn,time-start[3],mean-start[4],max(error),min(den)),flush=True)
    assert max(error)<1e-6 and min(den)>0
    if correct:
        assert max(error)<1e-9
    return turn, lambda t:bg(t)[:5],lambda t:bg(t)[5]


def test(method,correct=False):
    turn,bg,axis_fn = background(method,correct)
    flow,local = feedback_equations(bg,axis_fn,d['fixed_hubble_unit'],
                                    d['fixed_momentum_unit'],d['fixed_k'])
    def at(t,x):
        args,params = stage(t,x,background=bg,fields=local)
        return args,params,project(args)
    def ode(t,x):
        _,params,src = at(t,x)
        rates4 = response(x[14:],src,params)
        return np.r_[flow(t,x[:14]),rates4[:4]/params[-1]]
    lower = solve_ivp(lambda t,x:flow(t,x),(entry,turn),initial[:14],method=method,
                      dense_output=True,**kwargs)
    assert lower.success
    basis = replay(method,1e-10)
    partial,wt = coefficients(method)
    results = []
    for t in [entry,-.17,-.18,-.2,-.25,-.3,turn]:
        x = lower.sol(t)
        args,params,src = at(t,x)
        P,L,_,_,_,_,_,_,_,_,alpha,xi,Z,zd,*_ = args
        _,B,_,_,_,_,_,unit,_ = params
        z = -Z*Z/2
        def measures(p):
            _,_,dz,_,_,beta = response([0.,0.,z,p],src,params)
            div = unit*p+dz-B*beta-src[1,2]
            trans = dz-P*beta-xi*Z/2-alpha*(zd-P*alpha)/2
            axial = -div-L*beta+alpha*(xi+L*alpha)/2
            return np.array([-2*beta+1.5*alpha**2,2*trans+axial])
        values = []
        for p in -measures(0)/(measures(1)-measures(0)):
            state = np.r_[x,0.,0.,z,p]
            if t != entry:
                run = solve_ivp(ode,(t,entry),state,method=method,rtol=1e-10,atol=1e-16)
                assert run.success
                state = run.y[:,-1]
                np.testing.assert_allclose(state[:14],initial[:14],rtol=1e-8,atol=1e-10)
            values.append(partial+np.r_[1.,state[14:]]@basis@wt)
        results.append(values)
        print('phi %.10f kinetic %+.9g trace %+.9g'%(t,*values),flush=True)
    assert all(k<0<t for k,t in results)
    return results


if __name__=='__main__':
    a = test('DOP853')
    b = test('Radau')
    np.testing.assert_allclose(a,b,rtol=1e-7,atol=1e-13)
    c = test('DOP853',True)
    np.testing.assert_allclose(a,c,rtol=1e-5,atol=1e-13)
