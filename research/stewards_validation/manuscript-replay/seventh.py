"""Differential seventh-order coefficient for a fixed common cubic state."""
import os
from pathlib import Path
import numpy as np
from scipy.integrate import solve_ivp
from fourth_flow import stage, response
from fourth_sources import projected
from matched_curvature import flow

count = int(os.environ.get('DIFF_GRID','16'))
assert count>=16
x = np.arange(count)*2*np.pi/count
c,s = np.cos(np.outer(range(1,6),x)),np.sin(np.outer(range(1,6),x))
n = np.array([2.,4.])
m = np.array([1.,3.,5.])
ce,se = c[1::2],s[1::2]
co,so = c[::2],s[::2]


def evolve(t,state,audit=False,matching=False):
    args,params = stage(t,state)
    D,B,C,delta,F,G,q,unit,y = params
    P,L,X,g,V,b,_,w,E,a0,a2,xi,Z,zd,wd,ed,v,p1,p3,A,t1,t3 = args
    base = flow(t,state[:14])
    dz = state[14:18:2]
    b5,p5 = state[18:24:2],state[19:24:2]
    h = w+2*Z*ce[0]
    r = h-2*E
    a = a0+a2*ce[0]
    shift = xi*se[0]/2
    U,T = v*c[0],-A*s[0]
    U3,T3 = p1*c[0]+p3*c[2],-t1*s[0]-3*t3*s[2]
    rates4 = response(state[14:18],np.zeros((2,4)),params)
    beta = rates4[4:]@ce
    H = 2*dz@ce
    div = unit*state[15:18:2]+rates4[:4:2]-B*rates4[4:]
    S = (div/n)@se
    U5,T5 = unit*p5@co,-(m*b5)@so
    vel5 = (beta-H)*U+S*T
    flux5 = q*(F*H+G*beta)*T+S*U
    db5 = unit*p5+2*(co@vel5)/count
    dp5 = (-m*m*F*q*b5+2*m*(so@flux5)/count)/unit

    # Differentiate the quadratic scalar source in the direction of the
    # fourth-order scalar and fifth-order tensor differences.
    def polynomial(lam):
        rn,rs,rsx,rm,rw,rx,rxx = projected(P,L,X,g,V,b,q,
            h+lam*H,E,a+lam*beta,shift+lam*S,xi*ce[0]+lam*(div@ce),
            -2*Z*se[0]-lam*((n*dz)@se),-4*Z*ce[0]-lam*((n*n*dz)@ce),
            (wd-ed)/2+zd*ce[0]+lam*(rates4[:4:2]@ce),ed,
            U,U3+lam*U5,T,T3+lam*T5)
        return np.column_stack([ce@rn,ce@rsx+(se@rs)/n,ce@rm,
                                2*(ce@rw)-n*(se@rx)-n*n*(ce@rxx)])/count
    sources = (polynomial(1)-polynomial(-1))/2
    rates6 = response(state[24:28],sources,params)
    H6 = 2*state[24:28:2]@ce
    beta6 = rates6[4:]@ce
    div6 = unit*state[25:28:2]+rates6[:4:2]-B*rates6[4:]-sources[:,2]
    S6 = (div6/n)@se
    if matching:
        area = H6+(h-E)*H
        kinetic = -2*beta6+6*a*beta
        # Independent coefficient extraction from the unexpanded local quantities.
        u = .25*np.exp(2j*np.pi*np.arange(32)[:,None]/32)
        def observable(sign):
            lapse = 1+u*a+sign*u**2*(beta+u*beta6)
            assert np.max(abs(lapse-1))<.5
            return np.array([np.exp(u*(h-E)+sign*u**2*(H+u*H6)),lapse**-2])
        coeff = np.mean((observable(1)-observable(-1))/(2*u**3),axis=1)
        np.testing.assert_allclose(coeff,[area,kinetic],rtol=1e-9,atol=5e-14)
        return 2*np.r_[ce@area,ce@kinetic]/count
    vel = (a-h)*U5+(beta-H)*U3+(beta6-H6+h*H-a*H-h*beta)*U+shift*T5+S*T3+S6*T
    flux = q*((F*r+G*a)*T5+(F*H+G*beta)*T3+
              (F*H6+G*beta6+F*r*H+G*(r*beta+a*H)+30*(F-1)*a*beta)*T)
    flux += shift*U5+S*U3+S6*U
    db = unit*state[29]+2*c[2]@vel/count
    dp = (-9*F*q*state[28]+6*s[2]@flux/count)/unit
    if audit:
        verify(locals())
    return np.r_[base,rates4[:4]/y,np.column_stack([db5,dp5]).ravel()/y,rates6[:4]/y,db/y,dp/y]


