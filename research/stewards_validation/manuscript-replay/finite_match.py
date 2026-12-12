"""Finite mode-four matching and direct variations of the reduced density."""
import numpy as np
from scipy.integrate import solve_ivp
from paper_check import d
from nonlinear_exit import pack,pair,rhs,stage,mesh,constraints,H0


def slice_data(t,x,n):
    args,params=stage(t,np.zeros(14))
    attrs=dict(zip(('P','L','X','g','V','b','q'),args[:7]),unit=params[-2],C=params[2])
    w,e,pw,pe=x[:4]
    z,p,h,k=x[4:].reshape(4,-1)
    j,l,ce,se,co,so=mesh(len(z),n)
    return constraints(attrs,w,e,pw,pe,z@ce,-(j*z)@se,-(j*j*z)@ce,p@ce,
                       params[-2]*k@co,-(l*h)@so,True,True)


def audit(t,x,n):
    f=slice_data(t,x,n)
    P,L,X,g,V,b,q,unit,N,S,D,u=(f[key] for key in
            ('P','L','X','g','V','b','q','unit','N','shift','div','u'))
    axial=f['B'].mean()-L
    y=stage(t,np.zeros(14))[1][-1]
    H=(2*P+L)/3
    w,e,pw,pe=x[:4]
    z,p,h,k=x[4:].reshape(4,-1)
    m=len(z)
    j,l,ce,se,co,so=mesh(m,n)

    # Freeze all metric rates, lapse and shift during the partial variations.
    def density(state):
        w,e=state[:2]
        z,_,h,k=state[4:].reshape(4,-1)
        J=np.exp(w+2*z@ce)
        zx=-(j*z)@se
        lap=-(j*j*z)@ce
        U=unit*k@co
        T=-(l*h)@so
        a=P+u-S*zx
        c=L+axial-D
        Y=X/N**2
        R=J*(-(a*a+2*a*c)/N+b*(2*a+c)/(3*N**3)+N*((1-g)*Y+5*Y**2-V))
        R-=J*N*(1+2e6*Y**3)*q*np.exp(-2*e)*(2*lap+3*zx*zx+T*T)
        R-=N*U*U/J+2*S*U*T
        return R.mean()

    step=1e-20
    grad=np.array([density(x+1j*step*a).imag/step for a in np.eye(len(x))])
    base=-P*P-2*P*L+b*(2*P+L)/3+(1-g)*X+5*X*X-V
    dx=rhs(t,x,n)*y
    dz,dp,dh,dk=dx[4:].reshape(4,-1)
    actual=np.r_[dx[2:4],dp,dh,dk]
    check=np.r_[(grad[0]-base)/H0-3*H*pw,grad[1]/H0-3*H*pe,
                (grad[4:4+m]-2*base*z-f['r1']*dz)/unit,
                -grad[4+3*m:]/unit,grad[4+2*m:4+3*m]/unit]
    error=max(abs(actual-check))/H0
    assert error<2e-8,error
    return error


def observables(t,x,n,rule,eps):
    f=slice_data(t,x,n)
    c=np.cos(4*f['phase'])
    area=np.expm1(f['w']+2*f['Z']-f['e'])
    second=(1/f['N']**2-1 if rule=='K' else
            ((2*f['A']+f['B'])/f['N']-(2*f['P']+f['L']))/H0)
    return np.r_[2*c@area/n,2*c@second/n,pair(t,x,n)/eps**3]


def match(t,start,reference,n,label,eps):
    m=(len(start)-4)//4
    ids=[5,5+m,5+2*m,5+3*m]
    target=observables(t,reference,n,label,eps)
    def residual(a):
        return observables(t,a,n,label,eps)-target
    state=start.copy()
    initial=residual(state)
    for _ in range(4):
        r=residual(state)
        jac=[]
        for i in ids:
            ds=np.zeros_like(state)
            ds[i]=1e-8
            jac.append((residual(state+ds)-residual(state-ds))/(2e-8))
        state[ids]-=np.linalg.solve(np.array(jac).T,r)
    final=residual(state)
    assert max(abs(final))<1e-12
    return state,initial,final


def run(cases,end):
    results=[]
    for m,n,eps,method,tol in [(6,96,.2,'DOP853',2e-12),(8,128,.2,'DOP853',2e-12),
                               (6,96,.2,'RK45',2e-11),(6,96,.1,'DOP853',2e-12)]:
        pairs=[]
        for label,t,x in cases:
            if label not in ('C','K','E'):
                continue
            start=pack(x,eps,m)
            if label=='C':
                ref=start
            else:
                start,initial,final=match(t,start,ref,n,label,eps)
                print(label,'before',*initial,'after',*final,flush=True)
            ans=solve_ivp(lambda t,z:rhs(t,z,n),(t,end),start,method=method,
                          rtol=tol,atol=tol*1e-5,dense_output=True)
            assert ans.success
            errs=[audit(time,ans.sol(time),n) for time in [t,0.,end]]
            out=pair(end,ans.y[:,-1],n)/eps**3
            print(label,'force error',*errs,'exit',*out,flush=True)
            pairs.append(out)
            if eps==.2 and m==6:
                reverse='RK45' if method=='DOP853' else 'DOP853'
                early=d['early_phi']
                back=solve_ivp(lambda t,z:rhs(t,z,n),(t,early),start,method=reverse,
                               rtol=2e-12,atol=2e-17)
                assert back.success
                replay=solve_ivp(lambda t,z:rhs(t,z,n),(early,end),back.y[:,-1],
                                 method=method,rtol=2e-12,atol=2e-17,dense_output=True)
                assert replay.success
                reached=replay.sol(t)
                if label=='C':
                    returned_reference=reached
                delta=observables(t,reached,n,label,eps)-observables(t,start,n,label,eps)
                assert max(abs(delta))<1e-12
                if label!='C':
                    relative=observables(t,reached,n,label,eps)-observables(t,returned_reference,n,label,eps)
                    assert max(abs(relative))<1e-12
                    print('recovered match',label,*relative,flush=True)
                arrival=pair(end,replay.y[:,-1],n)/eps**3
                print('replay',label,'cut',*delta,'exit',*arrival,flush=True)
                if label=='C':
                    arrivals=[]
                arrivals.append(arrival)
        ratios=[np.linalg.norm(v-pairs[0])/np.linalg.norm(pairs[0]) for v in pairs[1:]]
        print('Q',m,n,eps,method,*ratios,flush=True)
        assert ratios[0]<2.08439509184<ratios[1]
        if eps==.2:
            results.append(ratios)
            if m==6:
                check=[np.linalg.norm(v-arrivals[0])/np.linalg.norm(arrivals[0]) for v in arrivals[1:]]
                print('uninterrupted',method,*check,flush=True)
                results.append(check)
    assert np.max(np.ptp(results,axis=0))<1e-7
    print('spread',*np.ptp(results,axis=0),flush=True)
