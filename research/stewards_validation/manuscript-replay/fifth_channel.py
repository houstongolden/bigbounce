"""Fifth harmonic readout for order-five response to fourth-order scalar inputs."""
from pathlib import Path
import os
import numpy as np
from scipy.integrate import solve_ivp
from scipy.special import roots_legendre
from fourth_flow import stage


def experiment(early,end,method):
    factor = float(os.environ['SHEAR_FACTOR'])
    rows = [r.split() for r in Path(__file__).with_name('transport-window.txt').read_text().splitlines()]
    row, = [r for r in rows if r[:7]==['pair','DOP853',str(factor),'0.001','128','locked','kinetic']]
    n = np.array([4.,6.])[:,None]
    sign = np.array([1.,-1.])[:,None]
    x = np.arange(32)*np.pi/16
    def params(t):
        return stage(t,np.zeros(14))[1]

    def flow(t,state,audit=False):
        D,B,C,delta,F,G,q,u,y = params(t)
        A,p = state[:2]
        v = u*p
        z4,r4,z6,r6,h,k,h7,k7 = state[2:].reshape(8,7)
        z,r = np.stack([z4,z6]),np.stack([r4,r6])
        lapse = (D*r*u-((B-D)*delta+G*n*n*q)*z)/C
        dz = delta*z+D*lapse
        div = r*u+dz-B*lapse
        dr = (n*n*q*(F*z+G*lapse)-delta*div)/u
        vel = np.sum(v*(lapse-2*z)/2+sign*A*div/(2*n),axis=0)
        flux = np.sum(-sign*q*A*(2*F*z+G*lapse)/2+div*v/(2*n),axis=0)
        vel7 = v*(lapse[1]-2*z6)/2+A*div[1]/12
        flux7 = -q*A*(2*F*z6+G*lapse[1])/2+div[1]*v/12
        if audit:
            # Reproject the uncombined products, including a mode-two contaminant.
            c,s = np.cos(n*x),np.sin(n*x)
            shift = (div/n).T@s+np.sin(2*x)
            V = (lapse.T@c-2*z.T@c+np.cos(2*x))*v*np.cos(x)-shift*A*np.sin(x)
            J = -(2*F*z.T@c+G*lapse.T@c+np.cos(2*x))*q*A*np.sin(x)+shift*v*np.cos(x)
            np.testing.assert_allclose(V@np.cos(5*x)/16,vel,rtol=1e-8,atol=1e-16)
            np.testing.assert_allclose(J@np.sin(5*x)/16,flux,rtol=1e-8,atol=1e-16)
            warp = -((n*z).T@s+2*np.sin(2*x))
            np.testing.assert_allclose((2*A*warp*np.sin(x))@np.cos(5*x)/16,
                                       A*(4*z4-6*z6),rtol=1e-9,atol=1e-13)
            np.testing.assert_allclose(V@np.cos(7*x)/16,vel7,rtol=1e-8,atol=1e-16)
            np.testing.assert_allclose(J@np.sin(7*x)/16,flux7,rtol=1e-8,atol=1e-16)
            np.testing.assert_allclose((2*A*warp*np.sin(x))@np.cos(7*x)/16,
                                       6*A*z6,rtol=1e-9,atol=1e-13)
        dh7 = u*k7+vel7
        dk7 = (-49*F*q*h7+7*flux7)/u
        dh = u*k+vel
        dk = (-25*F*q*h+5*flux)/u
        return np.r_[v,-F*q*A/u,np.stack([dz[0],dr[0],dz[1],dr[1],dh,dk,dh7,dk7]).ravel()]/y

    def sample(t,state):
        F,_,q,u,y = params(t)[4:]
        pair = np.stack([state,flow(t,state,True)*y/(5*np.sqrt(F*q))])
        fields = pair[:,2:].reshape(2,8,7)
        warp = 4*fields[:,0]-6*fields[:,2]
        out = 25*fields[:,4]+state[0]*warp
        out[1] += pair[1,0]*warp[0]
        out7 = 49*fields[:,6]+6*state[0]*fields[:,2]
        out7[1] += 6*pair[1,0]*fields[0,2]
        out7[1] *= 5/7
        return np.vstack([out,out7]),y

    F,_,q,u,_ = params(early)[4:]
    nodes,w = roots_legendre(16)
    offsets = ((nodes[None,:]+1+2*np.arange(8)[:,None])/8-1).ravel()*.001
    for label,angle in [('locked',1.5491208500882307),('weak',float(row[-1]))]:
        # Free fifth-mode pair, sixth scalar momentum and coordinate, fourth scalar momentum.
        start = np.r_[np.cos(angle),np.sqrt(F*q)/u*np.sin(angle),np.eye(8)[:,[4,5,3,2,6,7,1]].ravel()]
        ans = solve_ivp(flow,(early,end+.005),start,method=method,dense_output=True,
                        rtol=5e-13,atol=2e-17)
        assert ans.success
        def window(center):
            obs,y = zip(*(sample(t,ans.sol(t)) for t in center+offsets),strict=True)
            weights = np.tile(w,8)/np.array(y)
            return (np.sqrt(weights/weights.sum())[:,None,None]*np.array(obs)).reshape(-1,7)
        if os.environ['SEVENTH_MODE'].endswith(',precision'):
            from channel_precision import evaluate
            evaluate(method,factor,label,window(end),sample(early,start)[0])
            continue
        all_windows = [window(end+d) for d in (0.,-.004,.004)]
        train,left,right = [M.reshape(-1,4,7)[:,:2,[0,1,2,3,6]].reshape(-1,5) for M in all_windows]
        for cols in (2,3,4):
            fit,_,rank,sv = np.linalg.lstsq(train[:,:cols],train[:,4],rcond=None)
            assert rank==cols
            def norms(M):
                return np.linalg.norm(M[:,4]),np.linalg.norm(M[:,4]-M[:,:cols]@fit)
            print(method,factor,label,cols,angle,sv[0]/sv[-1],*norms(train),*norms(left),
                  *norms(right),*fit,flush=True)

        for cols in (2,3,4):
            select = [*range(cols),4,5]
            joint = all_windows[0]
            fit,_,rank,sv = np.linalg.lstsq(joint[:,select],joint[:,6],rcond=None)
            assert rank==len(select)
            def errors(M):
                diff = (M[:,6]-M[:,select]@fit).reshape(-1,4)
                return np.linalg.norm(diff[:,:2]),np.linalg.norm(diff[:,2:])
            print('joint',method,factor,label,cols,sv[0]/sv[-1],
                  *(value for M in all_windows for value in errors(M)),*fit,flush=True)