def measure(t,state):
    pars = stage(t,state)[1]
    z = np.column_stack([state,evolve(t,state)*pars[-1]/(3*np.sqrt(pars[4]*pars[6]))])
    def mul(a,b):
        return np.array([a[0]*b[0],a[0]*b[1]+a[1]*b[0]])
    fifth = 9*z[20]+2*mul(z[0],z[14]-2*z[16])
    seventh = 9*z[28]+2*mul(z[0],z[24]-2*z[26])+2*mul(z[8]+z[10],z[14]-2*z[16])
    seventh += 2*mul(z[6],z[18]-5*z[22])
    return np.r_[fifth,seventh]


def experiment(initial,early,cut,end,rhs,read):
    method,*options = os.environ['SEVENTH_MODE'].split(',')
    assert method in ('DOP853','Radau')
    adjust = options==['retune']
    hold = options==['hold']
    physical = options==['physical']
    extra = physical or hold or options==['extra']
    assert not options or adjust or extra
    cache = {}
    for row in Path(__file__).with_name('cancellation.txt').read_text().splitlines():
        solver,angle,second,fit,_,_,warp,p,*_ = row.split()
        if solver!='DOP853':
            continue
        theta = float(angle)
        for kind in (['base','exit'] if fit=='exit' else ['joint']):
            if (adjust and kind=='base') or (extra and kind!='joint'):
                continue
            a = initial(theta,second,'kinetic')
            if kind!='base':
                a = initial(theta,second,'kinetic',float(warp),float(p)/a[7])
            b = initial(theta,second,'expansion')
            np.testing.assert_array_equal(a[:14],b[:14])
            state = np.r_[a[:14],a[14:18]-b[14:18],0.,0.,a[18:]-b[18:],np.zeros(8)]
            times = [-.10,-.05,cut,-.0159,0.,.03,.06,end] if hold else [cut,-.0159,end]
            def integrate(data):
                state = data.copy()
                state[28] -= measure(early,state)[2]/9
                params = stage(early,state)[1]
                state[29] -= measure(early,state)[3]*np.sqrt(params[4]*params[6])/(3*params[7])
                np.testing.assert_allclose(measure(early,state),0.,atol=1e-13)
                ans = solve_ivp(evolve,(early,end),state,method=method,t_eval=times,rtol=2e-10,atol=2e-19)
                assert ans.success
                output = []
                for t,z in zip(times,ans.y.T):
                    if method=='DOP853':
                        evolve(t,z,audit=True)
                    output.append(measure(t,z))
                return np.array(output)
            values = integrate(state)
            if physical:
                from sixth_match import test
                test(method,count,theta,second,state,integrate,values,
                     lambda data: evolve(early,data,matching=True))
                continue
            if hold:
                from sixth_modes import replay
                replay(theta,second,state,method,times,integrate,values)
                continue
            if extra:
                from sixth_modes import challenge
                challenge(theta,second,state,method,early,times,integrate,values,cache)
                continue
            if not adjust:
                for t,z in zip(times,values):
                    print(method,count,theta,second,kind,t,*z,flush=True)
                continue
            if theta not in cache:
                from __main__ import signal, match, sol
                def response_curve(index):
                    x = a[:14].copy()
                    if index is not None:
                        x[index] += 1.
                    x = match(early,a[:14],x)
                    result = solve_ivp(flow,(early,end),x,method=method,t_eval=times,rtol=2e-12,atol=2e-20)
                    assert result.success
                    rows = []
                    for t,v in zip(times,result.y.T):
                        pars = stage(t,a)[1]
                        rows.append(signal(t,v)*[1,sol(t)[1]/(3*np.sqrt(pars[4]*pars[6]))])
                    return np.array(rows)
                ref = response_curve(None)
                cache[theta] = np.stack([response_curve(i)-ref for i in (6,7)],axis=-1)
            ix = [2] if kind=='exit' else [0,2]
            T = cache[theta][ix].reshape(-1,2)
            target = values[ix,2:].ravel()
            delta = np.linalg.lstsq(T,-target,rcond=None)[0]
            state[24:26] = delta
            new = integrate(state)
            predicted = target + T@delta
            actual = new[ix,2:].ravel()
            error = np.linalg.norm(actual-predicted)
            np.testing.assert_allclose(values[:,:2],new[:,:2],rtol=0,atol=1e-12)
            print(method,count,theta,second,kind,*delta,np.linalg.norm(target),np.linalg.norm(actual),
                  error,flush=True)
            assert error<1e-11


def verify(env):
    """Direct complex Taylor coefficients of the unexpanded Routhian variations."""
    def get(names):
        return [env[name] for name in names.split()]
    P,L,X,g,V,b,q,E,a2,xi,Z,zd,wd,ed = get('P L X g V b q E a2 xi Z zd wd ed')
    H,beta,S,div,dz,rates4 = get('H beta S div dz rates4')
    a,h,shift,U,T,U3,T3,U5,T5 = get('a h shift U T U3 T3 U5 T5')
    H6,beta6,S6 = get('H6 beta6 S6')
    w = .35*np.exp(2j*np.pi*np.arange(32)[:,None]/32)
    def fields(sign,complete):
        u = sign*w*w
        N = 1+w*a+u*beta
        W = w*h+u*H
        sh = w*shift+u*S
        if complete:
            N += u*w*beta6
            W += u*w*H6
            sh += u*w*S6
        assert abs(N-1).max()<.3
        return N,W,sh,U+w*U3+u*U5,T+w*T3+u*T5
    def partials(sign):
        N,W,sh,mom,grad = fields(sign,False)
        u = sign*w*w
        zx = -2*w*Z*se[0]-u*((n*dz)@se)
        zxx = -4*w*Z*ce[0]-u*((n*n*dz)@ce)
        A = P+w*((wd-ed)/2+zd*ce[0])+u*(rates4[:4:2]@ce)-sh*zx
        C = L+w*(ed-xi*ce[0])-u*(div@ce)
        Y = X/N**2
        vol = np.exp(W)
        curvature = 2*zxx+3*zx**2+w*grad**2
        spatial = q*np.exp(-2*w*E)
        Q = vol*N*(1+2e6*Y**3)*spatial
        rn = vol*((A*A+2*A*C)/N**2-b*(2*A+C)/N**4-(1-g)*Y-15*Y**2-V
                  -(1-1e7*Y**3)*spatial*curvature)-w*mom**2/vol
        rm = vol*(-2*(A+C)/N+2*b/(3*N**3))
        rs = -rm*zx-2*w*mom*grad
        rsx = vol*(2*A/N-b/(3*N**3))
        rw = vol*((-A*A-2*A*C)/N+b*(2*A+C)/(3*N**3)+N*((1-g)*Y+5*Y**2-V))
        rw += -Q*curvature+w*N*mom**2/vol
        return np.array([rn,rs,rsx,rm,rw,-sh*rm-6*Q*zx,-2*Q])
    rn,rs,rsx,rm,rw,rx,rxx = np.mean((partials(1)-partials(-1))/(2*w**3),axis=1)
    expected = np.column_stack([ce@rn,ce@rsx+(se@rs)/n,ce@rm,
                                2*(ce@rw)-n*(se@rx)-n*n*(ce@rxx)])/count
    np.testing.assert_allclose(expected,env['sources'],rtol=1e-6,atol=1e-16)
    def tensor(sign):
        N,W,sh,mom,grad = fields(sign,True)
        return np.array([N*np.exp(-W)*mom+sh*grad,
                         q*np.exp(W-2*w*E)*(N+2e6*X**3/N**5)*grad+sh*mom])
    for power,names in [(2,'vel5 flux5'),(3,'vel flux')]:
        result = np.mean((tensor(1)-tensor(-1))/(2*w**power),axis=1)
        target = np.array(get(names))
        if power==2:
            target += np.array([U5,q*env['F']*T5])
        np.testing.assert_allclose(result,target,rtol=1e-6,atol=1e-16)
